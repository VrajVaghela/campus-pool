"""Restaurant scoring and per-person item choice. All arithmetic is here."""

from __future__ import annotations

import re

DISPLAY_ORDER = ["diya", "aarav", "kabir", "you"]


def active_members(members: dict) -> list[dict]:
    rows = [members[key] for key in DISPLAY_ORDER if key in members]
    rows = [row for row in rows if row.get("likes") or row.get("budget") or row.get("diet")]
    return rows


def primary_query(member: dict) -> str:
    likes = member.get("likes") or []
    if likes:
        return str(likes[0])
    if member.get("diet") == "veg":
        return "thali"
    if member.get("diet") == "non-veg":
        return "biryani"
    return "roll"


def parse_rupees(value: str | None) -> int | None:
    if value is None:
        return None
    nums = re.findall(r"\d+", str(value).replace(",", ""))
    if not nums:
        return None
    return int(nums[0])


def _item_id(item: dict) -> str:
    return str(item.get("menu_item_id") or item.get("id") or "")


def _diet_legal(diet: str | None, item: dict) -> bool:
    name = str(item.get("name") or "").lower()
    if diet == "veg":
        return bool(item.get("isVeg"))
    if diet == "egg":
        return bool(item.get("isVeg")) or "egg" in name
    return True


def _overlap(name: str, likes: list[str]) -> int:
    lower = name.lower()
    best = 0
    for phrase in likes:
        token = str(phrase).lower()
        if token and token in lower:
            best = max(best, len(token))
    return best


def pick_item(member: dict, items: list[dict], *, require_match: bool = True) -> dict | None:
    budget = 250 if member.get("budget") is None else int(member["budget"])
    diet = member.get("diet")
    likes = [str(like) for like in (member.get("likes") or [])]
    legal = []
    for item in items:
        if item.get("variations") or item.get("variantsV2"):
            continue
        if item.get("price") is None:
            continue
        stock = item.get("inStock")
        if isinstance(stock, bool) or not isinstance(stock, (int, float)) or stock <= 0:
            continue
        price = int(item["price"])
        if price > budget:
            continue
        if not _diet_legal(diet, item):
            continue
        overlap = _overlap(str(item.get("name") or ""), likes)
        if require_match and overlap <= 0:
            continue
        legal.append((item, overlap, price))
    if not legal:
        return None

    def sort_key(row: tuple) -> tuple:
        item, overlap, price = row
        name = str(item.get("name") or "").lower()
        if diet == "non-veg":
            diet_rank = 0 if not item.get("isVeg") else 1
        elif diet == "egg":
            diet_rank = 0 if "egg" in name else 1
        else:
            diet_rank = 0
        return (-overlap, diet_rank, price, _item_id(item))

    legal.sort(key=sort_key)
    return legal[0][0]


def price_fit(cost_for_two: str | None, budgets: list[int]) -> float | None:
    per_head = parse_rupees(cost_for_two)
    if per_head is None or not budgets:
        return None
    per_head = per_head / 2
    average = sum(budgets) / len(budgets)
    if average <= 0:
        return 0.0
    return max(0.0, 1 - abs(per_head - average) / average)


def over_budget(cost_for_two: str | None, budgets: list[int]) -> bool:
    if not budgets:
        return False
    amount = parse_rupees(cost_for_two)
    if amount is None:
        return True
    per_head = amount / 2
    average = sum(budgets) / len(budgets)
    return per_head > average * 2.2


def component_scores(restaurant: dict, budgets: list[int], coverage: float) -> dict:
    rating = float(restaurant.get("avgRating") or 0) / 5
    fit = price_fit(restaurant.get("costForTwo"), budgets)
    fit_value = 0.5 if fit is None else fit
    distance = restaurant.get("distanceKm")
    distance_value = 0.5 if distance is None else max(0.0, 1 - float(distance) / 8)
    total = rating * 0.4 + fit_value * 0.3 + coverage * 0.2 + distance_value * 0.1
    return {
        "rating": round(rating, 3),
        "priceFit": round(fit_value, 3),
        "cravingCoverage": round(coverage, 3),
        "distance": round(distance_value, 3),
        "score": round(total, 4),
    }
