"""Simulated hostel demand. One campus, nine invented hostels, five slots, one year.

The generative model is an assumption, not a survey result. Every API payload
that uses it is labelled simulated data.
"""

from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pandas as pd

START = date(2025, 12, 15)
END = date(2026, 12, 14)
HOLDOUT_START = date(2026, 11, 17)

SLOTS = ["breakfast", "lunch", "snacks", "dinner", "late_night"]
SLOT_FACTOR = {
    "breakfast": 0.45,
    "lunch": 1.20,
    "snacks": 0.65,
    "dinner": 1.40,
    "late_night": 0.80,
}
DOW_FACTOR = [0.92, 0.96, 1.00, 1.02, 1.12, 1.28, 1.22]

HOSTELS = [
    {"id": "A", "name": "Hostel A", "nickname": "Neem Court", "capacity": 280, "veg_share": 0.42, "distance_to_gate": 0.35},
    {"id": "B", "name": "Hostel B", "nickname": "River Block", "capacity": 320, "veg_share": 0.30, "distance_to_gate": 0.55},
    {"id": "C", "name": "Hostel C", "nickname": "Mango Yard", "capacity": 240, "veg_share": 0.48, "distance_to_gate": 0.20},
    {"id": "D", "name": "Hostel D", "nickname": "Cedar Wing", "capacity": 180, "veg_share": 0.62, "distance_to_gate": 0.80},
    {"id": "E", "name": "Hostel E", "nickname": "Lotus Court", "capacity": 260, "veg_share": 0.38, "distance_to_gate": 0.45},
    {"id": "F", "name": "Hostel F", "nickname": "Palm House", "capacity": 200, "veg_share": 0.70, "distance_to_gate": 0.60},
    {"id": "G", "name": "Hostel G", "nickname": "Jasmine House", "capacity": 220, "veg_share": 0.78, "distance_to_gate": 0.50},
    {"id": "H", "name": "Hostel H", "nickname": "Banyan Block", "capacity": 340, "veg_share": 0.28, "distance_to_gate": 0.90},
    {"id": "I", "name": "Hostel I", "nickname": "Coral Wing", "capacity": 190, "veg_share": 0.55, "distance_to_gate": 0.30},
]

EXAM_RANGES = [
    (date(2025, 12, 8), date(2025, 12, 19)),
    (date(2026, 4, 13), date(2026, 4, 24)),
    (date(2026, 12, 1), date(2026, 12, 18)),
]
FEST_RANGES = [
    (date(2026, 2, 13), date(2026, 2, 15)),
    (date(2026, 9, 18), date(2026, 9, 20)),
]
MESS_CLOSED = {
    date(2025, 12, 25),
    date(2026, 1, 26),
    date(2026, 3, 14),
    date(2026, 8, 15),
    date(2026, 10, 2),
    date(2026, 11, 27),
    date(2026, 12, 8),
}


def _in_ranges(day: date, ranges: list[tuple[date, date]]) -> bool:
    return any(start <= day <= end for start, end in ranges)


def days_to_exam(day: date) -> int:
    if _in_ranges(day, EXAM_RANGES):
        return 0
    upcoming = [start for start, _end in EXAM_RANGES if start > day]
    if not upcoming:
        return 30
    return min(30, (min(upcoming) - day).days)


def calendar_flags(day: date) -> dict:
    exam = _in_ranges(day, EXAM_RANGES)
    fest = _in_ranges(day, FEST_RANGES)
    mess = day in MESS_CLOSED
    return {
        "is_exam": int(exam),
        "is_fest": int(fest),
        "is_mess_closed": int(mess),
        "is_weekend": int(day.weekday() >= 5),
        "is_allowance": int(day.day == 1),
        "days_to_exam": days_to_exam(day),
        "dow": day.weekday(),
        "month": day.month,
    }


def expected_orders(hostel: dict, day: date, slot: str, flags: dict) -> float:
    base = hostel["capacity"] / 22
    lam = base * SLOT_FACTOR[slot] * DOW_FACTOR[day.weekday()]
    if flags["is_exam"]:
        if slot == "late_night":
            lam *= 2.15
        elif slot == "dinner":
            lam *= 1.30
        else:
            lam *= 1.05
    if flags["is_fest"]:
        lam *= 1.70
    if flags["is_mess_closed"]:
        lam *= 2.30
    if flags["is_allowance"]:
        lam *= 1.18
    trend = 1 + 0.12 * ((day - START).days / 365)
    # Hostels farther from the gate order a little less often.
    lam *= 1 - 0.08 * hostel["distance_to_gate"]
    return max(lam * trend, 0.4)


def generate(seed: int = 42) -> pd.DataFrame:
    """Draw hostel A–I, then date, then slot. That order is part of seed 42."""
    rng = np.random.default_rng(seed)
    rows = []
    for index, hostel in enumerate(HOSTELS):
        day = START
        while day <= END:
            flags = calendar_flags(day)
            for slot_code, slot in enumerate(SLOTS):
                lam = expected_orders(hostel, day, slot, flags)
                orders = int(rng.poisson(lam))
                rows.append(
                    {
                        "hostel_id": hostel["id"],
                        "hostel_code": index,
                        "hostel_name": hostel["name"],
                        "nickname": hostel["nickname"],
                        "date": day,
                        "slot": slot,
                        "slot_code": slot_code,
                        "orders": orders,
                        "capacity": hostel["capacity"],
                        "veg_share": hostel["veg_share"],
                        "distance_to_gate": hostel["distance_to_gate"],
                        **flags,
                    }
                )
            day += timedelta(days=1)
    frame = pd.DataFrame(rows)
    frame["date"] = pd.to_datetime(frame["date"])
    return frame


def add_lag_features(frame: pd.DataFrame) -> pd.DataFrame:
    data = frame.sort_values(["hostel_id", "date", "slot_code"]).copy()
    grouped_slot = data.groupby(["hostel_id", "slot"], sort=False)["orders"]
    data["lag_day"] = grouped_slot.shift(1)
    data["lag_week"] = grouped_slot.shift(7)
    data["roll7"] = grouped_slot.transform(lambda series: series.shift(1).rolling(7, min_periods=7).mean())
    data["roll28"] = grouped_slot.transform(lambda series: series.shift(1).rolling(28, min_periods=28).mean())
    data["lag_slot"] = data.groupby("hostel_id", sort=False)["orders"].shift(1)
    return data
