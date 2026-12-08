import json
import re
from pathlib import Path

DATA_PATH = Path(__file__).parent / "data" / "recipes.json"

STOP_WORDS = {
    "i", "have", "got", "with", "and", "some", "the", "a", "an", "in", "my",
    "fridge", "kitchen", "today", "please", "suggest", "recipe", "recipes",
    "can", "you", "make", "cook", "for", "me", "want", "to", "using", "how",
    "what", "is", "there", "anything", "quick", "minutes", "minute", "min",
    "mins", "under", "within", "vegetarian", "veg", "vegan", "non", "nonveg"
}

ALIASES = {
    "tomatoes": "tomato",
    "potatoes": "potato",
    "onions": "onion",
    "eggs": "egg",
    "carrots": "carrot",
    "mushrooms": "mushroom",
    "chickpea": "chickpeas",
    "bell peppers": "bell pepper",
    "capsicum": "bell pepper",
    "bananas": "banana",
    "chilies": "chili powder",
    "chilli": "green chili",
    "chiles": "green chili",
    "dal": "lentils",
    "curd": "yogurt",
    "paneer cubes": "paneer",
    "cooking oil": "oil",
}


def _known_ingredients() -> set[str]:
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        recipes = json.load(f)
    known = set()
    for r in recipes:
        for ing in r["ingredients"]:
            known.add(ing.lower())
    return known


def parse_voice_command(text: str) -> dict:
    """Extract ingredients, optional diet, and optional max_time from natural speech."""
    if not text:
        return {"ingredients": [], "diet": None, "max_time": None, "wants_steps": False}

    lowered = text.lower().strip()
    wants_steps = any(k in lowered for k in ("how to", "steps", "method", "read", "banao", "kaise"))

    # Detect diet spoken in voice command
    diet = None
    if re.search(r"\bnon[\s-]?veg\b", lowered):
        diet = "non-veg"
    elif re.search(r"\bvegan\b", lowered):
        diet = "vegan"
    elif re.search(r"\bveg(?:etarian)?\b", lowered):
        diet = "veg"

    # Detect time constraint spoken in voice command (e.g., "in 15 minutes", "under 20 mins")
    max_time = None
    time_match = re.search(r"(?:in|under|within)\s+(\d{1,3})\s*(?:min|mins|minutes?)", lowered)
    if time_match:
        max_time = int(time_match.group(1))

    # Normalize aliases
    cleaned = lowered
    for plural, singular in ALIASES.items():
        cleaned = re.sub(rf"\b{re.escape(plural)}\b", singular, cleaned)

    known = _known_ingredients()
    found = []

    # First, match multi-word and single-word known ingredients directly anywhere in speech
    for ing in sorted(known, key=len, reverse=True):
        if re.search(rf"\b{re.escape(ing)}\b", cleaned) and ing not in found:
            found.append(ing)

    # Fallback: if no known ingredients matched, extract remaining non-stopword nouns
    if not found:
        chunks = re.split(r"[,&]|\band\b|\bwith\b", cleaned)
        for chunk in chunks:
            words = [w for w in re.findall(r"[a-z]+", chunk) if w not in STOP_WORDS]
            if words:
                phrase = " ".join(words)
                if phrase not in found:
                    found.append(phrase)

    return {
        "ingredients": found,
        "diet": diet,
        "max_time": max_time,
        "wants_steps": wants_steps,
    }


def extract_ingredients(text: str) -> list[str]:
    return parse_voice_command(text)["ingredients"]
