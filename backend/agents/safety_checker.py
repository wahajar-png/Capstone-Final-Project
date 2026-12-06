import re


SENSITIVE_PATTERNS = {
    "social_security_number": r"\b\d{3}-\d{2}-\d{4}\b",
    "credit_card": r"\b(?:\d[ -]*?){13,19}\b",
    "password": r"(?i)\bpassword\s*[:=]\s*\S+",
}


def check_safety(message: str):
    detected_items = []

    for category, pattern in SENSITIVE_PATTERNS.items():
        if re.search(pattern, message):
            detected_items.append(category)

    if detected_items:
        return {
            "safe": False,
            "reason": "Your message appears to contain sensitive personal information. Please remove it before submitting.",
            "detected_items": detected_items
        }

    return {
        "safe": True,
        "reason": "Message passed the privacy check.",
        "detected_items": []
    }