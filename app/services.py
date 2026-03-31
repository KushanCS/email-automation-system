import re

from sqlalchemy.exc import IntegrityError

from app.ai_service import classify_email_ai, generate_summary
from app.models import Email
from app.telegram_service import send_telegram_message
from app.utils import clean_email_text, mask_sensitive_data

IMPORTANT_TYPES = {"otp", "verification", "finance", "job"}
SPAM_KEYWORDS = ("discount", "offer", "buy now", "shop", "sale", "unsubscribe")
NORMAL_NOTIFICATION_KEYWORDS = (
    "mentioned you",
    "discord",
    "notification",
    "tagged you",
    "commented",
)
OTP_PATTERNS = (
    r"(otp|one[- ]time password|verification code|security code|passcode|login code|auth(?:entication)? code)[^\d]{0,20}\b\d{4,8}\b",
)
KEYWORD_TYPES = {
    "verification": (
        "verify your account",
        "verification link",
        "confirm your email",
        "activate your account",
    ),
    "finance": (
        "payment",
        "invoice",
        "bank",
        "transaction",
        "credited",
        "debited",
        "statement",
        "refund",
    ),
    "job": ("interview", "job", "application", "recruiter", "hiring"),
}


def _build_classification_text(email) -> str:
    subject = getattr(email, "subject", "") or ""
    body = getattr(email, "body", "") or ""
    return clean_email_text(f"{subject}\n{body}").lower()


def detect_email_type(email) -> str:
    cleaned_text = _build_classification_text(email)

    if not cleaned_text:
        return "normal"

    if any(word in cleaned_text for word in SPAM_KEYWORDS):
        return "spam"

    if any(word in cleaned_text for word in NORMAL_NOTIFICATION_KEYWORDS):
        return "normal"

    if any(re.search(pattern, cleaned_text) for pattern in OTP_PATTERNS):
        return "otp"

    for email_type, keywords in KEYWORD_TYPES.items():
        if any(keyword in cleaned_text for keyword in keywords):
            return email_type

    return classify_email_ai(cleaned_text)


def get_filtered_emails(db, status=None, sender=None):
    query = db.query(Email)

    if status:
        query = query.filter(Email.status == status)

    if sender:
        query = query.filter(Email.sender == sender)

    emails = query.order_by(Email.id.desc()).all()

    return [
        {
            "id": email.id,
            "gmail_id": email.gmail_id,
            "sender": email.sender,
            "subject": email.subject,
            "status": email.status,
            "type": email.type,
            "summary": email.summary,
        }
        for email in emails
    ]


def summarize_email(email):
    cleaned_body = clean_email_text(getattr(email, "body", ""))
    safe_text = mask_sensitive_data(cleaned_body)
    combined_text = f"Subject: {getattr(email, 'subject', '')}\n\nBody: {safe_text}"
    return generate_summary(combined_text)


def _build_telegram_message(email, summary: str) -> str:
    return (
        "New email\n\n"
        f"From: {email.sender}\n"
        f"Subject: {email.subject}\n\n"
        "Summary:\n"
        f"{summary}"
    )


def process_email(email, db):
    gmail_id = getattr(email, "gmail_id", None)

    if gmail_id:
        existing = db.query(Email).filter(Email.gmail_id == gmail_id).first()
        if existing:
            print("Duplicate email skipped:", email.subject)
            return {
                "status": "duplicate",
                "summary": existing.summary,
                "type": existing.type,
            }

    email_type = detect_email_type(email)

    if email_type == "spam":
        status = "spam"
        summary = None
    elif email_type in IMPORTANT_TYPES:
        status = "important"
        summary = summarize_email(email)
    else:
        status = "normal"
        summary = None

    db_email = Email(
        gmail_id=gmail_id,
        sender=email.sender,
        subject=email.subject,
        body=email.body,
        status=status,
        summary=summary,
        type=email_type,
    )

    try:
        db.add(db_email)
        db.commit()
        db.refresh(db_email)
    except IntegrityError:
        db.rollback()
        existing = db.query(Email).filter(Email.gmail_id == gmail_id).first()
        return {
            "status": "duplicate",
            "summary": existing.summary if existing else None,
            "type": existing.type if existing else email_type,
        }

    if status == "important" and summary:
        send_telegram_message(_build_telegram_message(email, summary))

    return {
        "status": status,
        "summary": summary,
        "type": email_type,
    }
