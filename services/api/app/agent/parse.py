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


def merge_prefs(primary: dict | None, fallback: dict) -> dict:
    """A valid model field replaces the keyword field. Invalid fields stay keyword."""
    if not primary:
        return dict(fallback)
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
