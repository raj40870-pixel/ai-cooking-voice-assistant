import json
from pathlib import Path

DATA_PATH = Path(__file__).parent / "data" / "recipes.json"


def load_recipes() -> list[dict]:
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def match_recipes(
    user_ingredients: list[str],
    diet: str = "all",
    max_time: int | None = None,
    raw_query: str = "",
    top_k: int = 4,
) -> list[dict]:
    """Rank recipes by recipe name match, ingredient overlap, coverage ratio, diet, and prep time."""
    recipes = load_recipes()
    user_set = {item.lower().strip() for item in user_ingredients if item.strip()}
    query_lower = raw_query.lower().strip()
    results = []

    for recipe in recipes:
        if diet and diet != "all":
            if diet == "veg" and recipe["diet"] not in ("veg", "vegan"):
                continue
            elif diet == "vegan" and recipe["diet"] != "vegan":
                continue
            elif diet == "non-veg" and recipe["diet"] != "non-veg":
                continue

        if max_time is not None and recipe["prep_time_min"] > max_time:
            continue

        recipe_ings = {i.lower() for i in recipe["ingredients"]}
        matched = sorted(user_set & recipe_ings)
        if not matched and user_set:
            for u in user_set:
                for r in recipe_ings:
                    if u in r or r in u:
                        matched.append(r)
            matched = sorted(set(matched))

        name_bonus = 2.0 if (query_lower and recipe["name"].lower().split(" (")[0] in query_lower) else 0.0

        if user_set and not matched and name_bonus == 0.0:
            continue

        missing = sorted(recipe_ings - set(matched))
        coverage = len(matched) / len(recipe_ings) if recipe_ings else 0.0
        score = round(name_bonus + (len(matched) * 0.65) + (coverage * 0.35), 3)

        results.append({
            **recipe,
            "matched_ingredients": matched,
            "missing_ingredients": missing,
            "match_percent": 100 if name_bonus > 0 and not matched else int(round(coverage * 100)),
            "score": score,
        })

    results.sort(key=lambda r: (r["score"], -r["prep_time_min"]), reverse=True)
    return results[:top_k]


def build_conversational_reply(
    user_ingredients: list[str],
    matches: list[dict],
    diet: str,
    max_time: int | None,
    wants_steps: bool = False,
) -> dict:
    """Create a natural spoken response (including steps when requested) plus a follow-up question."""
    if not matches:
        return {
            "reply": (
                "I couldn't find an exact recipe with those filters. "
                "Try removing the time limit or adding a staple like onion, tomato, or egg."
            ),
            "follow_up": "Would you like to relax the diet or cooking time filter?",
        }

    top = matches[0]
    if wants_steps:
        steps_text = " ".join(f"Step {i + 1}: {s}" for i, s in enumerate(top["steps"]))
        reply = f"Here is how to make {top['name']}. {steps_text}"
        return {"reply": reply, "follow_up": "Would you like another recipe option?"}

    missing_note = (
        f" You'll only need a few extras like {', '.join(top['missing_ingredients'][:3])}."
        if top["missing_ingredients"]
        else " You already have all the ingredients!"
    )

    reply = (
        f"You can make {top['name']} in about {top['prep_time_min']} minutes "
        f"({top['match_percent']}% ingredient match).{missing_note}"
    )

    if diet == "all":
        follow_up = "Do you have any dietary preference like vegetarian or vegan?"
    elif max_time is None:
        follow_up = "How much time do you have to cook—under 15 or 30 minutes?"
    else:
        follow_up = f"Say 'read steps' or click Speak Steps to hear all {len(top['steps'])} steps for {top['name']}."

    return {"reply": reply, "follow_up": follow_up}
