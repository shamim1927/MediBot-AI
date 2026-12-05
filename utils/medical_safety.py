
MEDICAL_DISCLAIMER = """
MediBot AI provides general medical information.
It does not diagnose diseases or prescribe medicines.
Always consult a qualified healthcare professional.
"""

# Common emergency-related keywords
EMERGENCY_KEYWORDS = [
    "chest pain",
    "difficulty breathing",
    "shortness of breath",
    "trouble breathing",
    "can't breathe",
    "cannot breathe",
    "severe bleeding",
    "heavy bleeding",
    "unconscious",
    "stroke",
    "face drooping",
    "slurred speech",
    "sudden weakness",
    "seizure",
    "overdose",
    "suicidal",
     "breathing is getting worse",
    "struggling to breathe",
    "face suddenly drooped",
]


def check_emergency(question):
    text = question.lower()

    for keyword in EMERGENCY_KEYWORDS:
        if keyword in text:
            return True

    return False
