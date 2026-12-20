from datetime import date

from fastapi.testclient import TestClient

from app.main import FOOTNOTE, app
from app.radar.forecast import get_bundle
from app.radar.generate import generate
from app.radar.simulate import reward_for_mean, simulate_batch


def test_rng_loop_is_hostel_date_slot():
    frame = generate()
    first = frame.iloc[0]
    assert first["hostel_id"] == "A"
    assert first["date"].date() == date(2025, 12, 15)
    assert first["slot"] == "breakfast"


def test_holdout_1260():
    client = TestClient(app)
    body = client.get("/api/radar").json()
    bundle = get_bundle()
    assert bundle["metrics"]["rows"] == 1260
    assert [row["label"] for row in body["metrics"]] == [
        "Seasonal naive",
        "7-day rolling mean",
        "LightGBM",
    ]
    for row in body["metrics"]:
        assert isinstance(row["mae"], float)
        assert isinstance(row["wape"], float)
        assert isinstance(row["peakSlotRecall"], float)
    assert body["footnote"] == FOOTNOTE
    assert body["dataLabel"] == "Simulated data"


def test_batching_24_orders():
    quiet = simulate_batch(24, 0)
    nudged = simulate_batch(24, 40)
    assert quiet == {
        "tripsBefore": 24,
        "tripsAfter": 21,
        "tripsSaved": 3,
        "savedPerStudent": 0.0,
        "unlocked": False,
        "etaChangeMinutes": 8,
        "joiners": 5,
    }
    assert nudged == {
        "tripsBefore": 24,
        "tripsAfter": 9,
        "tripsSaved": 15,
        "savedPerStudent": 33.33,
        "unlocked": True,
        "etaChangeMinutes": 8,
        "joiners": 20,
    }


def test_streak_reward_bands():
    assert reward_for_mean(10)["weeklyTarget"] == 5
    assert reward_for_mean(10)["reward"] == "Dineout 15% for the group"
    assert reward_for_mean(8)["weeklyTarget"] == 4
    assert reward_for_mean(8)["reward"] == "Free delivery on the next pooled order"
    assert reward_for_mean(4)["weeklyTarget"] == 2
    assert reward_for_mean(4)["reward"] == "₹40 off the next pooled order"
    client = TestClient(app)
    streaks = client.get("/api/radar").json()["streaks"]
    targets = [row["weeklyTarget"] for row in streaks]
    assert len(targets) == 9
    assert len(set(targets)) > 1


def test_heatmap_friday():
    client = TestClient(app)
    body = client.get("/api/radar/heatmap").json()
    assert body["date"] == "2026-12-11"
    assert body["weekday"] == "Friday"
    assert len(body["cells"]) == 45
