from pathlib import Path
from fpdf import FPDF

OUT_DIR = Path(__file__).parent / "reports"
OUT_DIR.mkdir(exist_ok=True)


def write_pdf(filename: str, title: str, sections: list[tuple[str, str]]) -> Path:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    for heading, body in sections:
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, heading, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 11)
        pdf.multi_cell(0, 6, body)
        pdf.ln(3)

    out_path = OUT_DIR / filename
    pdf.output(str(out_path))
    return out_path


def main():
    m1 = write_pdf(
        "Milestone1_Speech_and_Recipe_Data.pdf",
        "Milestone 1: Speech Recognition & Recipe Dataset",
        [
            ("1. Project Overview",
             "Project: AI Cooking Assistant Using Voice Commands (AI & ML Minor Project).\n"
             "Goal: Capture spoken ingredient lists, normalize terms, and prepare a structured recipe dataset."),
            ("2. Speech Recognition Setup",
             "Implemented speech_handler.py supporting browser Web Speech API (en-IN) as well as local "
             "SpeechRecognition microphone capture. Spoken sentences such as 'I have paneer, tomatoes, and onions' "
             "are cleaned by removing filler words and mapping plurals/aliases (e.g., tomatoes -> tomato, dal -> lentils)."),
            ("3. Recipe Dataset Preparation",
             "Created data/recipes.json containing 15+ multi-cuisine recipes (Paneer Butter Masala, Aloo Jeera, "
             "Masala Omelette, Tomato Garlic Pasta, Vegetable Fried Rice, Dal Tadka, Chicken Stir Fry, Poha, etc.). "
             "Each record includes id, name, diet (veg/vegan/non-veg), prep_time_min, calories, ingredients, and steps."),
        ],
    )

    m2 = write_pdf(
        "Milestone2_Final_Report.pdf",
        "Milestone 2: Ingredient Matching, Conversation & TTS",
        [
            ("1. Ingredient Matching & Ranking",
             "Implemented matcher.py using a weighted scoring formula combining matched ingredient count (65%) "
             "and recipe ingredient coverage ratio (35%), with partial-word matching for natural speech."),
            ("2. Conversational Flow & Filters",
             "Users can refine suggestions using dietary preference (All, Vegetarian, Vegan, Non-Veg) and "
             "maximum cooking time (15, 25, or 30 mins). The assistant asks contextual follow-up questions "
             "when filters are unset or offers to walk through cooking steps."),
            ("3. Text-to-Speech & Web App",
             "Built a Flask web application (app.py + templates/index.html) that speaks recipe recommendations "
             "and follow-up questions aloud using Web Speech Synthesis (with pyttsx3 fallback for local CLI)."),
        ],
    )

    print("Generated:", m1)
    print("Generated:", m2)


if __name__ == "__main__":
    main()
