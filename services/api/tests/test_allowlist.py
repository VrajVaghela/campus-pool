import asyncio
import sys
import types

import pytest

from app.config import Settings
from app.swiggy.adapter import SwiggyAdapter
from app.swiggy.allowlist import ALLOWLIST_ORDER, ReadOnlyViolation


def test_allowlist_contents():
    assert list(ALLOWLIST_ORDER) == [
        "search_restaurants",
        "search_menu",
        "get_restaurant_menu",
        "fetch_food_coupons",
        "get_addresses",
        "search_restaurants_dineout",
        "get_restaurant_details",
        "get_available_slots",
    ]


def test_forbidden_tools_raise_before_network(monkeypatch):
    created = {"n": 0}
    package = types.ModuleType("langchain_mcp_adapters")
    client_mod = types.ModuleType("langchain_mcp_adapters.client")

    class MultiServerMCPClient:
        def __init__(self, *args, **kwargs):
            created["n"] += 1
            raise AssertionError("MultiServerMCPClient was constructed")

    client_mod.MultiServerMCPClient = MultiServerMCPClient
    monkeypatch.setitem(sys.modules, "langchain_mcp_adapters", package)
    monkeypatch.setitem(sys.modules, "langchain_mcp_adapters.client", client_mod)

    forbidden = (
        "place_food_order",
        "book_table",
        "update_food_cart",
        "apply_food_coupon",
        "get_food_cart",
        "not_a_tool",
    )

    async def run():
        mock = SwiggyAdapter(Settings(swiggy_mode="mock", swiggy_access_token=""))
        live = SwiggyAdapter(Settings(swiggy_mode="live", swiggy_access_token="test-token"))
        blank = SwiggyAdapter(Settings(swiggy_mode="live", swiggy_access_token="  "))
        for adapter in (mock, live):
            for name in forbidden:
                with pytest.raises(ReadOnlyViolation):
                    await adapter.call(name, {})
        with pytest.raises(RuntimeError, match="SWIGGY_ACCESS_TOKEN"):
            await blank.call("search_restaurants", {"query": "biryani"})

    asyncio.run(run())
    assert created["n"] == 0
