import re

try:
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer, pipeline
except ImportError:  # pragma: no cover - depends on optional dependency
    AutoModelForSeq2SeqLM = None
    AutoTokenizer = None
    pipeline = None

MODEL_NAME = "t5-small"
CLASSIFIER_LABELS = ["otp", "verification", "finance", "job", "spam", "normal"]

_classifier = None
_tokenizer = None
_summary_model = None
_model_load_attempted = False


def _load_models():
    global _classifier, _tokenizer, _summary_model, _model_load_attempted

    if _model_load_attempted:
        return

    _model_load_attempted = True

    if not all([AutoModelForSeq2SeqLM, AutoTokenizer, pipeline]):
        return

    try:
        _classifier = pipeline("zero-shot-classification")
        _tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        _summary_model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
    except Exception:
        _classifier = None
        _tokenizer = None
        _summary_model = None


def _fallback_classification(text: str) -> str:
    cleaned = (text or "").lower()

    if any(word in cleaned for word in ("discount", "offer", "unsubscribe", "sale")):
        return "spam"

    if re.search(
        r"(otp|one[- ]time password|verification code|security code|passcode|login code|auth(?:entication)? code)[^\d]{0,20}\b\d{4,8}\b",
        cleaned,
    ):
        return "otp"

    if any(
        phrase in cleaned
        for phrase in (
            "verify your account",
            "verification link",
            "confirm your email",
            "activate your account",
        )
    ):
        return "verification"

    if any(
        word in cleaned
        for word in ("payment", "invoice", "bank", "transaction", "refund")
    ):
        return "finance"

    if any(word in cleaned for word in ("interview", "job", "application", "hiring")):
        return "job"

    return "normal"


def classify_email_ai(text: str) -> str:
    if not text:
        return "normal"

    _load_models()

    if _classifier is None:
        return _fallback_classification(text)

    try:
        result = _classifier(text[:1000], candidate_labels=CLASSIFIER_LABELS)
    except Exception:
        return _fallback_classification(text)

    return result["labels"][0] if result.get("labels") else "normal"


def _fallback_summary(text: str) -> str:
    sentences = [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+", text.strip())
        if sentence.strip()
    ]

    if not sentences:
        return "No meaningful content to summarize."

    return " ".join(sentences[:2])[:280]


def generate_summary(text: str) -> str:
    if not text or len(text.strip()) < 30:
        return "No meaningful content to summarize."

    _load_models()

    if _tokenizer is None or _summary_model is None:
        return _fallback_summary(text)

    prompt = "summarize: " + text[:1000]

    try:
        inputs = _tokenizer(
            prompt,
            return_tensors="pt",
            truncation=True,
            max_length=512,
        )

        output_ids = _summary_model.generate(
            inputs["input_ids"],
            max_length=60,
            min_length=15,
            num_beams=4,
            early_stopping=True,
        )
    except Exception:
        return _fallback_summary(text)

    summary = _tokenizer.decode(output_ids[0], skip_special_tokens=True).strip()
    return summary or _fallback_summary(text)
