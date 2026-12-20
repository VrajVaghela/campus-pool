import asyncio
import json

import httpx

from app.agent.llm import PARSE_SYSTEM, LLMClient, _json_object
from app.agent.parse import keyword_parse, merge_prefs, normalize_llm_prefs


def test_json_object_accepts_plain_and_fenced_json():
    payload = {"budget": 200, "diet": "non-veg", "intent": "preference"}
    assert _json_object(json.dumps(payload)) == payload
    fenced = "```json\n" + json.dumps(payload) + "\n```"
    assert _json_object(fenced) == payload
    wrapped = "Here is the result:\n```\n" + json.dumps(payload) + "\n```\n"
    assert _json_object(wrapped) == payload
    assert _json_object("not json") is None
    assert _json_object("[1, 2]") is None


def test_normalize_string_budgets_and_intent_aliases():
    rupee = normalize_llm_prefs({"budget": "₹200", "intent": "order_food", "diet": "Non-Veg"})
    assert rupee["budget"] == 200
    assert rupee["intent"] == "preference"
    assert rupee["diet"] == "non-veg"

    under = normalize_llm_prefs({"budget": "under ₹150", "intent": "order_food"})
    assert under["budget"] == 150
    assert under["intent"] == "preference"

    bare = normalize_llm_prefs({"budget": "200"})
    assert bare["budget"] == 200

    merged = merge_prefs(
        {
            "budget": "₹200",
            "diet": "non-veg",
            "likes": ["biryani"],
            "dislikes": [],
            "allergies": [],
            "intent": "order_food",
        },
        keyword_parse("hello"),
    )
    assert merged["budget"] == 200
    assert merged["diet"] == "non-veg"
    assert merged["likes"] == ["biryani"]
    assert merged["intent"] == "preference"


class _FakeResponse:
    def __init__(self, content, status_code=200):
        self._content = content
        self.status_code = status_code
        self.request = httpx.Request("POST", "https://example.test/chat/completions")

    def raise_for_status(self):
        if self.status_code >= 400:
            raise httpx.HTTPStatusError(
                "error",
                request=self.request,
                response=httpx.Response(self.status_code, request=self.request),
            )

    def json(self):
        return {"choices": [{"message": {"content": self._content}}]}


def _client_with_handler(monkeypatch, handler):
    monkeypatch.setenv("LLM_API_KEY", "test-key")
    monkeypatch.setenv("LLM_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/")
    monkeypatch.setenv("LLM_MODEL", "gemini-2.5-flash")

    class FakeClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def post(self, url, headers=None, json=None):
            return handler(url, headers, json)

    monkeypatch.setattr("httpx.AsyncClient", FakeClient)
    return LLMClient()


def test_parse_requests_json_mode_and_reads_fenced_gemini_json(monkeypatch):
    seen = []

    def handler(url, headers, payload):
        seen.append(payload)
        body = {
            "budget": "₹200",
            "diet": "non-veg",
            "likes": ["biryani"],
            "dislikes": [],
            "allergies": [],
            "intent": "order_food",
        }
        return _FakeResponse("```json\n" + json.dumps(body) + "\n```")

    client = _client_with_handler(monkeypatch, handler)
    parsed = asyncio.run(client.parse("Biryani for me. Non-veg, budget ₹200."))
    assert parsed["budget"] == 200
    assert parsed["intent"] == "preference"
    assert parsed["diet"] == "non-veg"
    assert seen[0]["response_format"] == {"type": "json_object"}
    assert seen[0]["model"] == "gemini-2.5-flash"
    assert seen[0]["messages"][0]["content"] == PARSE_SYSTEM
    assert "budget must be a JSON number" in PARSE_SYSTEM


def test_parse_retries_without_json_mode_when_endpoint_rejects_it(monkeypatch):
    seen = []

    def handler(url, headers, payload):
        seen.append(payload)
        if payload.get("response_format"):
            return _FakeResponse("unsupported", status_code=400)
        body = {
            "budget": "under ₹150",
            "diet": "veg",
            "likes": ["paneer roll"],
            "dislikes": [],
            "allergies": [],
            "intent": "preference",
        }
        return _FakeResponse(json.dumps(body))

    client = _client_with_handler(monkeypatch, handler)
    parsed = asyncio.run(client.parse("Veg, under ₹150. Craving a paneer roll."))
    assert parsed["budget"] == 150
    assert parsed["likes"] == ["paneer roll"]
    assert "response_format" in seen[0]
    assert "response_format" not in seen[1]


def test_parse_non_json_returns_none(monkeypatch):
    def handler(url, headers, payload):
        return _FakeResponse("not json")

    client = _client_with_handler(monkeypatch, handler)
    assert asyncio.run(client.parse("Veg, under ₹150.")) is None


def test_empty_key_parse_makes_no_request(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "")

    class Boom:
        def __init__(self, *args, **kwargs):
            raise AssertionError("model socket opened")

    monkeypatch.setattr("httpx.AsyncClient", Boom)
    client = LLMClient()
    assert client.enabled is False
    assert asyncio.run(client.parse("Veg, under ₹150.")) is None
