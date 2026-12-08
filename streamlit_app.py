import json
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="AI Cooking Assistant — Voice Commands", page_icon="🍳", layout="wide")

# Hide default Streamlit padding/chrome for a clean app look
st.markdown(
    """
    <style>
      .block-container { padding-top: 1.5rem; padding-bottom: 1rem; max-width: 980px; }
      header[data-testid="stHeader"] { background: transparent; }
    </style>
    """,
    unsafe_allow_html=True,
)

recipes_json = Path("data/recipes.json").read_text(encoding="utf-8")

html_code = f"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <style>
    :root {{
      --bg: #f6f8fb;
      --card: #ffffff;
      --ink: #0f172a;
      --muted: #475569;
      --border: #e2e8f0;
      --accent: #ea580c;
      --accent-dark: #c2410c;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--ink);
      line-height: 1.6;
      padding: 12px;
    }}
    .wrap {{ max-width: 920px; margin: 0 auto; }}
    .header {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 24px;
      margin-bottom: 18px;
    }}
    .header h1 {{ font-size: 1.65rem; margin-bottom: 6px; }}
    .header p {{ color: var(--muted); font-size: 0.95rem; }}
    .controls {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 20px;
      margin-bottom: 18px;
    }}
    .input-row {{ display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 14px; }}
    input[type="text"] {{
      flex: 1;
      min-width: 220px;
      padding: 12px 14px;
      border: 1px solid var(--border);
      border-radius: 8px;
      font-size: 0.98rem;
    }}
    .filters {{ display: flex; gap: 12px; flex-wrap: wrap; align-items: center; font-size: 0.9rem; color: var(--muted); }}
    select {{
      padding: 8px 12px;
      border: 1px solid var(--border);
      border-radius: 8px;
      background: #fff;
      font-size: 0.9rem;
    }}
    button {{
      padding: 11px 18px;
      border: none;
      border-radius: 8px;
      font-weight: 600;
      cursor: pointer;
      font-size: 0.94rem;
    }}
    .btn-voice {{ background: #0f172a; color: #fff; }}
    .btn-voice.listening {{ background: #dc2626; }}
    .btn-ask {{ background: var(--accent); color: #fff; }}
    .btn-ask:hover {{ background: var(--accent-dark); }}
    .assistant-box {{
      display: none;
      background: #fff7ed;
      border: 1px solid #fdba74;
      border-radius: 12px;
      padding: 16px 18px;
      margin-bottom: 18px;
    }}
    .assistant-box strong {{ color: #9a3412; }}
    .follow-up {{ margin-top: 6px; font-size: 0.9rem; color: #7c2d12; }}
    .recipes {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(270px, 1fr)); gap: 16px; }}
    .recipe-card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px;
    }}
    .recipe-head {{ display: flex; justify-content: space-between; align-items: start; gap: 8px; margin-bottom: 8px; }}
    .badge {{
      font-size: 0.75rem;
      font-weight: 700;
      padding: 3px 8px;
      border-radius: 999px;
      background: #dcfce7;
      color: #166534;
    }}
    .meta {{ font-size: 0.84rem; color: var(--muted); margin-bottom: 10px; }}
    .ing-list {{ font-size: 0.86rem; margin-bottom: 8px; }}
    .steps {{ padding-left: 18px; font-size: 0.86rem; color: var(--muted); }}
    .steps li {{ margin-bottom: 4px; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="header">
      <h1>AI Cooking Assistant Using Voice Commands</h1>
      <p>Speak or type the ingredients you have (e.g., <em>"I have paneer, tomato, onion, and garlic"</em>), filter by diet or time, and hear recipe suggestions aloud.</p>
    </div>

    <div class="controls">
      <div class="input-row">
        <input id="query" type="text" placeholder="Say or type ingredients (e.g. egg, onion, tomato)..." />
        <button id="micBtn" class="btn-voice" type="button">🎤 Speak</button>
        <button id="askBtn" class="btn-ask" type="button">Find Recipes</button>
      </div>
      <div class="filters">
        <label>Diet:
          <select id="diet">
            <option value="all">All Diets</option>
            <option value="veg">Vegetarian</option>
            <option value="vegan">Vegan</option>
            <option value="non-veg">Non-Vegetarian</option>
          </select>
        </label>
        <label>Max Time:
          <select id="maxTime">
            <option value="any">Any Time</option>
            <option value="15">Under 15 mins</option>
            <option value="25">Under 25 mins</option>
            <option value="30">Under 30 mins</option>
          </select>
        </label>
        <label><input id="ttsToggle" type="checkbox" checked /> Speak response (TTS)</label>
      </div>
    </div>

    <div id="assistantBox" class="assistant-box">
      <div><strong>Assistant:</strong> <span id="replyText"></span></div>
      <div class="follow-up" id="followUpText"></div>
    </div>

    <div id="recipes" class="recipes"></div>
  </div>

  <script>
    const RECIPES = {recipes_json};
    const ALIASES = {{
      "tomatoes": "tomato", "potatoes": "potato", "onions": "onion", "eggs": "egg",
      "carrots": "carrot", "mushrooms": "mushroom", "chickpea": "chickpeas",
      "bell peppers": "bell pepper", "capsicum": "bell pepper", "bananas": "banana",
      "dal": "lentils", "curd": "yogurt"
    }};
    const KNOWN = [...new Set(RECIPES.flatMap(r => r.ingredients.map(i => i.toLowerCase())))].sort((a, b) => b.length - a.length);

    const queryEl = document.getElementById("query");
    const dietEl = document.getElementById("diet");
    const maxTimeEl = document.getElementById("maxTime");
    const ttsEl = document.getElementById("ttsToggle");
    const micBtn = document.getElementById("micBtn");
    const askBtn = document.getElementById("askBtn");
    const assistantBox = document.getElementById("assistantBox");
    const replyText = document.getElementById("replyText");
    const followUpText = document.getElementById("followUpText");
    const recipesEl = document.getElementById("recipes");

    function speak(text) {{
      if (!ttsEl.checked || !("speechSynthesis" in window)) return;
      window.speechSynthesis.cancel();
      window.speechSynthesis.speak(new SpeechSynthesisUtterance(text));
    }}

    function parseVoice(text) {{
      let q = text.toLowerCase().trim();
      for (const [k, v] of Object.entries(ALIASES)) {{
        q = q.replace(new RegExp("\\\\b" + k + "\\\\b", "g"), v);
      }}
      const wantsSteps = /how to|steps|method|read|banao|kaise/.test(q);
      let diet = null;
      if (/\\bnon[\\s-]?veg\\b/.test(q)) diet = "non-veg";
      else if (/\\bvegan\\b/.test(q)) diet = "vegan";
      else if (/\\bveg(etarian)?\\b/.test(q)) diet = "veg";
      const tm = q.match(/(?:in|under|within)\\s+(\\d{{1,3}})\\s*(?:min|mins|minutes?)/);
      const maxTime = tm ? parseInt(tm[1], 10) : null;
      const ings = KNOWN.filter(ing => new RegExp("\\\\b" + ing + "\\\\b").test(q));
      return {{ ings, diet, maxTime, wantsSteps, q }};
    }}

    function searchRecipes() {{
      const raw = queryEl.value.trim();
      if (!raw) return;
      const p = parseVoice(raw);
      const diet = (dietEl.value === "all" && p.diet) ? p.diet : dietEl.value;
      const maxTime = (maxTimeEl.value === "any" && p.maxTime) ? p.maxTime : (maxTimeEl.value === "any" ? null : parseInt(maxTimeEl.value, 10));

      const matches = RECIPES.filter(r => {{
        if (diet !== "all") {{
          if (diet === "veg" && !["veg", "vegan"].includes(r.diet)) return false;
          if (diet === "vegan" && r.diet !== "vegan") return false;
          if (diet === "non-veg" && r.diet !== "non-veg") return false;
        }}
        if (maxTime !== null && r.prep_time_min > maxTime) return false;
        return true;
      }}).map(r => {{
        const rIngs = r.ingredients.map(i => i.toLowerCase());
        const matched = rIngs.filter(i => p.ings.some(u => u === i || i.includes(u) || u.includes(i)));
        const nameMatch = p.q.includes(r.name.toLowerCase().split(" (")[0]) ? 2.0 : 0.0;
        if (p.ings.length && !matched.length && !nameMatch) return null;
        const missing = rIngs.filter(i => !matched.includes(i));
        const cov = matched.length / rIngs.length;
        const score = nameMatch + matched.length * 0.65 + cov * 0.35;
        return {{
          ...r,
          matched_ingredients: matched,
          missing_ingredients: missing,
          match_percent: (nameMatch && !matched.length) ? 100 : Math.round(cov * 100),
          score
        }};
      }}).filter(Boolean).sort((a, b) => b.score - a.score || a.prep_time_min - b.prep_time_min).slice(0, 4);

      let reply = "", followUp = "";
      if (!matches.length) {{
        reply = "I couldn't find an exact recipe with those filters. Try removing the time limit or adding a staple like onion, tomato, or egg.";
        followUp = "Would you like to relax the diet or cooking time filter?";
      }} else {{
        const top = matches[0];
        if (p.wantsSteps) {{
          reply = "Here is how to make " + top.name + ". " + top.steps.map((s, i) => `Step ${{i + 1}}: ${{s}}`).join(" ");
          followUp = "Would you like another recipe option?";
        }} else {{
          const extra = top.missing_ingredients.length ? ` You'll only need a few extras like ${{top.missing_ingredients.slice(0, 3).join(", ")}}.` : " You already have all the ingredients!";
          reply = `You can make ${{top.name}} in about ${{top.prep_time_min}} minutes (${{top.match_percent}}% ingredient match).${{extra}}`;
          followUp = diet === "all" ? "Do you have any dietary preference like vegetarian or vegan?" : `Click Speak Steps to hear all ${{top.steps.length}} steps for ${{top.name}}.`;
        }}
      }}

      assistantBox.style.display = "block";
      replyText.textContent = reply;
      followUpText.textContent = "Follow-up: " + followUp;
      speak(reply + " " + followUp);

      recipesEl.innerHTML = "";
      matches.forEach(r => {{
        const card = document.createElement("div");
        card.className = "recipe-card";
        card.innerHTML = `
          <div class="recipe-head"><h3>${{r.name}}</h3><span class="badge">${{r.match_percent}}% match</span></div>
          <div class="meta">${{r.diet.toUpperCase()}} • ${{r.prep_time_min}} mins • ${{r.calories}} kcal</div>
          <div class="ing-list"><strong>Matched:</strong> ${{r.matched_ingredients.join(", ") || "—"}}</div>
          <div class="ing-list"><strong>Missing:</strong> ${{r.missing_ingredients.join(", ") || "None"}}</div>
          <ol class="steps">${{r.steps.map(s => `<li>${{s}}</li>`).join("")}}</ol>
          <button type="button" style="margin-top:10px;background:#0f172a;color:#fff;padding:7px 12px;font-size:0.82rem;" onclick='speakRecipe(${{JSON.stringify(r.name)}}, ${{JSON.stringify(r.steps)}})'>🔊 Speak Steps</button>
        `;
        recipesEl.appendChild(card);
      }});
    }}

    window.speakRecipe = (name, steps) => {{
      speak(`Cooking steps for ${{name}}. ` + steps.map((s, i) => `Step ${{i + 1}}: ${{s}}`).join(" "));
    }};

    askBtn.addEventListener("click", searchRecipes);
    queryEl.addEventListener("keydown", e => {{ if (e.key === "Enter") searchRecipes(); }});

    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRec) {{
      const rec = new SpeechRec();
      rec.lang = "en-IN";
      rec.interimResults = false;
      micBtn.addEventListener("click", () => {{
        micBtn.classList.add("listening");
        micBtn.textContent = "Listening...";
        rec.start();
      }});
      rec.onresult = e => {{ queryEl.value = e.results[0][0].transcript; searchRecipes(); }};
      rec.onend = () => {{ micBtn.classList.remove("listening"); micBtn.textContent = "🎤 Speak"; }};
    }} else {{
      micBtn.disabled = true;
      micBtn.title = "Browser speech recognition unavailable";
    }}
  </script>
</body>
</html>
"""

components.html(html_code, height=820, scrolling=True)
