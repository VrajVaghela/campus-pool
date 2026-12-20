"""The only Swiggy MCP tools this backend will call.

Mutating tools are rejected by name before any client, fixture, or network
call. Tests import this set and prove place_food_order, book_table, and
update_food_cart cannot pass.
"""

from __future__ import annotations


class ReadOnlyViolation(Exception):
    """Raised when code tries to call a tool outside the read-only allowlist."""


# The eight tools the graph calls, in the order health reports them.
# get_food_cart and render_restaurants_dineout are intentionally absent.
ALLOWLIST_ORDER: tuple[str, ...] = (
    "search_restaurants",
    "search_menu",
    "get_restaurant_menu",
    "fetch_food_coupons",
    "get_addresses",
    "search_restaurants_dineout",
    "get_restaurant_details",
    "get_available_slots",
)
ALLOWLIST: frozenset[str] = frozenset(ALLOWLIST_ORDER)

# Named so tests can loop the tools the demo must never reach, including the
# three called out in the brief.
FORBIDDEN: frozenset[str] = frozenset(
    {
        "place_food_order",
        "book_table",
        "update_food_cart",
        "apply_food_coupon",
        "flush_food_cart",
        "confirm_order",
        "create_cart",
        "create_address",
        "delete_address",
        "check_payment_status",
        "create_event_cart",
        "place_event_order",
        "checkout",
        "update_cart",
        "clear_cart",
        "report_error",
    }
)


def assert_readonly(tool_name: str) -> None:
    if tool_name not in ALLOWLIST:
        raise ReadOnlyViolation(
            f"{tool_name} is not on the read-only allowlist. "
            "Campus Pool keeps its own cart and never places an order, "
            "books a table, or writes to a Swiggy cart."
        )
