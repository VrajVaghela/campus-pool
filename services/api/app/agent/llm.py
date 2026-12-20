"""OpenAI-compatible chat calls for parsing and phrasing.

No key: callers keep the deterministic parser and the template reply.
Any provider that speaks POST {base}/chat/completions works (OpenAI, xAI,
Groq, OpenRouter).
"""

from __future__ import annotations

import json

import httpx

from app.agent.parse import DISHES
from app.config import get_settings

PARSE_SYSTEM = "Return JSON only with keys budget, diet, likes, dislikes, allergies, and intent."
PHRASE_SYSTEM = "Rephrase the sentence. Do not add dishes, restaurants, or amounts."


class LLMClient:
    def __init__(self):
        settings = get_settings()
        self.api_key = settings.llm_api_key.strip()
        base = (settings.llm_base_url or "").strip()
        self.base_url = (base or "https://api.openai.com/v1").rstrip("/")
        self.model = (settings.llm_model or "").strip() or "gpt-4o-mini"

    @property
    def enabled(self) -> bool:
        return bool(self.api_key)

    async def parse(self, text: str) -> dict | None:
        if not self.enabled:
            return None
        message = await self._chat(PARSE_SYSTEM, text)
        if message.get("tool_calls"):
            return None
        return _json_object(message.get("content"))

    async def phrase(self, template: str) -> str:
        if not self.enabled:
            return template
        try:
            message = await self._chat(PHRASE_SYSTEM, template)
        except Exception:
            return template
        if message.get("tool_calls"):
            return template
        text = message.get("content") or ""
        if not isinstance(text, str) or not text.strip() or len(text) > 500:
            return template
        if not _rephrase_ok(text, template):
            return template
        return text

    async def _chat(self, system: str, user: str) -> dict:
        url = f"{self.base_url}/chat/completions"
        payload = {
            "model": self.model,
            "temperature": 0,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        headers = {"Authorization": f"Bearer {self.api_key}"}
        async with httpx.AsyncClient(timeout=8.0) as client:
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            body = response.json()
        return body["choices"][0]["message"]


def _json_object(text: str | None) -> dict | None:
    if not isinstance(text, str):
        return None
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        return None
    return parsed if isinstance(parsed, dict) else None


def _rephrase_ok(reply: str, template: str) -> bool:
    if "₹" in reply and "₹" not in template:
        return False
    reply_lower = reply.lower()
    template_lower = template.lower()
    for phrase in DISHES:
        if phrase in reply_lower and phrase not in template_lower:
            return False
    return True
