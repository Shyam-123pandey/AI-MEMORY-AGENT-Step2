TRIVIAL_PATTERNS = {
    "hi", "hello", "hey", "thanks", "thank you", "ok", "okay", "cool", "great", "noted"
}


def is_meaningful_message(text: str) -> bool:
    cleaned = text.strip().lower()
    if not cleaned:
        return False
    if cleaned in TRIVIAL_PATTERNS:
        return False
    if len(cleaned) < 8:
        return False
    return True
