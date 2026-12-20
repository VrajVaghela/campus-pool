"""In-memory hostel rooms. One process is enough for the demo."""

from __future__ import annotations

from uuid import uuid4

from app.agent.graph import build_graph
from app.agent.llm import LLMClient
from app.agent.scoring import DISPLAY_ORDER
from app.config import get_settings
from app.swiggy.adapter import build_adapter
from app.swiggy.fixtures import CAMPUS

MEMBER_NAMES = [
    ("you", "You"),
    ("aarav", "Aarav"),
    ("diya", "Diya"),
    ("kabir", "Kabir"),
]

DEMO_SCRIPT = [
    ("diya", "Late night? I'm in. Veg, under ₹150. Craving a paneer roll."),
    ("aarav", "Biryani for me. Non-veg, budget ₹200."),
    ("kabir", "Egg roll sounds good. Egg is fine, around ₹120."),
    ("you", "Veg manchurian please, budget ₹160. That's everyone, let's go."),
]

ROOMS: dict[str, dict] = {}
_GRAPH = None
_ADAPTER = None


def hostel_profile() -> dict:
    return {
        "id": "C",
        "name": "Hostel C",
        "nickname": "Mango Yard",
        "label": "Hostel C · Mango Yard",
        "latitude": CAMPUS["latitude"],
        "longitude": CAMPUS["longitude"],
        "address_id": CAMPUS["address_id"],
    }


def blank_members() -> dict:
    return {
        member_id: {
            "id": member_id,
            "name": name,
            "budget": None,
            "diet": None,
            "likes": [],
            "dislikes": [],
            "allergies": [],
            "spoken": False,
        }
        for member_id, name in MEMBER_NAMES
    }


def get_adapter():
    global _ADAPTER, _GRAPH
    settings = get_settings()
    mode = (settings.swiggy_mode or "mock").lower()
    token = settings.swiggy_access_token
    signature = (mode, token)
    if _ADAPTER is None or getattr(_ADAPTER, "signature", None) != signature:
        adapter = build_adapter(settings)
        adapter.signature = signature
        _ADAPTER = adapter
        _GRAPH = build_graph(adapter, LLMClient())
    return _ADAPTER


def get_graph():
    get_adapter()
    return _GRAPH


def create_room() -> dict:
    room = {
        "id": uuid4().hex[:8],
        "hostel": hostel_profile(),
        "members": blank_members(),
        "messages": [],
        "stage": "collecting",
        "proposal": None,
        "tool_trace": [],
        "notes": [],
        "chosen": None,
        "llm_enabled": bool(get_settings().llm_api_key.strip()),
    }
    ROOMS[room["id"]] = room
    return room


def get_room(room_id: str) -> dict | None:
    return ROOMS.get(room_id)


def reset_room(room_id: str) -> dict | None:
    room = ROOMS.get(room_id)
    if room is None:
        return None
    room["members"] = blank_members()
    room["messages"] = []
    room["stage"] = "collecting"
    room["proposal"] = None
    room["tool_trace"] = []
    room["notes"] = []
    room["chosen"] = None
    return room


async def post_message(room_id: str, member_id: str, text: str) -> dict:
    room = ROOMS[room_id]
    if member_id not in room["members"]:
        raise KeyError(member_id)
    raw = text if isinstance(text, str) else ""
    if not 1 <= len(raw) <= 500:
        raise ValueError("Text must be 1 to 500 characters")
    from app.agent.graph import _message, _now

    room["messages"].append(_message("member", member_id, room["members"][member_id]["name"], raw))
    state = {
        "messages": room["messages"],
        "members": room["members"],
        "hostel": room["hostel"],
        "stage": room["stage"],
        "chosen": room.get("chosen"),
        "tool_trace": room.get("tool_trace") or [],
        "notes": room.get("notes") or [],
            "incoming_text": raw,
        "incoming_member": member_id,
        "proposal": room.get("proposal"),
    }
    result = await get_graph().ainvoke(state)
    room["members"] = result["members"]
    room["messages"] = result["messages"]
    room["stage"] = result.get("stage") or room["stage"]
    room["tool_trace"] = result.get("tool_trace") or []
    room["notes"] = result.get("notes") or []
    room["chosen"] = result.get("chosen")
    room["proposal"] = result.get("proposal")
    room["llm_enabled"] = bool(result.get("llm_enabled"))
    room["last_at"] = _now()
    return room


async def run_demo(room_id: str) -> dict:
    reset_room(room_id)
    for member_id, text in DEMO_SCRIPT:
        await post_message(room_id, member_id, text)
    return ROOMS[room_id]


def _diet_label(name: str, is_veg: bool) -> str:
    if is_veg:
        return "Veg"
    if "egg" in name.lower():
        return "Egg"
    return "Non-veg"


def _pair_messages(messages: list[dict]) -> list[dict]:
    paired = []
    index = 0
    while index < len(messages):
        message = messages[index]
        if message.get("role") != "member":
            index += 1
            continue
        poolie = ""
        if index + 1 < len(messages) and messages[index + 1].get("role") == "agent":
            poolie = messages[index + 1].get("text") or ""
            index += 2
        else:
            index += 1
        paired.append(
            {
                "memberId": message.get("member_id"),
                "text": message.get("text") or "",
                "poolieText": poolie,
            }
        )
    return paired


def _settlement(people: list[dict], grand: int) -> str:
    by_id = {person["member_id"]: person for person in people}
    you = by_id.get("you")
    you_due = you["due"] if you else 0
    sends = []
    for member_id in DISPLAY_ORDER:
        if member_id == "you" or member_id not in by_id:
            continue
        person = by_id[member_id]
        sends.append(f"{person['member_name']} sends you ₹{person['due']}")
    sent = ". ".join(sends)
    return (
        f"You would pay Swiggy ₹{grand}. {sent}. "
        f"Your own due is ₹{you_due}. This app collects no payment."
    )


def _public_order(proposal: dict | None, mode: str) -> tuple[dict | None, dict | None]:
    if not proposal:
        return None, None
    money = proposal.get("money") or {}
    coupon = proposal.get("coupon") or {}
    restaurant = proposal.get("restaurant") or {}
    discount = int(coupon.get("discount") or 0)
    lines = []
    for item in proposal.get("items") or []:
        is_veg = bool(item.get("is_veg"))
        name = item.get("name") or ""
        lines.append(
            {
                "memberId": item.get("member_id"),
                "name": name,
                "isVeg": is_veg,
                "dietLabel": _diet_label(name, is_veg),
                "priceRupees": int(item.get("price") or 0),
                "quantity": 1,
                "note": item.get("note"),
            }
        )
    dues = []
    for person in money.get("people") or []:
        dues.append(
            {
                "memberId": person["member_id"],
                "itemRupees": person["items_total"],
                "sharedRupees": person["shared"],
                "dueRupees": person["due"],
            }
        )
    grand = int(money.get("grand_total") or 0)
    order = {
        "restaurantId": restaurant.get("id"),
        "restaurantName": restaurant.get("name"),
        "poweredBy": "Powered by Swiggy",
        "feesAreEstimates": True,
        "deliveryRupees": 40,
        "packagingRupees": 20,
        "platformFeeRupees": 6,
        "itemTotalRupees": int(money.get("item_total") or 0),
        "discountRupees": discount,
        "couponCode": coupon.get("id") if discount else None,
        "couponNote": None if discount else "No COD coupon fits",
        "grandTotalRupees": grand,
        "lines": lines,
        "dues": dues,
        "leftOff": [],
        "settlementText": _settlement(money.get("people") or [], grand),
        "couponAddressNote": (
            "Coupons are for your saved Swiggy address, not the hostel pin." if mode == "live" else None
        ),
    }
    dine = proposal.get("dineout") or {}
    slot = dine.get("slot") or {}
    if not dine.get("name") or slot.get("display_time") != "8:30 PM":
        return order, None
    other = [value for value in (dine.get("other_slots") or []) if value and value != "8:30 PM"]
    dineout = {
        "restaurantId": dine.get("id"),
        "name": dine.get("name"),
        "poweredBy": "Powered by Dineout",
        "selectedTime": "8:30 PM",
        "isFree": bool(slot.get("is_free")),
        "dealTitle": slot.get("deal_title"),
        "otherTimes": other,
        "booked": False,
    }
    if dine.get("per_head") is not None:
        dineout["perHeadRupees"] = dine.get("per_head")
    return order, dineout


def public_room(room: dict) -> dict:
    adapter = get_adapter()
    mode = adapter.mode if adapter.mode in ("mock", "live") else "mock"
    badge = "Live Swiggy MCP" if mode == "live" else "Simulated Swiggy data"
    members = [{"id": member_id, "name": name} for member_id, name in (("diya", "Diya"), ("aarav", "Aarav"), ("kabir", "Kabir"), ("you", "You"))]
    order, dineout = _public_order(room.get("proposal"), mode)
    return {
        "id": room["id"],
        "hostelLabel": room["hostel"]["label"],
        "badge": badge,
        "members": members,
        "messages": _pair_messages(room["messages"]),
        "order": order,
        "dineout": dineout,
    }
