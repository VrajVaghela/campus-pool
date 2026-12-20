"""Live Swiggy MCP client. Header auth, read-only tools, sequential connect.

The guard runs before the SDK is imported and before any HTTP call, so a
forbidden tool name never leaves the process.
"""

from __future__ import annotations

from typing import Any

from app.swiggy.allowlist import ALLOWLIST, assert_readonly

FOOD_URL = "https://mcp.swiggy.com/food"
DINEOUT_URL = "https://mcp.swiggy.com/dineout"


class LiveSwiggyAdapter:
    mode = "live"
    label = "Live Swiggy MCP"

    def __init__(self, token: str):
        if not token:
            raise RuntimeError("SWIGGY_MODE=live requires SWIGGY_ACCESS_TOKEN")
        self.token = token
        self._tools: dict[str, Any] | None = None
        self._clients: list[Any] = []

    async def call(self, tool: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
        assert_readonly(tool)
        tools = await self._load_tools()
        selected = tools.get(tool)
        if selected is None:
            raise RuntimeError(
                f"{tool} is allowlisted but was not returned by the signed-in Swiggy session"
            )
        raw = await selected.ainvoke(arguments or {})
        return _unwrap(raw)

    async def _load_tools(self) -> dict[str, Any]:
        if self._tools is not None:
            return self._tools
        from langchain_mcp_adapters.client import MultiServerMCPClient

        headers = {"Authorization": f"Bearer {self.token}"}
        merged: dict[str, Any] = {}
        # Docs say to connect servers one at a time, Food then Dineout.
        for name, url in (("swiggy-food", FOOD_URL), ("swiggy-dineout", DINEOUT_URL)):
            client = MultiServerMCPClient(
                {
                    name: {
                        "url": url,
                        "transport": "streamable_http",
                        "headers": headers,
                    }
                }
            )
            self._clients.append(client)
            listed = await client.get_tools()
            for item in listed:
                if item.name in ALLOWLIST and item.name not in merged:
                    merged[item.name] = item
        self._tools = merged
        return merged


def _unwrap(raw: Any) -> dict[str, Any]:
    """Read structuredContent.data, matching the Swiggy builder docs."""
    if isinstance(raw, dict):
        structured = raw.get("structuredContent")
        if isinstance(structured, dict):
            if structured.get("success") is False:
                message = (structured.get("error") or {}).get("message") or "Swiggy tool failed"
                raise RuntimeError(message)
            data = structured.get("data")
            if isinstance(data, dict):
                return data
            return structured
        if isinstance(raw.get("data"), dict):
            return raw["data"]
        return raw
    if isinstance(raw, str):
        import json

        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            return {"message": raw}
        return _unwrap(parsed)
    return {"message": str(raw)}
