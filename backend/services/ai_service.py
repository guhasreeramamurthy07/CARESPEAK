
import os
from dotenv import load_dotenv
from google import genai

# Load API key from backend/.env
load_dotenv()

API_KEY = os.getenv("GOOGLE_API_KEY")

if not API_KEY:
    raise RuntimeError("GOOGLE_API_KEY not found in .env file")

# Connect to Gemini
client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"


def ask_gemini(question: str, discharge_text: str, language: str = "English") -> str:
    """
    Answer patient questions using the supplied discharge instructions.
    """

    if not question.strip():
        raise ValueError("Please enter a question.")

    if not discharge_text.strip():
        raise ValueError("No discharge instructions were provided.")

    prompt = f"""
You are CARESPEAK, a patient-friendly discharge instruction assistant.

Your task:
Explain the patient's discharge instructions in simple language.

STRICT RULES:
1. Use only information present in the supplied discharge document.
2. Never invent medication names, doses, timings or medical instructions.
3. If the answer is missing from the document, clearly say:
   "This information is not available in your discharge summary.
   Please contact your healthcare team."
4. Do not diagnose diseases or prescribe treatments.
5. Keep the explanation short, clear and easy to understand.
6. Answer in the requested language.

Requested language: {language}

DISCHARGE DOCUMENT:
{discharge_text}

PATIENT QUESTION:
{question}

Your answer:
"""

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        if not response.text:
            return "I couldn't generate an answer. Please contact your healthcare team."

        return response.text.strip()

    except Exception as error:
        print(f"Gemini API error: {error}")
        raise RuntimeError("Unable to contact the AI assistant. Please try again.")


def evaluate_teach_back(
    instruction: str,
    patient_response: str,
    discharge_text: str,
    language: str = "English"
) -> str:

    if not patient_response.strip():
        raise ValueError("Please enter your explanation.")

    if not discharge_text.strip():
        raise ValueError("No discharge instructions were provided.")

    prompt = f"""
You are CARESPEAK, a patient education assistant.

Evaluate the patient's understanding using ONLY the
provided discharge instructions.

DISCHARGE INSTRUCTIONS:
{discharge_text}

INSTRUCTION TO UNDERSTAND:
{instruction}

PATIENT'S EXPLANATION:
{patient_response}

RESPONSE LANGUAGE: {language}

Follow these rules:
1. Identify what the patient understood correctly.
2. Identify any misunderstanding or missing information.
3. Explain the correct information in simple language.
4. Never invent medical instructions.
5. If the information is unclear or missing, tell the
   patient to contact their healthcare team.
6. Never change medication doses or treatment instructions.
7. Be supportive, kind, and non-judgmental.

Format your response as:

What you understood correctly:
...

What needs clarification:
...

Let's remember:
...
"""

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        if not response.text:
            return "Unable to evaluate your response. Please contact your healthcare team."

        return response.text.strip()

    except Exception as error:
        print(f"Teach-Back API error: {error}")
        raise RuntimeError("Unable to evaluate your response. Please try again.")


def generate_recovery_timeline(
    discharge_text: str,
    language: str = "English"
) -> str:

    if not discharge_text.strip():
        raise ValueError("No discharge instructions were provided.")

    prompt = f"""
You are CARESPEAK, a patient education assistant.

Create a simple recovery timeline using ONLY the
information in the discharge instructions below.

DISCHARGE INSTRUCTIONS:
{discharge_text}

RESPONSE LANGUAGE: {language}

Rules:
1. Organize the instructions chronologically.
2. Use Day 1, Day 2, Day 3, etc., only when the
   document supports that timing.
3. Include follow-up appointments only when specified.
4. Include medication information only as written.
5. Never invent dates, medication doses, or activities.
6. If timing is not specified, label it "Timing not specified".
7. If information is missing, say so clearly.
8. Use simple, patient-friendly language.
9. Remind patients to contact their healthcare team
   if they are unsure about an instruction.

Return a clear, readable recovery timeline.
"""

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        if not response.text:
            return "Unable to generate the recovery timeline."

        return response.text.strip()

    except Exception as error:
        print(f"Timeline API error: {error}")
        raise RuntimeError("Unable to generate the recovery timeline. Please try again.")
