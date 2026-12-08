from flask import Flask, jsonify, render_template, request
from matcher import build_conversational_reply, match_recipes
from speech_handler import parse_voice_command

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/suggest", methods=["POST"])
def suggest():
    payload = request.get_json(silent=True) or {}
    raw_text = str(payload.get("query", "")).strip()
    diet = str(payload.get("diet", "all")).lower().strip()
    raw_time = payload.get("max_time")

    max_time = None
    if raw_time not in (None, "", "any"):
        try:
            max_time = int(raw_time)
        except ValueError:
            max_time = None

    parsed = parse_voice_command(raw_text)
    if diet == "all" and parsed["diet"]:
        diet = parsed["diet"]
    if max_time is None and parsed["max_time"]:
        max_time = parsed["max_time"]

    ingredients = parsed["ingredients"]
    matches = match_recipes(
        ingredients,
        diet=diet,
        max_time=max_time,
        raw_query=raw_text,
    )
    convo = build_conversational_reply(
        ingredients,
        matches,
        diet=diet,
        max_time=max_time,
        wants_steps=parsed["wants_steps"],
    )

    return jsonify({
        "parsed_ingredients": ingredients,
        "detected_diet": diet,
        "detected_max_time": max_time,
        "matches": matches,
        "reply": convo["reply"],
        "follow_up": convo["follow_up"],
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
