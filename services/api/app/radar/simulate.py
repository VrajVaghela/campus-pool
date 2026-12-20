"""Batching-slot nudge and Campus Streaks, both driven by the forecast."""

from __future__ import annotations

import math


ADOPTION = 0.35
STRETCH = 1.2
DELIVERY_FEE = 40
RIDER_CAPACITY = 4


def _money(value: float) -> float:
    return float(f"{value:.2f}")


def simulate_batch(orders: int, incentive: int, threshold: int = 3) -> dict:
    orders = int(orders)
    incentive = int(incentive)
    if orders == 0:
        return {
            "tripsBefore": 0,
            "tripsAfter": 0,
            "tripsSaved": 0,
            "savedPerStudent": 0.0,
            "unlocked": False,
            "etaChangeMinutes": 0,
            "joiners": 0,
        }
    join_rate = min(0.92, 0.22 + (incentive / 40) * 0.62)
    joiners = int(round(orders * join_rate))
    unlocked = joiners >= threshold and incentive > 0
    solo = orders - joiners
    trips_before = orders
    batched = math.ceil(joiners / RIDER_CAPACITY) if joiners else 0
    trips_after = solo + batched
    trips_saved = max(0, trips_before - trips_after)
    joiner_fee = max(0, DELIVERY_FEE - incentive) if unlocked else DELIVERY_FEE
    total_fees = solo * DELIVERY_FEE + joiners * joiner_fee
    saved_per_student = DELIVERY_FEE - (total_fees / orders)
    return {
        "tripsBefore": trips_before,
        "tripsAfter": trips_after,
        "tripsSaved": trips_saved,
        "savedPerStudent": _money(saved_per_student),
        "unlocked": unlocked,
        "etaChangeMinutes": 8 if joiners >= 1 else 0,
        "joiners": joiners,
    }


def reward_for_mean(late_night_mean: float) -> dict:
    pooled = float(late_night_mean) * ADOPTION
    target = min(7, max(2, math.ceil(pooled * STRETCH)))
    if target >= 5:
        reward = "Dineout 15% for the group"
    elif target >= 3:
        reward = "Free delivery on the next pooled order"
    else:
        reward = "₹40 off the next pooled order"
    return {
        "lateNightMean": float(late_night_mean),
        "pooledOrders": pooled,
        "weeklyTarget": target,
        "reward": reward,
    }


def recommend_streaks(means_by_hostel: dict[str, float], hostels: list[dict]) -> list[dict]:
    streaks = []
    for hostel in hostels:
        row = reward_for_mean(means_by_hostel.get(hostel["id"], 0.0))
        streaks.append({"hostelId": hostel["id"], **row})
    return streaks
