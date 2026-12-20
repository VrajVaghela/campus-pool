"""Schema-shaped Swiggy fixtures.

Payloads follow the official output schemas (the `data` object inside
structuredContent). Restaurant names are invented. Nothing here is a live
Swiggy listing. The API labels every result "Simulated Swiggy data".
"""

from __future__ import annotations

CAMPUS = {
    "latitude": 21.1702,
    "longitude": 72.8311,
    "address_id": "addr_hostel_c",
    "address_line": "Hostel C, Mango Yard, Campus Gate, Riverside",
}

RESTAURANTS: list[dict] = [
    {
        "id": "rest_spice",
        "name": "Spice Route Kitchen",
        "cuisines": ["North Indian", "Chinese", "Rolls"],
        "avgRating": 4.5,
        "totalRatings": "2.1K+",
        "costForTwo": "₹320 for two",
        "areaName": "Campus Gate",
        "distanceKm": 0.9,
        "deliveryTimeMinutes": 28,
        "deliveryTimeRange": "25-35 mins",
        "veg": False,
        "offer": "₹50 off above ₹499",
        "availabilityStatus": "OPEN",
        "keywords": ["paneer", "roll", "biryani", "manchurian", "chinese", "north indian", "egg"],
    },
    {
        "id": "rest_biryani",
        "name": "Biryani Gali",
        "cuisines": ["Biryani", "Mughlai"],
        "avgRating": 4.4,
        "totalRatings": "3.4K+",
        "costForTwo": "₹350 for two",
        "areaName": "Riverside",
        "distanceKm": 1.6,
        "deliveryTimeMinutes": 34,
        "deliveryTimeRange": "30-40 mins",
        "veg": False,
        "offer": "20% off up to ₹100",
        "availabilityStatus": "OPEN",
        "keywords": ["biryani", "mutton", "chicken", "north indian"],
    },
    {
        "id": "rest_green",
        "name": "Green Leaf Thali",
        "cuisines": ["North Indian", "South Indian"],
        "avgRating": 4.6,
        "totalRatings": "1.2K+",
        "costForTwo": "₹280 for two",
        "areaName": "Campus Gate",
        "distanceKm": 0.7,
        "deliveryTimeMinutes": 24,
        "deliveryTimeRange": "20-30 mins",
        "veg": True,
        "offer": "Free delivery above ₹199",
        "availabilityStatus": "OPEN",
        "keywords": ["paneer", "thali", "dosa", "manchurian", "veg", "south indian", "north indian"],
    },
    {
        "id": "rest_rolls",
        "name": "Roll Window",
        "cuisines": ["Rolls", "Fast Food"],
        "avgRating": 4.1,
        "totalRatings": "860+",
        "costForTwo": "₹240 for two",
        "areaName": "Campus Gate",
        "distanceKm": 1.2,
        "deliveryTimeMinutes": 22,
        "deliveryTimeRange": "20-30 mins",
        "veg": False,
        "offer": "₹30 off above ₹249",
        "availabilityStatus": "OPEN",
        "keywords": ["roll", "paneer", "egg", "chicken", "momos"],
    },
    {
        "id": "rest_closed",
        "name": "Midnight Dhaba",
        "cuisines": ["North Indian", "Biryani"],
        "avgRating": 4.3,
        "totalRatings": "640+",
        "costForTwo": "₹300 for two",
        "areaName": "Riverside",
        "distanceKm": 1.1,
        "deliveryTimeMinutes": 30,
        "deliveryTimeRange": "25-35 mins",
        "veg": False,
        "offer": "",
        "availabilityStatus": "CLOSED",
        "nextOpenTime": "11:00 AM",
        "keywords": ["biryani", "paneer", "roll", "paratha"],
    },
    {
        "id": "rest_far",
        "name": "Silver Platter",
        "cuisines": ["North Indian", "Chinese"],
        "avgRating": 4.8,
        "totalRatings": "5.0K+",
        "costForTwo": "₹1200 for two",
        "areaName": "City Centre",
        "distanceKm": 7.4,
        "deliveryTimeMinutes": 55,
        "deliveryTimeRange": "50-65 mins",
        "veg": False,
        "offer": "₹150 off above ₹999",
        "availabilityStatus": "OPEN",
        "keywords": ["paneer", "biryani", "manchurian", "chinese"],
    },
]

# Menu items follow search_menu's MenuItemSummary field names.
MENUS: dict[str, list[dict]] = {
    "rest_spice": [
        {"menu_item_id": "spice_paneer_roll", "name": "Paneer Roll", "price": 120, "isVeg": True, "inStock": 1, "category": "Rolls", "isBestseller": True, "rating": "4.5"},
        {"menu_item_id": "spice_chicken_biryani", "name": "Chicken Dum Biryani", "price": 180, "isVeg": False, "inStock": 1, "category": "Biryani", "isBestseller": True, "rating": "4.6"},
        {"menu_item_id": "spice_egg_roll", "name": "Egg Roll", "price": 110, "isVeg": False, "inStock": 1, "category": "Rolls", "rating": "4.3"},
        {"menu_item_id": "spice_veg_manchurian", "name": "Veg Manchurian", "price": 140, "isVeg": True, "inStock": 1, "category": "Chinese", "rating": "4.4"},
        {"menu_item_id": "spice_veg_biryani", "name": "Veg Biryani", "price": 160, "isVeg": True, "inStock": 1, "category": "Biryani", "rating": "4.2"},
        {"menu_item_id": "spice_chicken_roll", "name": "Chicken Roll", "price": 140, "isVeg": False, "inStock": 1, "category": "Rolls", "rating": "4.2"},
    ],
    "rest_biryani": [
        {"menu_item_id": "gali_chicken", "name": "Chicken Dum Biryani", "price": 190, "isVeg": False, "inStock": 1, "category": "Biryani", "rating": "4.6"},
        {"menu_item_id": "gali_veg", "name": "Veg Biryani", "price": 170, "isVeg": True, "inStock": 1, "category": "Biryani", "rating": "4.3"},
        {"menu_item_id": "gali_raita", "name": "Boondi Raita", "price": 40, "isVeg": True, "inStock": 1, "category": "Sides", "rating": "4.1"},
    ],
    "rest_green": [
        {"menu_item_id": "leaf_paneer_roll", "name": "Paneer Roll", "price": 130, "isVeg": True, "inStock": 1, "category": "Rolls", "rating": "4.4"},
        {"menu_item_id": "leaf_manchurian", "name": "Veg Manchurian", "price": 150, "isVeg": True, "inStock": 1, "category": "Chinese", "rating": "4.5"},
        {"menu_item_id": "leaf_biryani", "name": "Veg Biryani", "price": 160, "isVeg": True, "inStock": 1, "category": "Biryani", "rating": "4.4"},
        {"menu_item_id": "leaf_thali", "name": "Unlimited Thali", "price": 180, "isVeg": True, "inStock": 1, "category": "Thali", "rating": "4.7"},
    ],
    "rest_rolls": [
        {"menu_item_id": "win_paneer", "name": "Paneer Roll", "price": 110, "isVeg": True, "inStock": 1, "category": "Rolls", "rating": "4.2"},
        {"menu_item_id": "win_egg", "name": "Egg Roll", "price": 100, "isVeg": False, "inStock": 1, "category": "Rolls", "rating": "4.2"},
        {"menu_item_id": "win_chicken", "name": "Chicken Roll", "price": 130, "isVeg": False, "inStock": 1, "category": "Rolls", "rating": "4.0"},
    ],
    "rest_closed": [
        {"menu_item_id": "dhaba_biryani", "name": "Chicken Biryani", "price": 160, "isVeg": False, "inStock": 0, "category": "Biryani"},
    ],
    "rest_far": [
        {"menu_item_id": "silver_paneer", "name": "Paneer Roll", "price": 280, "isVeg": True, "inStock": 1, "category": "Rolls"},
        {"menu_item_id": "silver_biryani", "name": "Chicken Dum Biryani", "price": 420, "isVeg": False, "inStock": 1, "category": "Biryani"},
        {"menu_item_id": "silver_egg", "name": "Egg Roll", "price": 240, "isVeg": False, "inStock": 1, "category": "Rolls"},
        {"menu_item_id": "silver_manchurian", "name": "Veg Manchurian", "price": 320, "isVeg": True, "inStock": 1, "category": "Chinese"},
    ],
}

for _rid, _items in MENUS.items():
    _rest = next(r for r in RESTAURANTS if r["id"] == _rid)
    for _item in _items:
        _item["restaurant_id"] = _rid
        _item["restaurant_name"] = _rest["name"]


def _coupon(cid: str, title: str, subtitle: str, description: str, ribbon: str, applicable: bool, bullets: list[str]) -> dict:
    return {
        "id": cid,
        "applicable": applicable,
        "title": title,
        "subtitle": subtitle,
        "description": description,
        "ribbon_text": ribbon,
        "terms_and_conditions": {"title": "Terms", "bullet_texts": bullets},
    }


# fetch_food_coupons shape. Applicable means the offer is COD-eligible in this
# fixture. Minimum order is still checked against the shadow cart.
COUPONS: dict[str, list[dict]] = {
    "rest_spice": [
        {
            "title": "Best coupon",
            "type": "best_coupon",
            "coupons": [
                _coupon(
                    "POOL50",
                    "FLAT ₹50 OFF",
                    "On orders above ₹499",
                    "Valid on Cash on Delivery. Code POOL50. Save ₹50.",
                    "COD",
                    True,
                    ["Valid for Cash on Delivery", "Minimum order ₹499", "Discount ₹50"],
                ),
                _coupon(
                    "SAVE80",
                    "FLAT ₹80 OFF",
                    "On orders above ₹799",
                    "Valid on Cash on Delivery. Code SAVE80. Save ₹80.",
                    "COD",
                    True,
                    ["Valid for Cash on Delivery", "Minimum order ₹799", "Discount ₹80"],
                ),
            ],
        },
        {
            "title": "Payment offers",
            "type": "payment_offers",
            "coupons": [
                _coupon(
                    "MEGA120",
                    "FLAT ₹120 OFF",
                    "On orders above ₹399",
                    "Online payment only. Not valid on Cash on Delivery.",
                    "Online payment only",
                    False,
                    ["Card or UPI only", "Not valid on Cash on Delivery"],
                ),
            ],
        },
    ],
    "rest_green": [
        {
            "title": "Best coupon",
            "type": "best_coupon",
            "coupons": [
                _coupon(
                    "LEAF40",
                    "FLAT ₹40 OFF",
                    "On orders above ₹299",
                    "Valid on Cash on Delivery. Code LEAF40. Save ₹40.",
                    "COD",
                    True,
                    ["Valid for Cash on Delivery", "Minimum order ₹299"],
                ),
            ],
        }
    ],
}


DINEOUT: list[dict] = [
    {
        "id": "dout_terrace",
        "name": "The Terrace Cafe",
        "cuisine": ["North Indian", "Chinese"],
        "locality": "Campus Gate",
        "area": "Riverside",
        "rating": {"value": "4.5", "count": 1860},
        "costForTwo": "₹700 for two",
        "distance": "1.2 km",
        "highlights": ["Rooftop", "Outdoor seating"],
        "offers": [{"offerTitle": "20% off total bill", "offerDescription": "Free booking"}],
        "availableDeals": [{"dealTitle": "20% off total bill", "ticketId": 20}],
        "address": "Rooftop, Campus Gate, Riverside",
        "timings": "12:00 PM to 11:30 PM",
        "amenities": ["Outdoor seating", "Wifi"],
        "keywords": ["north indian", "chinese", "rooftop", "cafe"],
    },
    {
        "id": "dout_banana",
        "name": "Banana Leaf Room",
        "cuisine": ["South Indian"],
        "locality": "Campus Gate",
        "area": "Riverside",
        "rating": {"value": "4.3", "count": 940},
        "costForTwo": "₹600 for two",
        "distance": "0.8 km",
        "highlights": ["Pure veg"],
        "offers": [{"offerTitle": "15% off total bill", "offerDescription": "Free booking"}],
        "availableDeals": [{"dealTitle": "15% off total bill", "ticketId": 15}],
        "address": "Ground floor, Campus Gate, Riverside",
        "timings": "11:00 AM to 10:30 PM",
        "amenities": ["Pure veg"],
        "keywords": ["south indian", "veg", "thali"],
    },
]


def _slot(slot_id: int, display: str, hour_epoch_offset: int, discount: int, date_str: str, title: str | None = None) -> dict:
    return {
        "isFree": True,
        "slotId": slot_id,
        "displayTime": display,
        "reservationTime": 1_765_900_000 + hour_epoch_offset,
        "slotGroupName": "Dinner",
        "availableInventory": 6,
        "dateStr": date_str,
        "deals": [
            {
                "itemId": f"dout_terrace-{slot_id}",
                "ticketId": str(slot_id),
                "slotId": slot_id,
                "title": title or f"{discount}% off total bill",
                "discountPercentage": discount,
                "displayFee": "Free booking",
                "bookingPrice": 0,
                "isFree": True,
                "availableInventory": 6,
                "dealCategory": "WALKIN",
                "soldOut": False,
            }
        ],
    }


def dineout_slots(date_str: str) -> list[dict]:
    return [
        _slot(801, "8:00 PM", 0, 20, date_str),
        _slot(830, "8:30 PM", 1800, 20, date_str, title="Free dinner"),
        _slot(900, "9:00 PM", 3600, 15, date_str),
    ]


def public_restaurant(rest: dict) -> dict:
    keys = (
        "id",
        "name",
        "cuisines",
        "avgRating",
        "totalRatings",
        "costForTwo",
        "areaName",
        "distanceKm",
        "deliveryTimeMinutes",
        "deliveryTimeRange",
        "veg",
        "offer",
        "availabilityStatus",
        "nextOpenTime",
    )
    return {key: rest[key] for key in keys if key in rest}


def public_dineout(rest: dict) -> dict:
    keys = (
        "id",
        "name",
        "cuisine",
        "locality",
        "area",
        "rating",
        "costForTwo",
        "distance",
        "highlights",
        "offers",
        "availableDeals",
    )
    return {key: rest[key] for key in keys if key in rest}


def mcp_result(data: dict, summary: str) -> dict:
    """Official-style tool result. Callers should read structuredContent."""
    return {
        "structuredContent": {"success": True, "data": data, "message": summary},
        "content": [{"type": "text", "text": summary}],
        "isError": False,
    }
