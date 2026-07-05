import os
from dotenv import load_dotenv
from google import genai

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("GOOGLE_API_KEY not set. Please check your .env file.")

client = genai.Client(api_key=api_key)

ANALYSIS_PROMPT = """You are an expert CV reviewer and career coach. Analyze the following CV content and provide structured feedback in these categories:

1. **Content & Relevance**: Does the CV highlight relevant skills, experience, and achievements? Suggest specific improvements.
2. **Structure & Organization**: Evaluate layout, sections, and flow. Suggest structural improvements.
3. **Presentation & Formatting**: Assess readability, consistency, and professional appearance.
4. **Impact & Achievements**: Are accomplishments quantified and impactful? Suggest ways to strengthen them.
5. **Missing Elements**: What key sections or information are missing (e.g., summary, skills, certifications)?
6. **Overall Score**: Rate the CV from 1-10.

CV Content:
---
{cv_text}
---

Provide your analysis in a clear, structured, and constructive manner. Be specific and actionable."""

OPTIMIZATION_PROMPT = """You are an expert CV writer. Rewrite and optimize the following CV to make it more impactful, professional, and ATS-friendly. Improve the content, structure, and presentation.

Guidelines:
- Use strong action verbs and quantify achievements where possible
- Ensure consistent formatting and professional language
- Add a professional summary if missing
- Organize skills into relevant categories
- Use proper section headings (Summary, Experience, Education, Skills, etc.)
- Keep it concise and impactful (ideally 1-2 pages)

Original CV:
---
{cv_text}
---

Return the optimized CV in plain text format with clear section headings."""

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

def analyze_cv(cv_text: str) -> str:
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=ANALYSIS_PROMPT.format(cv_text=cv_text)
    )
    return response.text

def optimize_cv(cv_text: str) -> str:
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=OPTIMIZATION_PROMPT.format(cv_text=cv_text)
    )
    return response.text
