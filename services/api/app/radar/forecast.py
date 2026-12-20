"""LightGBM demand model with two simple baselines on the last 28 days."""

from __future__ import annotations

from datetime import timedelta

import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor
from sklearn.metrics import mean_absolute_error

from app.radar.generate import (
    END,
    HOLDOUT_START,
    HOSTELS,
    SLOTS,
    add_lag_features,
    calendar_flags,
    generate,
)

FEATURES = [
    "lag_slot",
    "lag_day",
    "lag_week",
    "roll7",
    "roll28",
    "dow",
    "slot_code",
    "month",
    "days_to_exam",
    "is_exam",
    "is_fest",
    "is_mess_closed",
    "is_weekend",
    "is_allowance",
    "capacity",
    "veg_share",
    "distance_to_gate",
    "hostel_code",
]

_BUNDLE: dict | None = None


def _metrics(actual: np.ndarray, predicted: np.ndarray, recall: float) -> dict:
    mae = float(mean_absolute_error(actual, predicted))
    denom = float(np.abs(actual).sum()) or 1.0
    wape = float(np.abs(actual - predicted).sum() / denom)
    return {"mae": mae, "wape": wape, "peakSlotRecall": recall}


def _peak_recall(frame: pd.DataFrame, predicted: np.ndarray) -> float:
    work = frame.copy()
    work["_pred"] = predicted
    count = 126
    actual_top = set(
        work.sort_values(["orders", "hostel_code", "slot_code", "date"], ascending=[False, True, True, True])
        .head(count)
        .index
    )
    pred_top = set(
        work.sort_values(["_pred", "hostel_code", "slot_code", "date"], ascending=[False, True, True, True])
        .head(count)
        .index
    )
    return len(actual_top & pred_top) / count


def _event_impact(frame: pd.DataFrame) -> list[dict]:
    def uplift(mask: pd.Series, whole: pd.DataFrame) -> float:
        part = whole[mask]
        base = whole[~mask]
        if part.empty or base.empty or base["orders"].mean() == 0:
            return 0.0
        return float(part["orders"].mean() / base["orders"].mean() - 1)

    late = frame[frame["slot"] == "late_night"]
    rows = [
        ("exam_late_night", "Exam week, late night", uplift(late["is_exam"] == 1, late)),
        ("fest", "Fest days, all slots", uplift(frame["is_fest"] == 1, frame)),
        ("mess_closed", "Mess closed, all slots", uplift(frame["is_mess_closed"] == 1, frame)),
    ]
    return [
        {"id": key, "label": label, "uplift": round(value, 4), "upliftPct": round(value * 100, 1)}
        for key, label, value in rows
    ]


def _future(model: LGBMRegressor, featured: pd.DataFrame, days: int = 7) -> pd.DataFrame:
    history: dict[tuple, float] = {}
    for row in featured.itertuples(index=False):
        history[(row.hostel_id, row.date.date(), row.slot)] = float(row.orders)
    hostel_by_id = {hostel["id"]: hostel for hostel in HOSTELS}
    code_by_id = {hostel["id"]: index for index, hostel in enumerate(HOSTELS)}
    last = featured["date"].max().date()
    rows = []
    for offset in range(1, days + 1):
        day = last + timedelta(days=offset)
        flags = calendar_flags(day)
        for hostel in HOSTELS:
            for slot_code, slot in enumerate(SLOTS):
                features = _features_from_history(history, hostel, day, slot, slot_code, flags, code_by_id[hostel["id"]])
                predicted = max(0.0, float(model.predict(pd.DataFrame([features]))[0]))
                history[(hostel["id"], day, slot)] = predicted
                rows.append(
                    {
                        "hostel_id": hostel["id"],
                        "date": day.isoformat(),
                        "slot": slot,
                        "forecast": predicted,
                        "is_exam": flags["is_exam"],
                        "is_fest": flags["is_fest"],
                        "is_mess_closed": flags["is_mess_closed"],
                    }
                )
        _ = hostel_by_id
    return pd.DataFrame(rows)


def _features_from_history(history, hostel, day, slot, slot_code, flags, hostel_code) -> dict:
    def same_slot(days_back: int) -> float:
        return float(history.get((hostel["id"], day - timedelta(days=days_back), slot), 0.0))

    if slot_code == 0:
        lag_slot = float(history.get((hostel["id"], day - timedelta(days=1), "late_night"), 0.0))
    else:
        lag_slot = float(history.get((hostel["id"], day, SLOTS[slot_code - 1]), 0.0))
    previous = [same_slot(back) for back in range(1, 8)]
    previous_28 = [same_slot(back) for back in range(1, 29)]
    return {
        "lag_slot": lag_slot,
        "lag_day": same_slot(1),
        "lag_week": same_slot(7),
        "roll7": float(np.mean(previous)),
        "roll28": float(np.mean(previous_28)),
        "dow": flags["dow"],
        "slot_code": slot_code,
        "month": flags["month"],
        "days_to_exam": flags["days_to_exam"],
        "is_exam": flags["is_exam"],
        "is_fest": flags["is_fest"],
        "is_mess_closed": flags["is_mess_closed"],
        "is_weekend": flags["is_weekend"],
        "is_allowance": flags["is_allowance"],
        "capacity": hostel["capacity"],
        "veg_share": hostel["veg_share"],
        "distance_to_gate": hostel["distance_to_gate"],
        "hostel_code": hostel_code,
    }


def train_bundle(seed: int = 42) -> dict:
    raw = generate(seed)
    featured = add_lag_features(raw)
    usable = featured.dropna(subset=["lag_week"]).copy()
    holdout_ts = pd.Timestamp(HOLDOUT_START)
    train = usable[usable["date"] < holdout_ts]
    test = usable[usable["date"] >= holdout_ts].copy()
    model = LGBMRegressor(
        n_estimators=180,
        learning_rate=0.08,
        num_leaves=31,
        subsample=0.9,
        colsample_bytree=0.9,
        bagging_freq=1,
        random_state=seed,
        n_jobs=1,
        verbosity=-1,
    )
    model.fit(train[FEATURES], train["orders"])
    test["forecast"] = np.clip(model.predict(test[FEATURES]), 0, None)
    actual = test["orders"].to_numpy(dtype=float)
    light_pred = test["forecast"].to_numpy(dtype=float)
    seasonal_pred = test["lag_week"].to_numpy(dtype=float)
    rolling_pred = test["roll7"].to_numpy(dtype=float)
    light = _metrics(actual, light_pred, _peak_recall(test, light_pred))
    seasonal = _metrics(actual, seasonal_pred, _peak_recall(test, seasonal_pred))
    rolling = _metrics(actual, rolling_pred, _peak_recall(test, rolling_pred))
    future = _future(model, featured, days=7)
    late = raw[raw["slot"] == "late_night"]
    late_means = {hostel_id: float(group["orders"].mean()) for hostel_id, group in late.groupby("hostel_id")}
    return {
        "model": model,
        "raw": raw,
        "test": test,
        "future": future,
        "metrics": {
            "holdoutDays": 28,
            "holdoutStart": HOLDOUT_START.isoformat(),
            "holdoutEnd": END.isoformat(),
            "rows": int(len(test)),
            "lightgbm": light,
            "seasonalNaive": seasonal,
            "rollingMean7": rolling,
            "beatsSeasonalNaive": light["mae"] < seasonal["mae"],
            "beatsRollingMean": light["mae"] < rolling["mae"],
        },
        "eventImpact": _event_impact(raw),
        "lateNightMeans": late_means,
        "hostels": HOSTELS,
    }


def get_bundle() -> dict:
    global _BUNDLE
    if _BUNDLE is None:
        _BUNDLE = train_bundle()
    return _BUNDLE
