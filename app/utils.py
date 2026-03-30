import re


def mask_sensitive_data(text: str) -> str:
    text = re.sub(r"\b\d{4,8}\b", "[REDACTED_OTP]", text)
    text = re.sub(r"http[s]?://\S+", "[SECURE_LINK_REMOVED]", text)
    return text


def clean_email_text(text: str) -> str:
    if not text:
        return ""

    # Remove URLs
    text = re.sub(r"http[s]?://\S+", "", text)

    # Remove common unsubscribe lines
    text = re.sub(r"unsubscribe.*", "", text, flags=re.IGNORECASE)

    # Remove mobile/device signature lines
    text = re.sub(r"sent from.*", "", text, flags=re.IGNORECASE)

    # Remove simple reply-chain markers
    text = re.sub(r"on .* wrote:", "", text, flags=re.IGNORECASE)

    # Normalize newlines
    text = re.sub(r"\n+", "\n", text)

    # Normalize spaces
    text = re.sub(r"\s+", " ", text)

    return text.strip()