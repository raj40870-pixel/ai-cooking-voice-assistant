import io
import speech_recognition as sr
import streamlit as st
import streamlit.components.v1 as components
from matcher import build_conversational_reply, match_recipes
from speech_handler import parse_voice_command

st.set_page_config(page_title="AI Cooking Assistant", page_icon="🍳", layout="centered")

st.title("AI Cooking Assistant Using Voice Commands")
st.caption("Speak or type your available ingredients, filter by diet or prep time, and hear recipe suggestions aloud.")

audio_data = st.audio_input("🎤 Speak your ingredients (click mic to record)")
spoken_text = ""

if audio_data is not None:
    recognizer = sr.Recognizer()
    try:
        audio_bytes = io.BytesIO(audio_data.getvalue())
        with sr.AudioFile(audio_bytes) as source:
            audio = recognizer.record(source)
        spoken_text = recognizer.recognize_google(audio, language="en-IN")
        st.success(f"Heard: **{spoken_text}**")
    except Exception:
        st.warning("Could not clearly understand audio—please try speaking again or type below.")

query = st.text_input(
    "Ingredients or Voice Command",
    value=spoken_text,
    placeholder="e.g. I have paneer, tomato, onion in 25 minutes vegetarian",
)

col1, col2, col3 = st.columns(3)
with col1:
    diet = st.selectbox("Diet", ["all", "veg", "vegan", "non-veg"])
with col2:
    time_choice = st.selectbox("Max Time (mins)", ["Any", "15", "25", "30"])
with col3:
    tts_enabled = st.checkbox("Speak response (TTS)", value=True)

max_time = None if time_choice == "Any" else int(time_choice)

if (st.button("Find Recipes", type="primary") or spoken_text) and query.strip():
    parsed = parse_voice_command(query)
    active_diet = parsed["diet"] if (diet == "all" and parsed["diet"]) else diet
    active_time = parsed["max_time"] if (max_time is None and parsed["max_time"]) else max_time

    matches = match_recipes(
        parsed["ingredients"],
        diet=active_diet,
        max_time=active_time,
        raw_query=query,
    )
    convo = build_conversational_reply(
        parsed["ingredients"],
        matches,
        diet=active_diet,
        max_time=active_time,
        wants_steps=parsed["wants_steps"],
    )

    st.info(f"**Assistant:** {convo['reply']}\n\n**Follow-up:** {convo['follow_up']}")

    if tts_enabled:
        spoken = (convo["reply"] + " " + convo["follow_up"]).replace('"', "'")
        components.html(
            f"""
            <script>
              if ('speechSynthesis' in window) {{
                window.speechSynthesis.cancel();
                const u = new SpeechSynthesisUtterance("{spoken}");
                window.speechSynthesis.speak(u);
              }}
            </script>
            """,
            height=0,
        )

    for r in matches:
        with st.container(border=True):
            st.subheader(f"{r['name']} ({r['match_percent']}% match)")
            st.caption(f"{r['diet'].upper()} • {r['prep_time_min']} mins • {r['calories']} kcal")
            st.write(f"**Matched:** {', '.join(r['matched_ingredients']) or '—'}")
            st.write(f"**Missing:** {', '.join(r['missing_ingredients']) or 'None'}")
            for i, step in enumerate(r["steps"], 1):
                st.write(f"{i}. {step}")
