
EMERGENCY_KEYWORDS = [
    "chest pain",
    "difficulty breathing",
    "cannot breathe",
    "can't breathe",
    "severe bleeding",
    "uncontrolled bleeding",
    "unconscious",
    "passed out",
    "seizure",
    "face drooping",
    "sudden weakness",
    "severe allergic reaction"
]

URGENT_KEYWORDS = [
    "high fever",
    "persistent vomiting",
    "severe pain",
    "wound infection",
    "increasing swelling",
    "pus from wound",
    "wound bleeding",
    "medication reaction"
]


def check_safety_alert(message: str):

    if not message.strip():
        raise ValueError("Please enter a message.")

    text = message.lower()

    emergency_matches = [
        keyword for keyword in EMERGENCY_KEYWORDS
        if keyword in text
    ]

    urgent_matches = [
        keyword for keyword in URGENT_KEYWORDS
        if keyword in text
    ]

    if emergency_matches:
        return {
            "level": "emergency",
            "alert": "Potential emergency warning signs detected.",
            "message": (
                "Seek emergency medical help now. "
                "Do not wait for an AI response."
            ),
            "matched_keywords": emergency_matches
        }

    if urgent_matches:
        return {
            "level": "urgent",
            "alert": "A symptom requiring prompt medical attention may be present.",
            "message": (
                "Contact your healthcare team promptly "
                "for medical advice."
            ),
            "matched_keywords": urgent_matches
        }

    return {
        "level": "no_keyword_match",
        "alert": "No configured warning keywords were detected.",
        "message": (
            "This does not mean that your symptoms are safe. "
            "Contact your healthcare team if you are concerned "
            "or your condition is worsening."
        ),
        "matched_keywords": []
    }
