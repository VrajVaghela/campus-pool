"""Pick the best COD-valid coupon from a fetch_food_coupons payload.

Discount maths stays here. The shadow cart is never sent to Swiggy, so a
coupon marked applicable still has its minimum order checked against our total.
"""

from __future__ import annotations

import re
from decimal import Decimal, ROUND_HALF_UP


def choose_coupon(sections: list[dict], item_subtotal: int, *, require_cod: bool = True) -> dict:
    considered = []
    best = None
    for section in sections or []:
        for coupon in section.get("coupons") or []:
            parsed = _parse(coupon)
            parsed["eligible"] = _eligible(parsed, item_subtotal, require_cod)
            parsed["savings"] = _savings(parsed, item_subtotal) if parsed["eligible"] else 0
            considered.append(parsed)
            if parsed["eligible"] and (
                best is None
                or parsed["savings"] > best["savings"]
                or (parsed["savings"] == best["savings"] and str(parsed["id"]) < str(best["id"]))
            ):
                best = parsed
    if best is None:
        return {
            "id": None,
            "title": "No coupon",
            "subtitle": "No COD coupon fits this cart",
            "discount": 0,
            "reason": "No Cash on Delivery coupon applies to this shadow cart.",
            "considered": considered,
        }
    skipped = [row for row in considered if row["id"] != best["id"]]
    reason_bits = [f"{best['id']} saves ₹{best['savings']} on a ₹{item_subtotal} cart."]
    for row in skipped:
        if not row["cod_ok"] or row["online_only"] or row["applicable"] is False:
            reason_bits.append(f"{row['id']} is not a COD coupon.")
        elif row["min_order"] and item_subtotal < row["min_order"]:
            reason_bits.append(f"{row['id']} needs ₹{row['min_order']}.")
        elif row["savings"] < best["savings"]:
            reason_bits.append(f"{row['id']} saves less (₹{row['savings']}).")
    return {
        "id": best["id"],
        "title": best["title"],
        "subtitle": best["subtitle"],
        "description": best["description"],
        "discount": best["savings"],
        "reason": " ".join(reason_bits),
        "considered": considered,
    }


def _parse(coupon: dict) -> dict:
    bullets = []
    terms = coupon.get("terms_and_conditions") or {}
    if isinstance(terms, dict):
        bullets = terms.get("bullet_texts") or []
    parts = [
        coupon.get("title") or "",
        coupon.get("subtitle") or "",
        coupon.get("description") or "",
        coupon.get("ribbon_text") or "",
        " ".join(bullets),
    ]
    text = " ".join(parts)
    lower = text.lower()
    online_only = "online payment only" in lower or "not valid on cash" in lower
    # Word-boundary: the letters "cod" also appear inside "code".
    cod_ok = (not online_only) and bool(re.search(r"\bcod\b|cash on delivery", lower))
    off = re.search(r"₹\s*(\d+)\s*off", lower)
    if not off:
        off = re.search(r"flat\s*₹\s*(\d+)", lower)
    percent = re.search(r"(\d+)\s*(?:%|percent\b)", lower)
    minimum = re.search(r"(?:above|over|minimum(?: order)?|min(?:imum)? order)\s*₹?\s*(\d+)", lower)
    return {
        "id": coupon.get("id"),
        "title": coupon.get("title") or "",
        "subtitle": coupon.get("subtitle") or "",
        "description": coupon.get("description") or "",
        "applicable": bool(coupon.get("applicable")),
        "cod_ok": cod_ok,
        "online_only": online_only,
        "flat": int(off.group(1)) if off else None,
        "percent": (
            int(percent.group(1))
            if percent and not off and 1 <= int(percent.group(1)) <= 100
            else None
        ),
        "min_order": int(minimum.group(1)) if minimum else None,
    }


def _eligible(parsed: dict, subtotal: int, require_cod: bool) -> bool:
    if not parsed["applicable"] or parsed["online_only"]:
        return False
    if require_cod and not parsed["cod_ok"]:
        return False
    if parsed["min_order"] and subtotal < parsed["min_order"]:
        return False
    return _savings(parsed, subtotal) > 0


def _half_up(amount: Decimal) -> int:
    return int(amount.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _savings(parsed: dict, subtotal: int) -> int:
    if parsed["flat"]:
        return min(parsed["flat"], subtotal)
    if parsed["percent"]:
        savings = _half_up(Decimal(subtotal) * Decimal(parsed["percent"]) / Decimal(100))
        return min(savings, subtotal)
    return 0
