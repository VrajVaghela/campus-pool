"""The only public Swiggy entry. The allowlist check runs before any fixture or client import."""

from __future__ import annotations

from typing import Any

from app.config import Settings
from app.swiggy.allowlist import assert_readonly
from app.swiggy.mock import MockSwiggyAdapter

FOOD_URL = "https://mcp.swiggy.com/food"
DINEOUT_URL = "https://mcp.swiggy.com/dineout"


def normalize_mode(value: str | None) -> str:
    mode = (value or "").strip().lower()
    if mode in ("", "mock"):
        return "mock"
    if mode == "live":
        return "live"
    return "invalid"


class SwiggyAdapter:
    def __init__(self, settings: Settings):
        self.mode = normalize_mode(settings.swiggy_mode)
        self.token = (settings.swiggy_access_token or "").strip()
        self._mock = MockSwiggyAdapter()
        self._live: Any = None
        self.label = "Live Swiggy MCP" if self.mode == "live" else self._mock.label

    async def call(self, tool: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
        assert_readonly(tool)
        if self.mode == "live":
            if not self.token:
                raise RuntimeError("SWIGGY_ACCESS_TOKEN is required when SWIGGY_MODE is live")
            if self._live is None:
                from app.swiggy.live import LiveSwiggyAdapter

                self._live = LiveSwiggyAdapter(self.token)
            return await self._live.call(tool, arguments)
        if self.mode != "mock":
            raise RuntimeError("SWIGGY_MODE must be mock or live")
        return await self._mock.call(tool, arguments)


def build_adapter(settings: Settings) -> SwiggyAdapter:
    return SwiggyAdapter(settings)
