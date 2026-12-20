"""FastAPI surface for Campus Pool and Hostel Demand Radar."""

from __future__ import annotations

import math
from datetime import date

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.agent.rooms import create_room, get_room, post_message, public_room, reset_room, run_demo
from app.config import get_settings
from app.radar.forecast import get_bundle
from app.radar.simulate import recommend_streaks, simulate_batch
from app.swiggy.adapter import normalize_mode
from app.swiggy.allowlist import ALLOWLIST_ORDER

app = FastAPI(title="Campus Pool", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class MessageIn(BaseModel):
    memberId: str
    text: str


class BatchIn(BaseModel):
    orders: int
    incentive: int


FOOTNOTE = (
    "LightGBM sees the exam, fest, mess-closed, and allowance flags. "
    "The baselines are last week and a 7-day mean. "
    "A lower error is expected on this simulated series. This is not a campus measurement."
)
STREAK_INTRO = (
    "The target uses each hostel's own historical late-night average (10 PM–2 AM), "
    "not a single weekly total. Pooled orders are 35% of that average. The target is a 20% stretch."
)
SCENARIO_LINE = "This is a scenario, not a measured result."
BATCH_INCENTIVES = {0, 5, 10, 15, 20, 25, 30, 35, 40}


def _mode_known() -> None:
    if normalize_mode(get_settings().swiggy_mode) == "invalid":
        raise HTTPException(400, "SWIGGY_MODE must be mock or live")


def _pool_ready() -> None:
    _mode_known()
    settings = get_settings()
    if normalize_mode(settings.swiggy_mode) == "live" and not (settings.swiggy_access_token or "").strip():
        raise HTTPException(400, "SWIGGY_ACCESS_TOKEN is required when SWIGGY_MODE is live")


def _display(value: float) -> int:
    return math.floor(float(value) + 0.5)


@app.get("/api/health")
def health():
    settings = get_settings()
    mode = normalize_mode(settings.swiggy_mode)
    return {
        "mode": "live" if mode == "live" else "mock",
        "llmKeySet": bool((settings.llm_api_key or "").strip()),
        "allowlist": list(ALLOWLIST_ORDER),
    }


@app.post("/api/pool/rooms", status_code=201)
def open_room():
    _pool_ready()
    return public_room(create_room())


@app.get("/api/pool/rooms/{room_id}")
def read_room(room_id: str):
    _pool_ready()
    room = get_room(room_id)
    if room is None:
        raise HTTPException(404, "Unknown room")
    return public_room(room)


@app.post("/api/pool/rooms/{room_id}/messages")
async def send_message(room_id: str, body: MessageIn):
    _pool_ready()
    if get_room(room_id) is None:
        raise HTTPException(404, "Unknown room")
    try:
        room = await post_message(room_id, body.memberId, body.text)
    except KeyError:
        raise HTTPException(400, "Unknown member")
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    except Exception:
        raise HTTPException(400, "Swiggy call failed.")
    return public_room(room)


@app.post("/api/pool/rooms/{room_id}/demo")
async def demo(room_id: str):
    _pool_ready()
    if get_room(room_id) is None:
        raise HTTPException(404, "Unknown room")
    room = await run_demo(room_id)
    return public_room(room)


@app.post("/api/pool/rooms/{room_id}/reset")
def reset(room_id: str):
    _pool_ready()
    room = reset_room(room_id)
    if room is None:
        raise HTTPException(404, "Unknown room")
    return public_room(room)


def _metric_rows(metrics: dict) -> list[dict]:
    return [
        {"label": "Seasonal naive", **metrics["seasonalNaive"]},
        {"label": "7-day rolling mean", **metrics["rollingMean7"]},
        {"label": "LightGBM", **metrics["lightgbm"]},
    ]


def _events(impact: list[dict]) -> dict:
    by_id = {row["id"]: row["uplift"] for row in impact}
    return {
        "examLateNight": by_id["exam_late_night"],
        "fest": by_id["fest"],
        "messClosed": by_id["mess_closed"],
    }


def _heatmap(bundle: dict) -> list[dict]:
    import pandas as pd

    test = bundle["test"]
    subset = test[test["date"] == pd.Timestamp(date(2026, 12, 11))]
    return [
        {"hostelId": row.hostel_id, "slot": row.slot, "orders": _display(row.forecast)}
        for row in subset.itertuples(index=False)
    ]


def _series(bundle: dict) -> list[dict]:
    test = bundle["test"]
    subset = test[(test["hostel_id"] == "C") & (test["slot"] == "late_night")].sort_values("date")
    return [
        {"date": row.date.date().isoformat(), "actual": int(row.orders), "forecast": _display(row.forecast)}
        for row in subset.itertuples(index=False)
    ]


def _next7(bundle: dict) -> list[dict]:
    future = bundle["future"]
    subset = future[future["hostel_id"] == "C"]
    return [
        {"date": row.date, "slot": row.slot, "orders": _display(row.forecast)}
        for row in subset.itertuples(index=False)
    ]


def _cell_orders(bundle: dict) -> int:
    for cell in _heatmap(bundle):
        if cell["hostelId"] == "C" and cell["slot"] == "late_night":
            return cell["orders"]
    return 0


@app.get("/api/radar")
def radar():
    _mode_known()
    bundle = get_bundle()
    streaks = recommend_streaks(bundle["lateNightMeans"], bundle["hostels"])
    return {
        "dataLabel": "Simulated data",
        "footnote": FOOTNOTE,
        "streakIntro": STREAK_INTRO,
        "scenarioLine": SCENARIO_LINE,
        "metrics": _metric_rows(bundle["metrics"]),
        "events": _events(bundle["eventImpact"]),
        "streaks": streaks,
        "next7Days": _next7(bundle),
        "selectedOrders": _cell_orders(bundle),
    }


@app.get("/api/radar/heatmap")
def radar_heatmap():
    _mode_known()
    return {
        "dataLabel": "Simulated data",
        "date": "2026-12-11",
        "weekday": "Friday",
        "cells": _heatmap(get_bundle()),
    }


@app.get("/api/radar/series")
def radar_series():
    _mode_known()
    return {
        "dataLabel": "Simulated data",
        "hostelId": "C",
        "slot": "late_night",
        "points": _series(get_bundle()),
    }


@app.post("/api/radar/batching")
def radar_batching(body: BatchIn):
    _mode_known()
    if body.orders < 0 or body.incentive not in BATCH_INCENTIVES:
        raise HTTPException(400, "Invalid batching input")
    result = simulate_batch(body.orders, body.incentive)
    return {"dataLabel": "Simulated data", **result}
