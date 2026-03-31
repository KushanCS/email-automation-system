import re

try:
    from bs4 import BeautifulSoup
except ImportError:  # pragma: no cover - depends on optional dependency
    BeautifulSoup = None


def html_to_text(text: str) -> str:
    if not text:
        return ""

    if "<" in text and ">" in text:
        if BeautifulSoup is not None:
            soup = BeautifulSoup(text, "html.parser")

            for tag in soup(["script", "style"]):
                tag.decompose()

            text = soup.get_text(separator=" ")
        else:
            text = re.sub(r"<[^>]+>", " ", text)

    text = re.sub(r"\s+", " ", text)
    return text.strip()


def mask_sensitive_data(text: str) -> str:
    text = re.sub(r"\b\d{4,8}\b", "[REDACTED_OTP]", text)
    text = re.sub(r"http[s]?://\S+", "[SECURE_LINK_REMOVED]", text)
    return text


def clean_email_text(text: str) -> str:
    if not text:
        return ""

    text = html_to_text(text)
    text = re.sub(r"http[s]?://\S+", "", text)
    text = re.sub(r"unsubscribe.*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"sent from.*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"on .* wrote:", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\n+", "\n", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()
