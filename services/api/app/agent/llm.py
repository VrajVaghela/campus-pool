"""OpenAI-compatible chat calls for parsing and phrasing.

No key: callers keep the deterministic parser and the template reply.
Any provider that speaks POST {base}/chat/completions works (OpenAI, Gemini,
xAI, Groq, OpenRouter).
"""

from __future__ import annotations

import json
import re

import httpx

from app.agent.parse import DISHES, normalize_llm_prefs
from app.config import get_settings

PARSE_SYSTEM = """You extract hostel food-order preferences from one roommate message.
Return a single JSON object and nothing else. No markdown, no code fences, no commentary.
Use exactly these keys:
{
  "budget": <integer rupees from 10 to 9999, or null>,
  "diet": <"veg" | "egg" | "non-veg" | null>,
  "likes": <array of dish name strings, or []>,
  "dislikes": <array of strings, or []>,
  "allergies": <array of strings, or []>,
  "intent": <"preference" | "go" | "edit" | "dineout" | "chat">
}
budget must be a JSON number, never a string, and never include ₹, Rs, INR, or words such as under or around.
diet must be exactly veg, egg, non-veg, or null.
intent must be exactly one of: preference, go, edit, dineout, chat.
Use preference when the speaker states food constraints. Use go only when they say the group should order now.
"""
PHRASE_SYSTEM = "Rephrase the sentence. Do not add dishes, restaurants, or amounts."

_FENCE_RE = re.compile(r"```(?:json|JSON)?\s*([\s\S]*?)\s*```", re.I)
_JSON_MODE_FALLBACK_STATUSES = {400, 404, 415, 422, 501}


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
        message = await self._chat(PARSE_SYSTEM, text, json_mode=True)
        if message.get("tool_calls"):
            return None
        parsed = _json_object(_message_text(message.get("content")))
        if parsed is None:
            return None
        return normalize_llm_prefs(parsed)

    async def phrase(self, template: str) -> str:
        if not self.enabled:
            return template
        try:
            message = await self._chat(PHRASE_SYSTEM, template)
        except Exception:
            return template
        if message.get("tool_calls"):
            return template
        text = _message_text(message.get("content")) or ""
        if not text.strip() or len(text) > 500:
            return template
        if not _rephrase_ok(text, template):
            return template
        return text

    async def _chat(self, system: str, user: str, json_mode: bool = False) -> dict:
        try:
            return await self._post(system, user, json_mode=json_mode)
        except httpx.HTTPStatusError as exc:
            if json_mode and exc.response is not None and exc.response.status_code in _JSON_MODE_FALLBACK_STATUSES:
                return await self._post(system, user, json_mode=False)
            raise

    async def _post(self, system: str, user: str, json_mode: bool = False) -> dict:
        url = f"{self.base_url}/chat/completions"
        payload = {
            "model": self.model,
            "temperature": 0,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}
        headers = {"Authorization": f"Bearer {self.api_key}"}
        async with httpx.AsyncClient(timeout=8.0) as client:
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            body = response.json()
        return body["choices"][0]["message"]


def _message_text(content) -> str | None:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                text = item.get("text")
                if isinstance(text, str):
                    parts.append(text)
        return "".join(parts) if parts else None
    return None


def _json_object(text: str | None) -> dict | None:
    if not isinstance(text, str):
        return None
    raw = text.strip().lstrip("\ufeff")
    if not raw:
        return None
    candidates = [raw]
    fenced = _FENCE_RE.search(raw)
    if fenced:
        candidates.insert(0, fenced.group(1).strip())
    start = raw.find("{")
    end = raw.rfind("}")
    if start != -1 and end > start:
        candidates.append(raw[start : end + 1])
    seen: set[str] = set()
    for candidate in candidates:
        if not candidate or candidate in seen:
            continue
        seen.add(candidate)
        try:
            parsed = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            return parsed
    return None


def _rephrase_ok(reply: str, template: str) -> bool:
    if "₹" in reply and "₹" not in template:
        return False
    reply_lower = reply.lower()
    template_lower = template.lower()
    for phrase in DISHES:
        if phrase in reply_lower and phrase not in template_lower:
            return False
    return True
