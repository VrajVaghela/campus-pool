"""Mock Swiggy adapter. Every call still passes the read-only guard."""

from __future__ import annotations

import re
from typing import Any

from app.swiggy.allowlist import assert_readonly
from app.swiggy.fixtures import (
    CAMPUS,
    COUPONS,
    DINEOUT,
    MENUS,
    RESTAURANTS,
    dineout_slots,
    public_dineout,
    public_restaurant,
)

DATA_LABEL = "Simulated Swiggy data"


def _tokens(query: str) -> list[str]:
    return [part for part in re.split(r"\s+", (query or "").strip().lower()) if part]


class MockSwiggyAdapter:
    mode = "mock"
    label = DATA_LABEL

    async def call(self, tool: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
        assert_readonly(tool)
        arguments = arguments or {}
        handler = getattr(self, f"_tool_{tool}", None)
        if handler is None:
            raise RuntimeError(f"{tool} is allowlisted but has no mock fixture")
        return handler(arguments)

    def _tool_search_restaurants(self, args: dict) -> dict:
        tokens = _tokens(args.get("query") or "")
        restaurants = []
        dishes = []
        for rest in RESTAURANTS:
            blob = " ".join([rest["name"], *rest["cuisines"], *rest["keywords"]]).lower()
            if tokens and not any(token in blob for token in tokens):
                continue
            restaurants.append(public_restaurant(rest))
            for item in MENUS.get(rest["id"], []):
                name = item["name"].lower()
                if tokens and not any(token in name for token in tokens):
                    continue
                dishes.append(
                    {
                        "id": item["menu_item_id"],
                        "name": item["name"],
                        "price": item["price"],
                        "isVeg": item["isVeg"],
                        "category": item.get("category"),
                        "inStock": bool(item.get("inStock")),
                        "restaurantId": rest["id"],
                        "restaurantName": rest["name"],
                        "restaurantRating": rest["avgRating"],
                        "restaurantAreaName": rest["areaName"],
                        "deliveryTimeMinutes": rest["deliveryTimeMinutes"],
                    }
                )
        return {
            "restaurants": restaurants,
            "dishes": dishes,
            "nextOffset": None,
            "query": args.get("query") or "",
            "totalRestaurants": len(restaurants),
            "hasMore": False,
        }

    def _tool_search_menu(self, args: dict) -> dict:
        tokens = _tokens(args.get("query") or "")
        restaurant_id = args.get("restaurantIdOfAddedItem")
        veg_only = str(args.get("vegFilter") or "0") == "1"
        items = []
        pools = MENUS.items()
        for rid, menu in pools:
            if restaurant_id and rid != restaurant_id:
                continue
            for item in menu:
                if veg_only and not item.get("isVeg"):
                    continue
                name = item["name"].lower()
                if tokens and not any(token in name for token in tokens):
                    continue
                items.append({key: value for key, value in item.items() if key != "category"})
        return {
            "items": items,
            "query": args.get("query") or "",
            "restaurantIdOfAddedItem": restaurant_id,
            "totalItems": len(items),
            "hasMore": False,
        }

    def _tool_get_restaurant_menu(self, args: dict) -> dict:
        rid = args["restaurantId"]
        rest = next(r for r in RESTAURANTS if r["id"] == rid)
        grouped: dict[str, list] = {}
        for item in MENUS.get(rid, []):
            grouped.setdefault(item.get("category") or "Menu", []).append(
                {
                    "id": item["menu_item_id"],
                    "name": item["name"],
                    "price": item["price"],
                    "inStock": item.get("inStock"),
                    "isVeg": item.get("isVeg"),
                    "isBestseller": item.get("isBestseller", False),
                    "rating": item.get("rating"),
                }
            )
        categories = [
            {"title": title, "categoryId": title.lower().replace(" ", "-"), "totalItems": len(rows), "hasMoreItems": False, "items": rows}
            for title, rows in grouped.items()
        ]
        return {
            "restaurant": {
                "id": rest["id"],
                "name": rest["name"],
                "areaName": rest["areaName"],
                "cuisines": rest["cuisines"],
                "avgRating": rest["avgRating"],
                "avgRatingString": str(rest["avgRating"]),
                "totalRatingsString": rest["totalRatings"],
                "costForTwoMessage": rest["costForTwo"],
                "isOpen": rest["availabilityStatus"] == "OPEN",
                "deliveryTime": rest["deliveryTimeMinutes"],
                "slaString": rest["deliveryTimeRange"],
            },
            "categories": categories,
            "totalCategories": len(categories),
            "page": 1,
            "pageSize": 5,
            "hasMore": False,
        }

    def _tool_get_addresses(self, args: dict) -> dict:
        return {
            "addresses": [
                {
                    "id": CAMPUS["address_id"],
                    "addressLine": CAMPUS["address_line"],
                    "phoneNumber": "9000000000",
                    "addressCategory": "OTHER",
                    "addressTag": "Hostel",
                }
            ],
            "pagination": {"page": 1, "pageSize": 10, "total": 1, "totalPages": 1, "hasMore": False},
            "resolution": {
                "defaultAddressId": CAMPUS["address_id"],
                "resolutionSource": "explicit_user_address",
                "needsUserClarification": False,
                "candidateAddressIds": [CAMPUS["address_id"]],
            },
        }

    def _tool_fetch_food_coupons(self, args: dict) -> dict:
        sections = COUPONS.get(args.get("restaurantId") or "", COUPONS["rest_spice"])
        total = sum(len(section["coupons"]) for section in sections)
        applicable = sum(1 for section in sections for coupon in section["coupons"] if coupon.get("applicable"))
        return {
            "status_message": "COD only",
            "coupon_sections": sections,
            "summary": {
                "total_coupons": total,
                "applicable_coupons": applicable,
                "sections_count": len(sections),
                "filter_applied": "COD only",
            },
        }

    def _tool_get_food_cart(self, args: dict) -> dict:
        # The real cart stays empty. The pooled order lives in this app.
        return {
            "data": {
                "cart_id": "",
                "result": "empty",
                "restaurant": None,
                "items": [],
                "item_count": 0,
                "pricing": {"item_total": 0, "delivery_charge": 0, "taxes_and_charges": 0, "to_pay": 0},
                "offers": {"coupon_applied": None},
            },
            "addressId": args.get("addressId") or CAMPUS["address_id"],
            "availablePaymentMethods": ["COD"],
        }

    def _tool_search_restaurants_dineout(self, args: dict) -> dict:
        tokens = _tokens(args.get("query") or "")
        found = []
        for rest in DINEOUT:
            blob = " ".join([rest["name"], *rest["cuisine"], *rest["keywords"], *rest.get("highlights", [])]).lower()
            if tokens and not any(token in blob for token in tokens):
                continue
            found.append(public_dineout(rest))
        limit = int(args.get("limit") or 10)
        return {
            "restaurants": found[:limit],
            "latitude": args.get("latitude"),
            "longitude": args.get("longitude"),
            "total": len(found),
            "offset": int(args.get("offset") or 0),
        }

    def _tool_get_restaurant_details(self, args: dict) -> dict:
        rid = args["restaurantId"]
        rest = next(r for r in DINEOUT if r["id"] == rid)
        return {
            "statusCode": 0,
            "statusMessage": "ok",
            "data": {
                "restaurantId": rest["id"],
                "restaurant": {
                    "id": rest["id"],
                    "restaurantId": rest["id"],
                    "name": rest["name"],
                    "cuisines": rest["cuisine"],
                    "locality": rest["locality"],
                    "area": rest["area"],
                    "address": rest["address"],
                    "avgRating": float(rest["rating"]["value"]),
                    "totalRatings": str(rest["rating"]["count"]),
                    "costForTwo": rest["costForTwo"],
                    "distance": rest["distance"],
                    "description": "Simulated dine-out listing for the campus prototype.",
                    "timings": rest["timings"],
                    "deals": [
                        {
                            "id": deal["ticketId"],
                            "title": deal["dealTitle"],
                            "description": "Free booking",
                            "discountPercentage": int(deal["dealTitle"].split("%")[0]) if "%" in deal["dealTitle"] else 0,
                            "coverCharge": 0,
                            "slotGroupName": "Dinner",
                            "offerCategory": "walkin",
                        }
                        for deal in rest["availableDeals"]
                    ],
                    "partnerType": "PR",
                },
                "menuImages": [],
                "menuImageGroups": [],
                "amenities": rest["amenities"],
            },
        }

    def _tool_get_available_slots(self, args: dict) -> dict:
        date_str = str(args.get("date") or "")
        slots = dineout_slots(date_str) if args.get("restaurantId") == "dout_terrace" else dineout_slots(date_str)[:1]
        rest = next((r for r in DINEOUT if r["id"] == args.get("restaurantId")), DINEOUT[0])
        return {
            "slots": slots,
            "restaurantId": args.get("restaurantId"),
            "date": date_str,
            "restaurantName": rest["name"],
            "latitude": args.get("latitude"),
            "longitude": args.get("longitude"),
        }

    def _tool_render_restaurants_dineout(self, args: dict) -> dict:
        wanted = set(args.get("restaurantIds") or [])
        rows = [public_dineout(rest) for rest in DINEOUT if rest["id"] in wanted]
        return {"restaurants": rows, "searches": args.get("searches") or []}
