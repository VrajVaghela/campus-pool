"""Fixed-step Campus Pool agent.

parse -> collect -> discover -> match -> cart -> coupons -> split -> dineout -> present

Maths never goes through the model. The model only parses a message and
rewrites a briefing the code already computed.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, TypedDict
from uuid import uuid4
from zoneinfo import ZoneInfo

from langgraph.graph import END, StateGraph

from app.agent.coupons import choose_coupon
from app.agent.llm import LLMClient
from app.agent.parse import keyword_parse, merge_prefs
from app.agent.scoring import (
    active_members,
    component_scores,
    over_budget,
    parse_rupees,
    pick_item,
    primary_query,
)
from app.agent.split import split_bill
from app.swiggy.fixtures import CAMPUS

IST = ZoneInfo("Asia/Kolkata")


class PoolState(TypedDict, total=False):
    messages: list
    members: dict
    hostel: dict
    stage: str
    route: str
    last_intent: str
    incoming_text: str
    incoming_member: str
    candidates: list
    chosen: dict | None
    picks: list
    cart_items: list
    coupon: dict
    money: dict
    dineout: dict | None
    tool_trace: list
    notes: list
    proposal: dict | None
    llm_enabled: bool
    parse_ok: bool
    address_id: str


def _now() -> str:
    return datetime.now(IST).strftime("%I:%M %p").lstrip("0")


def _message(role: str, member_id: str, name: str, text: str) -> dict:
    return {
        "id": uuid4().hex[:8],
        "role": role,
        "member_id": member_id,
        "name": name,
        "text": text,
        "at": _now(),
    }


def _trace(state: dict, tool: str, arguments: dict) -> None:
    safe = {key: value for key, value in arguments.items() if key != "cartItems"}
    state["tool_trace"] = [*state.get("tool_trace", []), {"tool": tool, "arguments": safe}]


def _flatten_menu(payload: dict) -> list[dict]:
    rows: list[dict] = []
    for category in payload.get("categories") or []:
        rows.extend(category.get("items") or [])
        for sub in category.get("subcategories") or []:
            rows.extend(sub.get("items") or [])
    normalized = []
    for item in rows:
        normalized.append(
            {
                "menu_item_id": item.get("menu_item_id") or item.get("id"),
                "name": item.get("name"),
                "price": item.get("price"),
                "isVeg": item.get("isVeg"),
                "inStock": item.get("inStock", 1),
            }
        )
    return normalized


def build_graph(adapter: Any, llm: LLMClient | None = None):
    llm = llm or LLMClient()

    async def parse_prefs(state: dict) -> dict:
        text = state.get("incoming_text") or ""
        member_id = state["incoming_member"]
        members = {key: dict(value) for key, value in state["members"].items()}
        member = dict(members[member_id])
        fallback = keyword_parse(text)
        parsed_llm = None
        parse_ok = False
        if llm.enabled:
            try:
                parsed_llm = await llm.parse(text)
                parse_ok = parsed_llm is not None
            except Exception:
                parsed_llm = None
                parse_ok = False
        parsed = merge_prefs(parsed_llm, fallback)
        if parsed.get("budget") is not None:
            member["budget"] = parsed["budget"]
        if parsed.get("diet"):
            member["diet"] = parsed["diet"]
        if parsed.get("likes"):
            member["likes"] = parsed["likes"]
        if parsed.get("dislikes"):
            member["dislikes"] = parsed["dislikes"]
        if parsed.get("allergies"):
            member["allergies"] = parsed["allergies"]
        member["spoken"] = True
        members[member_id] = member
        return {
            **state,
            "members": members,
            "last_intent": parsed.get("intent") or "chat",
            "llm_enabled": llm.enabled,
            "parse_ok": parse_ok,
        }

    async def collect_constraints(state: dict) -> dict:
        active = active_members(state["members"])
        intent = state.get("last_intent")
        if intent == "edit" and state.get("chosen"):
            route = "edit"
        elif len(active) >= 2 and (intent == "go" or len(active) >= 4):
            route = "discover"
        else:
            route = "wait"
        messages = list(state["messages"])
        if route == "wait":
            names = [person["name"] for person in active]
            if len(names) == 1:
                fallback = f"{names[0]} is in. Who else is in?"
            elif len(names) == 2:
                fallback = f"{names[0]} and {names[1]} are in. Who else is in?"
            elif len(names) > 2:
                fallback = f"{', '.join(names[:-1])}, and {names[-1]} are in. Who else is in?"
            else:
                fallback = "Who else is in?"
            text = await llm.phrase(fallback) if state.get("parse_ok") else fallback
            messages.append(_message("agent", "poolie", "Poolie", text))
            return {
                **state,
                "messages": messages,
                "route": route,
                "proposal": None,
                "chosen": None,
                "dineout": None,
            }
        return {**state, "messages": messages, "route": route}

    async def discover_restaurants(state: dict) -> dict:
        active = active_members(state["members"])
        budgets = [int(person["budget"]) for person in active if person.get("budget")]
        hostel = state["hostel"]
        lat, lng = hostel["latitude"], hostel["longitude"]
        trace: list[dict] = []
        state = {**state, "tool_trace": trace, "notes": []}
        queries = []
        for person in active:
            query = primary_query(person)
            if query not in queries:
                queries.append(query)
        found: dict[str, dict] = {}
        for query in queries:
            arguments = {"query": query, "latitude": lat, "longitude": lng}
            try:
                data = await adapter.call("search_restaurants", arguments)
            except Exception:
                continue
            _trace(state, "search_restaurants", arguments)
            for restaurant in data.get("restaurants") or []:
                found.setdefault(restaurant["id"], restaurant)
        notes: list[str] = []
        open_rows = []
        closed = []
        for restaurant in found.values():
            status = (restaurant.get("availabilityStatus") or "").upper()
            if status != "OPEN":
                closed.append(restaurant["name"])
                continue
            if over_budget(restaurant.get("costForTwo"), budgets):
                amount = parse_rupees(restaurant.get("costForTwo"))
                notes.append(f"Skipped {restaurant['name']}: ₹{amount} for two is past this crew's budgets.")
                continue
            open_rows.append(restaurant)
        if closed:
            notes.append(f"Skipped {', '.join(closed)} because availabilityStatus is not OPEN.")
        if not open_rows:
            messages = list(state["messages"])
            messages.append(
                _message(
                    "agent",
                    "poolie",
                    "Poolie",
                    "No open restaurant fits this group.",
                )
            )
            return {**state, "messages": messages, "notes": notes, "route": "wait", "chosen": None}

        def _rank(restaurant: dict, coverage: float) -> tuple:
            parts = component_scores(restaurant, budgets, coverage)
            return (-parts["score"], -(float(restaurant.get("avgRating") or 0)), str(restaurant.get("id")))

        shortlist = sorted(open_rows, key=lambda restaurant: _rank(restaurant, 0.5))[:4]
        scored = []
        for restaurant in shortlist:
            menu_args = {"restaurantId": restaurant["id"], "latitude": lat, "longitude": lng}
            menu = await adapter.call("get_restaurant_menu", menu_args)
            _trace(state, "get_restaurant_menu", menu_args)
            items = _flatten_menu(menu)
            hits = sum(1 for person in active if pick_item(person, items))
            coverage = hits / len(active) if active else 0
            parts = component_scores(restaurant, budgets, coverage)
            scored.append({**restaurant, **parts, "hits": hits, "crew": len(active)})
        scored.sort(key=lambda restaurant: (-restaurant["score"], -(float(restaurant.get("avgRating") or 0)), str(restaurant.get("id"))))
        chosen = scored[0]
        notes.insert(
            0,
            f"Picked {chosen['name']} with score {chosen['score']}: "
            f"rating {chosen['avgRating']}, craving coverage {chosen['hits']}/{chosen['crew']}, "
            f"{chosen.get('distanceKm')} km.",
        )
        return {**state, "candidates": scored, "chosen": chosen, "notes": notes}

    async def match_menu(state: dict) -> dict:
        if state.get("route") == "wait" or not state.get("chosen"):
            return state
        if state.get("route") == "edit":
            state = {**state, "tool_trace": [], "notes": list(state.get("notes") or [])}
        active = active_members(state["members"])
        hostel = state["hostel"]
        chosen = state["chosen"]
        picks = []
        notes = list(state.get("notes") or [])
        for person in active:
            arguments = {
                "query": primary_query(person),
                "restaurantIdOfAddedItem": chosen["id"],
                "latitude": hostel["latitude"],
                "longitude": hostel["longitude"],
                "vegFilter": 1 if person.get("diet") == "veg" else 0,
            }
            data = await adapter.call("search_menu", arguments)
            _trace(state, "search_menu", arguments)
            item = pick_item(person, data.get("items") or [])
            if item is None:
                menu_args = {
                    "restaurantId": chosen["id"],
                    "latitude": hostel["latitude"],
                    "longitude": hostel["longitude"],
                }
                menu = await adapter.call("get_restaurant_menu", menu_args)
                _trace(state, "get_restaurant_menu", menu_args)
                browsed = _flatten_menu(menu)
                item = pick_item(person, browsed) or pick_item(person, browsed, require_match=False)
            if item is None:
                notes.append(f"No dish at {chosen['name']} fit {person['name']}'s budget and diet.")
                continue
            picks.append(
                {
                    "member_id": person["id"],
                    "member_name": person["name"],
                    "menu_item_id": item.get("menu_item_id") or item.get("id"),
                    "name": item["name"],
                    "price": int(item["price"]),
                    "qty": 1,
                    "is_veg": bool(item.get("isVeg")),
                }
            )
        return {**state, "picks": picks, "notes": notes}

    async def build_shadow_cart(state: dict) -> dict:
        if not state.get("picks"):
            return state
        return {**state, "cart_items": list(state["picks"])}

    async def coupons(state: dict) -> dict:
        items = state.get("cart_items") or []
        if not items or not state.get("chosen"):
            return state
        subtotal = sum(int(item["price"]) * int(item.get("qty") or 1) for item in items)
        try:
            address = await adapter.call("get_addresses", {})
            _trace(state, "get_addresses", {})
        except Exception:
            address = {}
        resolution = address.get("resolution") or {}
        address_id = resolution.get("defaultAddressId")
        if resolution.get("needsUserClarification") or not address_id:
            choice = {
                "id": None,
                "title": "",
                "subtitle": "",
                "discount": 0,
                "reason": "No COD coupon fits",
                "considered": [],
            }
        else:
            arguments = {"restaurantId": state["chosen"]["id"], "addressId": address_id}
            payload = await adapter.call("fetch_food_coupons", arguments)
            _trace(state, "fetch_food_coupons", arguments)
            choice = choose_coupon(
                payload.get("coupon_sections") or [],
                subtotal,
                require_cod=getattr(adapter, "mode", "mock") != "live",
            )
        notes = [*state.get("notes", []), choice["reason"]]
        return {**state, "coupon": choice, "notes": notes, "address_id": address_id}

    async def split_node(state: dict) -> dict:
        items = state.get("cart_items") or []
        if not items:
            return state
        discount = int((state.get("coupon") or {}).get("discount") or 0)
        money = split_bill(items, discount=discount, host_id="you")
        return {**state, "money": money}

    async def dineout_alt(state: dict) -> dict:
        if not state.get("money"):
            return state
        hostel = state["hostel"]
        guests = len(state.get("cart_items") or []) or 2
        arguments = {
            "query": "North Indian",
            "latitude": hostel["latitude"],
            "longitude": hostel["longitude"],
            "limit": 5,
        }
        try:
            found = await adapter.call("search_restaurants_dineout", arguments)
        except Exception:
            return {**state, "dineout": None}
        _trace(state, "search_restaurants_dineout", arguments)
        restaurants = found.get("restaurants") or []
        matches = [row for row in restaurants if "terrace" in str(row.get("name") or "").lower()]
        matches.sort(key=lambda row: str(row.get("id")))
        if not matches:
            return {**state, "dineout": None}
        pick = matches[0]
        detail_args = {
            "restaurantId": pick["id"],
            "latitude": hostel["latitude"],
            "longitude": hostel["longitude"],
        }
        try:
            details = await adapter.call("get_restaurant_details", detail_args)
        except Exception:
            return {**state, "dineout": None}
        _trace(state, "get_restaurant_details", detail_args)
        inner = (details.get("data") or {}).get("restaurant") or {}
        date_str = datetime.now(IST).date().isoformat()
        slot_args = {
            "restaurantId": pick["id"],
            "date": date_str,
            "latitude": hostel["latitude"],
            "longitude": hostel["longitude"],
        }
        try:
            slot_payload = await adapter.call("get_available_slots", slot_args)
        except Exception:
            return {**state, "dineout": None}
        _trace(state, "get_available_slots", slot_args)
        slots = slot_payload.get("slots") or []
        slot = next(
            (
                row
                for row in slots
                if row.get("displayTime") == "8:30 PM"
                and row.get("slotGroupName") == "Dinner"
                and int(row.get("availableInventory") or 0) > 0
            ),
            None,
        )
        deal = ((slot or {}).get("deals") or [{}])[0] if slot else {}
        if slot is None or deal.get("soldOut") is True:
            return {**state, "dineout": None}
        cost = inner.get("costForTwo") or pick.get("costForTwo")
        parsed_cost = parse_rupees(cost)
        per_head = None if parsed_cost is None else int(parsed_cost / 2)
        dineout = {
            "id": pick["id"],
            "name": inner.get("name") or pick["name"],
            "cuisines": inner.get("cuisines") or pick.get("cuisine") or [],
            "locality": inner.get("locality") or pick.get("locality"),
            "rating": inner.get("avgRating") or (pick.get("rating") or {}).get("value"),
            "cost_for_two": cost,
            "distance": inner.get("distance") or pick.get("distance"),
            "per_head": per_head,
            "guest_count": guests,
            "date": date_str,
            "slot": None
            if not slot
            else {
                "display_time": slot.get("displayTime"),
                "slot_group": slot.get("slotGroupName"),
                "is_free": bool(deal.get("isFree", slot.get("isFree"))),
                "deal_title": deal.get("title"),
                "discount_percentage": deal.get("discountPercentage"),
                "slot_id": slot.get("slotId"),
            },
            "other_slots": [row.get("displayTime") for row in slots],
        }
        return {**state, "dineout": dineout}

    async def present_proposal(state: dict) -> dict:
        if not state.get("money") or not state.get("chosen"):
            return {**state, "stage": state.get("stage") or "collecting"}
        chosen = state["chosen"]
        coupon = state.get("coupon") or {}
        money = state["money"]
        dineout = state.get("dineout") or {}
        slot = (dineout or {}).get("slot") or {}
        if dineout.get("name") and slot.get("display_time") == "8:30 PM":
            fallback = f"{chosen['name']} is the pooled order. The card has the split."
        elif state.get("route") == "edit":
            fallback = f"Updated the order at {chosen['name']}."
        elif not dineout.get("name"):
            fallback = "No table was found. The food order still stands."
        else:
            fallback = f"{chosen['name']} is the pooled order. The card has the split."
        text = await llm.phrase(fallback) if state.get("parse_ok") else fallback
        messages = list(state["messages"])
        messages.append(_message("agent", "poolie", "Poolie", text))
        proposal = {
            "restaurant": {
                "id": chosen["id"],
                "name": chosen["name"],
                "avg_rating": chosen.get("avgRating"),
                "area_name": chosen.get("areaName"),
                "distance_km": chosen.get("distanceKm"),
                "delivery_time_minutes": chosen.get("deliveryTimeMinutes"),
                "cuisines": chosen.get("cuisines") or [],
                "cost_for_two": chosen.get("costForTwo"),
                "offer": chosen.get("offer"),
                "score": chosen.get("score"),
                "breakdown": {
                    "rating": chosen.get("rating"),
                    "price_fit": chosen.get("priceFit"),
                    "craving_coverage": chosen.get("cravingCoverage"),
                    "distance": chosen.get("distance"),
                },
            },
            "items": state.get("cart_items") or [],
            "coupon": {
                "id": coupon.get("id"),
                "title": coupon.get("title"),
                "subtitle": coupon.get("subtitle"),
                "discount": coupon.get("discount") or 0,
                "reason": coupon.get("reason"),
            },
            "money": money,
            "dineout": dineout,
            "notes": state.get("notes") or [],
            "data_label": getattr(adapter, "label", "Simulated Swiggy data"),
            "mode": getattr(adapter, "mode", "mock"),
        }
        return {**state, "messages": messages, "proposal": proposal, "stage": "proposed", "route": "done"}

    def after_collect(state: dict) -> str:
        return state.get("route") or "wait"

    def after_discover(state: dict) -> str:
        if state.get("route") == "wait" or not state.get("chosen"):
            return "wait"
        return "match"

    graph = StateGraph(PoolState)
    graph.add_node("parse_prefs", parse_prefs)
    graph.add_node("collect_constraints", collect_constraints)
    graph.add_node("discover_restaurants", discover_restaurants)
    graph.add_node("match_menu", match_menu)
    graph.add_node("build_shadow_cart", build_shadow_cart)
    graph.add_node("coupons", coupons)
    graph.add_node("split_bill", split_node)
    graph.add_node("dineout_alt", dineout_alt)
    graph.add_node("present_proposal", present_proposal)
    graph.set_entry_point("parse_prefs")
    graph.add_edge("parse_prefs", "collect_constraints")
    graph.add_conditional_edges(
        "collect_constraints",
        after_collect,
        {"wait": END, "discover": "discover_restaurants", "edit": "match_menu"},
    )
    graph.add_conditional_edges(
        "discover_restaurants",
        after_discover,
        {"wait": END, "match": "match_menu"},
    )
    graph.add_edge("match_menu", "build_shadow_cart")
    graph.add_edge("build_shadow_cart", "coupons")
    graph.add_edge("coupons", "split_bill")
    graph.add_edge("split_bill", "dineout_alt")
    graph.add_edge("dineout_alt", "present_proposal")
    graph.add_edge("present_proposal", END)
    return graph.compile()
