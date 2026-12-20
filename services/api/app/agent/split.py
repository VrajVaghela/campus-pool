"""Item-wise bill split.

Each person pays for the dishes they ordered. Delivery, packaging, and the
platform fee are shared equally. The coupon comes off that shared pool.
"""

from __future__ import annotations

from app.agent.scoring import DISPLAY_ORDER

FEE_DELIVERY = 40
FEE_PACKAGING = 20
FEE_PLATFORM = 6


def split_integer(total: int, count: int) -> list[int]:
    if count <= 0:
        return []
    sign = 1 if total >= 0 else -1
    base, remainder = divmod(abs(int(total)), count)
    return [sign * (base + (1 if index < remainder else 0)) for index in range(count)]


def split_bill(items: list[dict], *, discount: int, host_id: str = "you") -> dict:
    """items: member_id, member_name, name, price, qty, is_veg."""
    people_ids: list[str] = []
    names: dict[str, str] = {}
    for item in items:
        member_id = item["member_id"]
        if member_id not in names:
            people_ids.append(member_id)
            names[member_id] = item.get("member_name") or member_id
    rank = {member_id: index for index, member_id in enumerate(DISPLAY_ORDER)}
    people_ids.sort(key=lambda member_id: rank.get(member_id, 50))
    count = len(people_ids)
    item_total = sum(int(item["price"]) * int(item.get("qty") or 1) for item in items)
    fee_total = FEE_DELIVERY + FEE_PACKAGING + FEE_PLATFORM
    discount = min(int(discount), item_total)
    net_shared = fee_total - discount
    shares = split_integer(net_shared, count)
    share_of = dict(zip(people_ids, shares))
    item_of = {member_id: 0 for member_id in people_ids}
    lines_of: dict[str, list] = {member_id: [] for member_id in people_ids}
    for item in items:
        member_id = item["member_id"]
        amount = int(item["price"]) * int(item.get("qty") or 1)
        item_of[member_id] += amount
        lines_of[member_id].append({"label": item["name"], "amount": amount})
    people = []
    for member_id in people_ids:
        shared = share_of[member_id]
        due = item_of[member_id] + shared
        people.append(
            {
                "member_id": member_id,
                "member_name": names[member_id],
                "items_total": item_of[member_id],
                "shared": shared,
                "due": due,
                "lines": lines_of[member_id],
            }
        )
    grand = item_total + fee_total - discount
    if sum(person["due"] for person in people) != grand:
        raise RuntimeError("Bill split does not add up to the grand total")
    host = host_id if host_id in names else people_ids[0]
    collect = [
        {"member_id": person["member_id"], "member_name": person["member_name"], "amount": person["due"]}
        for person in people
        if person["member_id"] != host
    ]
    return {
        "item_total": item_total,
        "fees": {
            "delivery": FEE_DELIVERY,
            "packaging": FEE_PACKAGING,
            "platform": FEE_PLATFORM,
            "estimated": True,
        },
        "fee_total": fee_total,
        "discount": discount,
        "net_shared": net_shared,
        "grand_total": grand,
        "people": people,
        "settlement": {
            "host_id": host,
            "host_name": names[host],
            "host_pays_swiggy": grand,
            "host_net": next(person["due"] for person in people if person["member_id"] == host),
            "collect": collect,
        },
    }
