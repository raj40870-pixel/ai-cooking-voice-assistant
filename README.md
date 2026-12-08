# AI Cooking Assistant Using Voice Commands

An interactive Python + Flask voice cooking assistant built for the **Nyeras AI & ML Minor Project**. Speak or type the ingredients you have on hand, filter by dietary preference and cooking time, and hear ranked recipe suggestions with spoken follow-up prompts.

## Project Structure
- `data/recipes.json` — Curated dataset of 15+ recipes with ingredients, diet tags, prep time, calories, and cooking steps.
- `speech_handler.py` — Ingredient extraction and plural/alias normalization, plus optional local mic (`SpeechRecognition`) and offline TTS (`pyttsx3`).
- `matcher.py` — Weighted ingredient overlap & coverage ranker, diet/time filtering, and conversational follow-up generator.
- `app.py` — Flask web server exposing `/` and `POST /api/suggest`.
- `templates/index.html` — Browser UI with Web Speech API voice input and Text-to-Speech output.
- `generate_reports.py` — Generates `Milestone1_Speech_and_Recipe_Data.pdf` and `Milestone2_Final_Report.pdf`.

## Run Locally
```bash
pip install -r requirements.txt
python app.py
```
Open `http://127.0.0.1:5000` in Chrome or Edge.
