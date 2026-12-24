import os
from dotenv import load_dotenv
from google import genai
from PIL import Image

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def generate_conclusion(chart_names: list, data_type: str = "student") -> str:
    images = []
    for name in chart_names:
        if os.path.exists(name):
            images.append(Image.open(name))
        else:
            print(f"Warning: '{name}' not found, skipping.")

    if not images:
        return "Error: No valid PNG chart files were found."

    prompt = f"""
    You are a data analyst writing a summary for a {data_type} Excel report.
    Carefully read all values, labels, and trends directly from the attached chart(s).

    Rules:
    - Write ONE single plain-text paragraph (no bullet points, no markdown, no bold text).
    - Length MUST be strictly between 100 and 130 words (aim for 115 words).
    - Mention the biggest strength, the weakest area or risk, and one clear takeaway.
    - Use only the numbers and labels visible in the charts; do not invent figures.
    """

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[prompt, *images]
        )
        text = response.text.strip()

        # Quick word-count lock
        word_count = len(text.split())
        if word_count < 100 or word_count > 130:
            fix_prompt = (
                "Rewrite this paragraph so it is strictly between 110 and 120 words, "
                f"plain text only, keeping all numbers exact:\n\n{text}"
            )
            fix_response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=fix_prompt
            )
            text = fix_response.text.strip()

        return text

    except Exception as e:
        return f"Summary unavailable right now ({e})."


if __name__ == "__main__":
    # Just put your PNG filenames here (make sure they are in the same folder)
    png_files = ["C:/Users/Aiman/OneDrive/Pictures/Screenshots/Screenshot 2026-12-24 221432.png"]

    report = generate_conclusion(png_files, data_type="student")
    print("\n--- CONCLUSION ---")
    print(report)
    print(f"\nWord count: {len(report.split())}")
  