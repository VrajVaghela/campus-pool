"""Deterministic preference parser. Used alone, and as a backstop for the LLM."""

from __future__ import annotations

import re

DISHES = [
    "veg manchurian",
    "paneer roll",
    "egg roll",
    "chicken biryani",
    "veg biryani",
    "manchurian",
    "biryani",
    "paneer",
    "roll",
]

GO_RE = re.compile(
    r"(let['’]s go|lets go|that['’]s everyone|thats everyone|order now|pool it|go ahead)",
    re.I,
)
EDIT_RE = re.compile(r"\b(instead|change|switch|make mine|edit)\b", re.I)
DINE_RE = re.compile(r"\b(dine\s?out|dineout|go out|book a table|table for)\b", re.I)


def keyword_parse(text: str) -> dict:
    raw = text or ""
    lower = raw.lower()
    budget = _budget(raw)
    diet = _diet(lower)
    likes = _likes(lower)
    dislikes = _dislikes(lower)
    allergies = _allergies(lower)
    if GO_RE.search(raw):
        intent = "go"
    elif EDIT_RE.search(raw):
        intent = "edit"
    elif DINE_RE.search(raw):
        intent = "dineout"
    elif budget or diet or likes:
        intent = "preference"
    else:
        intent = "chat"
    return {
        "budget": budget,
        "diet": diet,
        "likes": likes,
        "dislikes": dislikes,
        "allergies": allergies,
        "intent": intent,
    }


INTENT_ALIASES = {
    "preference": "preference",
    "preferences": "preference",
    "prefer": "preference",
    "order_food": "preference",
    "food_order": "preference",
    "order": "preference",
    "set_preference": "preference",
    "craving": "preference",
    "go": "go",
    "lets_go": "go",
    "let_s_go": "go",
    "order_now": "go",
    "pool_it": "go",
    "go_ahead": "go",
    "checkout": "go",
    "thats_everyone": "go",
    "that_s_everyone": "go",
    "edit": "edit",
    "change": "edit",
    "update": "edit",
    "switch": "edit",
    "dineout": "dineout",
    "dine_out": "dineout",
    "book_table": "dineout",
    "go_out": "dineout",
    "table": "dineout",
    "chat": "chat",
    "greeting": "chat",
    "other": "chat",
}

DIET_ALIASES = {
    "veg": "veg",
    "vegetarian": "veg",
    "veggie": "veg",
    "pure_veg": "veg",
    "pureveg": "veg",
    "egg": "egg",
    "eggetarian": "egg",
    "eggitarian": "egg",
    "non_veg": "non-veg",
    "nonveg": "non-veg",
    "non_vegetarian": "non-veg",
    "nonvegetarian": "non-veg",
    "chicken": "non-veg",
    "mutton": "non-veg",
    "fish": "non-veg",
}


def merge_prefs(primary: dict | None, fallback: dict) -> dict:
    """A valid model field replaces the keyword field. Invalid fields stay keyword."""
    if not primary:
        return dict(fallback)
    primary = normalize_llm_prefs(primary)
    merged = dict(fallback)
    budget = primary.get("budget")
    if isinstance(budget, bool) or not isinstance(budget, int) or not 10 <= budget <= 9999:
        merged["budget"] = fallback.get("budget")
    else:
        merged["budget"] = budget
    diet = primary.get("diet")
    merged["diet"] = diet if diet in ("veg", "egg", "non-veg") else fallback.get("diet")
    intent = primary.get("intent")
    if intent in ("preference", "go", "edit", "dineout", "chat"):
        merged["intent"] = intent
    else:
        merged["intent"] = fallback.get("intent")
    if merged.get("intent") == "chat" and fallback.get("intent") in ("go", "edit", "dineout", "preference"):
        merged["intent"] = fallback["intent"]
    likes = primary.get("likes")
    if isinstance(likes, list) and likes and all(isinstance(item, str) and item.strip() for item in likes):
        merged["likes"] = [item.strip() for item in likes]
    else:
        merged["likes"] = list(fallback.get("likes") or [])
    for key in ("dislikes", "allergies"):
        value = primary.get(key)
        if isinstance(value, list):
            merged[key] = [str(item) for item in value]
        else:
            merged[key] = list(fallback.get(key) or [])
    return merged


def normalize_llm_prefs(primary: dict) -> dict:
    """Coerce common LLM field shapes into the types merge_prefs expects."""
    if not isinstance(primary, dict):
        return {}
    normalized = dict(primary)
    normalized["budget"] = _normalize_budget(primary.get("budget"))
    normalized["diet"] = _normalize_diet(primary.get("diet"))
    normalized["intent"] = _normalize_intent(primary.get("intent"))
    normalized["likes"] = _normalize_string_list(primary.get("likes"))
    normalized["dislikes"] = _normalize_string_list(primary.get("dislikes"), allow_empty=True)
    normalized["allergies"] = _normalize_string_list(primary.get("allergies"), allow_empty=True)
    return normalized


def _normalize_budget(value) -> int | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, int):
        return value if 10 <= value <= 9999 else None
    if isinstance(value, float):
        if value.is_integer():
            amount = int(value)
            return amount if 10 <= amount <= 9999 else None
        return None
    if not isinstance(value, str):
        return None
    text = value.strip()
    if not text:
        return None
    found = _budget(text)
    if found is not None:
        return found if 10 <= found <= 9999 else None
    digits = re.findall(r"\d{2,4}", text.replace(",", ""))
    if not digits:
        return None
    amount = int(digits[-1])
    return amount if 10 <= amount <= 9999 else None


def _normalize_diet(value) -> str | None:
    if not isinstance(value, str):
        return None
    key = re.sub(r"[^a-z]+", "_", value.strip().lower()).strip("_")
    if key in DIET_ALIASES:
        return DIET_ALIASES[key]
    if value.strip().lower() in ("veg", "egg", "non-veg"):
        return value.strip().lower()
    return None


def _normalize_intent(value) -> str | None:
    if not isinstance(value, str):
        return None
    key = re.sub(r"[^a-z]+", "_", value.strip().lower()).strip("_")
    return INTENT_ALIASES.get(key)


def _normalize_string_list(value, allow_empty: bool = False) -> list[str] | None:
    if isinstance(value, str) and value.strip():
        return [value.strip()]
    if not isinstance(value, list):
        return None
    items = [str(item).strip() for item in value if str(item).strip()]
    if items:
        return items
    return [] if allow_empty else None


def _budget(text: str) -> int | None:
    patterns = [
        r"₹\s*(\d{2,4})",
        r"(?:rs\.?|inr)\s*(\d{2,4})",
        r"(?:budget|under|around|about|below|max)\s*₹?\s*(\d{2,4})",
    ]
    found: list[int] = []
    for pattern in patterns:
        for match in re.finditer(pattern, text, flags=re.I):
            found.append(int(match.group(1)))
    return found[-1] if found else None


def _diet(lower: str) -> str | None:
    if re.search(r"\bnon-veg\b|\bchicken\b|\bmutton\b|\bfish\b|\bprawn\b", lower):
        return "non-veg"
    if re.search(r"\begg\b", lower):
        return "egg"
    if re.search(r"\bveg\b|\bvegetarian\b", lower):
        return "veg"
    return None


def _likes(lower: str) -> list[str]:
    found: list[str] = []
    for phrase in DISHES:
        if phrase in lower and not any(phrase in earlier for earlier in found):
            found.append(phrase)
    return found


def _dislikes(lower: str) -> list[str]:
    found = []
    for match in re.finditer(r"\bno ([a-z]+)|without ([a-z]+)", lower):
        word = match.group(1) or match.group(2)
        if word not in {"one", "thanks", "problem"}:
            found.append(word)
    return found


def _allergies(lower: str) -> list[str]:
    found = []
    for match in re.finditer(r"allergic to ([a-z ]+)", lower):
        found.append(match.group(1).strip())
    return found
