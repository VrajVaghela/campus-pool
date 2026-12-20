import json

import app.agent.rooms as rooms
from fastapi.testclient import TestClient

from app.agent.parse import keyword_parse
from app.main import app

json_dumps = json.dumps


def _reset(monkeypatch, key=""):
    monkeypatch.setenv("LLM_API_KEY", key)
    monkeypatch.setenv("SWIGGY_MODE", "mock")
    monkeypatch.setenv("SWIGGY_ACCESS_TOKEN", "")
    rooms._GRAPH = None
    rooms._ADAPTER = None
    rooms.ROOMS.clear()


def test_keyword_parser_cuj1_lines():
    diya = keyword_parse("Late night? I'm in. Veg, under ₹150. Craving a paneer roll.")
    assert diya["budget"] == 150
    assert diya["diet"] == "veg"
    assert diya["likes"] == ["paneer roll"]
    assert diya["intent"] == "preference"

    aarav = keyword_parse("Biryani for me. Non-veg, budget ₹200.")
    assert aarav["budget"] == 200
    assert aarav["diet"] == "non-veg"
    assert aarav["likes"] == ["biryani"]
    assert aarav["intent"] == "preference"

    kabir = keyword_parse("Egg roll sounds good. Egg is fine, around ₹120.")
    assert kabir["budget"] == 120
    assert kabir["diet"] == "egg"
    assert kabir["likes"] == ["egg roll"]
    assert kabir["intent"] == "preference"

    you = keyword_parse("Veg manchurian please, budget ₹160. That's everyone, let's go.")
    assert you["budget"] == 160
    assert you["diet"] == "veg"
    assert you["likes"] == ["veg manchurian"]
    assert you["intent"] == "go"


def test_diya_only_does_not_order(monkeypatch):
    _reset(monkeypatch)
    client = TestClient(app)
    opened = client.post("/api/pool/rooms", json={})
    assert opened.status_code == 201
    room_id = opened.json()["id"]
    first = client.post(
        f"/api/pool/rooms/{room_id}/messages",
        json={"memberId": "diya", "text": "Late night? I'm in. Veg, under ₹150. Craving a paneer roll."},
    )
    assert first.status_code == 200
    body = first.json()
    assert body["order"] is None
    assert body["dineout"] is None
    assert body["messages"][-1]["poolieText"] == "Diya is in. Who else is in?"


def test_cuj1_demo_money(monkeypatch):
    _reset(monkeypatch)
    client = TestClient(app)
    opened = client.post("/api/pool/rooms", json={})
    room_id = opened.json()["id"]
    done = client.post(f"/api/pool/rooms/{room_id}/demo")
    assert done.status_code == 200, done.text
    body = done.json()
    order = body["order"]
    assert order["restaurantId"] == "rest_spice"
    assert order["restaurantName"] == "Spice Route Kitchen"
    assert [(line["name"], line["priceRupees"]) for line in order["lines"]] == [
        ("Paneer Roll", 120),
        ("Chicken Dum Biryani", 180),
        ("Egg Roll", 110),
        ("Veg Manchurian", 140),
    ]
    assert [line["dietLabel"] for line in order["lines"]] == ["Veg", "Non-veg", "Egg", "Veg"]
    assert order["couponCode"] == "POOL50"
    assert order["discountRupees"] == 50
    assert order["grandTotalRupees"] == 566
    assert [due["dueRupees"] for due in order["dues"]] == [124, 184, 114, 144]
    assert order["settlementText"] == (
        "You would pay Swiggy ₹566. Diya sends you ₹124. Aarav sends you ₹184. "
        "Kabir sends you ₹114. Your own due is ₹144. This app collects no payment."
    )
    assert body["dineout"]["restaurantId"] == "dout_terrace"
    assert body["dineout"]["selectedTime"] == "8:30 PM"
    assert body["dineout"]["perHeadRupees"] == 350
    assert body["dineout"]["isFree"] is True
    assert body["dineout"]["booked"] is False
    assert body["badge"] == "Simulated Swiggy data"


def test_llm_empty_key_makes_no_request(monkeypatch):
    _reset(monkeypatch, key="")

    class Boom:
        def __init__(self, *args, **kwargs):
            raise AssertionError("model socket opened")

    monkeypatch.setattr("httpx.AsyncClient", Boom)
    client = TestClient(app)
    opened = client.post("/api/pool/rooms", json={})
    done = client.post(f"/api/pool/rooms/{opened.json()['id']}/demo")
    assert done.status_code == 200
    assert done.json()["order"]["grandTotalRupees"] == 566


def test_llm_non_json_keeps_cuj1_money(monkeypatch):
    _reset(monkeypatch, key="test-key")

    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {"choices": [{"message": {"content": "not json"}}]}

    class FakeClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def post(self, *args, **kwargs):
            return FakeResponse()

    monkeypatch.setattr("httpx.AsyncClient", FakeClient)
    client = TestClient(app)
    opened = client.post("/api/pool/rooms", json={})
    done = client.post(f"/api/pool/rooms/{opened.json()['id']}/demo")
    assert done.status_code == 200, done.text
    body = done.json()
    assert body["order"]["grandTotalRupees"] == 566
    assert body["order"]["couponCode"] == "POOL50"
    assert body["messages"][0]["poolieText"] == "Diya is in. Who else is in?"
    assert "₹" not in body["messages"][-1]["poolieText"]


def test_llm_gemini_fenced_json_drives_prefs_and_reworded_reply(monkeypatch):
    _reset(monkeypatch, key="test-key")
    monkeypatch.setenv("LLM_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/")
    monkeypatch.setenv("LLM_MODEL", "gemini-2.5-flash")
    parse_payloads = []

    parses = {
        "Late night? I'm in. Veg, under ₹150. Craving a paneer roll.": {
            "budget": "under ₹150",
            "diet": "veg",
            "likes": ["paneer roll"],
            "dislikes": [],
            "allergies": [],
            "intent": "order_food",
        },
        "Biryani for me. Non-veg, budget ₹200.": {
            "budget": "₹200",
            "diet": "non-veg",
            "likes": ["biryani"],
            "dislikes": [],
            "allergies": [],
            "intent": "order_food",
        },
        "Egg roll sounds good. Egg is fine, around ₹120.": {
            "budget": "around ₹120",
            "diet": "egg",
            "likes": ["egg roll"],
            "dislikes": [],
            "allergies": [],
            "intent": "order_food",
        },
        "Veg manchurian please, budget ₹160. That's everyone, let's go.": {
            "budget": "₹160",
            "diet": "veg",
            "likes": ["veg manchurian"],
            "dislikes": [],
            "allergies": [],
            "intent": "go",
        },
    }

    class FakeResponse:
        def __init__(self, content):
            self._content = content

        def raise_for_status(self):
            return None

        def json(self):
            return {"choices": [{"message": {"content": self._content}}]}

    class FakeClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def post(self, url, headers=None, json=None):
            payload = json or {}
            system = payload["messages"][0]["content"]
            user = payload["messages"][1]["content"]
            if "JSON object" in system:
                parse_payloads.append(payload)
                body = parses[user]
                return FakeResponse("```json\n" + json_dumps(body) + "\n```")
            return FakeResponse(f"Reworded: {user}")

    monkeypatch.setattr("httpx.AsyncClient", FakeClient)
    client = TestClient(app)
    opened = client.post("/api/pool/rooms", json={})
    room_id = opened.json()["id"]
    first = client.post(
        f"/api/pool/rooms/{room_id}/messages",
        json={"memberId": "diya", "text": "Late night? I'm in. Veg, under ₹150. Craving a paneer roll."},
    )
    assert first.status_code == 200, first.text
    assert first.json()["messages"][-1]["poolieText"] == "Reworded: Diya is in. Who else is in?"
    done = client.post(f"/api/pool/rooms/{room_id}/demo")
    assert done.status_code == 200, done.text
    body = done.json()
    assert body["order"]["grandTotalRupees"] == 566
    assert body["order"]["couponCode"] == "POOL50"
    assert [due["dueRupees"] for due in body["order"]["dues"]] == [124, 184, 114, 144]
    assert body["dineout"]["selectedTime"] == "8:30 PM"
    assert body["dineout"]["booked"] is False
    assert body["messages"][0]["poolieText"].startswith("Reworded:")
    assert body["messages"][-1]["poolieText"].startswith("Reworded:")
    assert parse_payloads
    assert all(item.get("response_format") == {"type": "json_object"} for item in parse_payloads)
    assert all(item.get("model") == "gemini-2.5-flash" for item in parse_payloads)
