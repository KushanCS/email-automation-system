import re

from app.ai_service import generate_summary
from app.utils import mask_sensitive_data, clean_email_text
from app.models import Email
from app.telegram_service import send_telegram_message


spam_keywords = ["discount", "offer", "buy now", "shop"]
important_keywords = ["otp", "interview", "payment", "invoice", "meeting", "verify"]


def prepare_email_text(email):
    return (email.sender + " " + email.subject + " " + email.body).lower()


def is_spam(email):
    text = prepare_email_text(email)
    return any(word in text for word in spam_keywords)


def is_important(email):
    text = prepare_email_text(email)
    return any(word in text for word in important_keywords)


def summarize_email(email):
    # Step 1: clean text
    cleaned = clean_email_text(email.body)

    # Step 2: mask sensitive data
    safe_text = mask_sensitive_data(cleaned)

    # Step 3: combine subject + body
    combined_text = f"Subject: {email.subject}\n\nBody: {safe_text}"

    # Step 4: AI summarization
    summary = generate_summary(combined_text)

    return summary


def process_email(email, db):
    email_type = detect_email_type(email)

    if email_type == "spam":
        status = "spam"
        summary = None
    elif email_type in ["otp", "verification", "finance", "job"]:
        status = "important"
        summary = summarize_email(email)
    else:
        status = "normal"
        summary = None


    # SAVE TO DATABASE
    db_email = Email(
        sender=email.sender,
        subject=email.subject,
        body=email.body,
        status=status,
        summary=summary,
        type=email_type
    )

    db.add(db_email)
    db.commit()
    db.refresh(db_email)

    if status == "important":
        message = f"""
📩 New Important Email

Type: {email_type}
From: {email.sender}
Subject: {email.subject}

Summary:
{summary}
"""
        send_telegram_message(message)

    return {
        "status": status,
        "summary": summary
    }

def get_filtered_emails(db, status=None, sender=None):
    query = db.query(Email)

    if status:
        query = query.filter(Email.status == status)

    if sender:
        query = query.filter(Email.sender == sender)

    emails = query.all()

    result = []
    for email in emails:
        result.append({
            "id": email.id,
            "sender": email.sender,
            "subject": email.subject,
            "status": email.status,
            "type": email.type,
            "summary": email.summary
        })

    return result

def detect_email_type(email):
    text = (email.subject + " " + email.body).lower()

    # OTP detection (numbers like 4–8 digits)
    if re.search(r"\b\d{4,8}\b", text):
        return "otp"

    # Verification emails
    if "verify" in text or "verification" in text:
        return "verification"

    # Finance / bank
    if "payment" in text or "invoice" in text or "bank" in text:
        return "finance"

    # Job / interview
    if "interview" in text or "job" in text:
        return "job"

    # Spam
    if "offer" in text or "discount" in text:
        return "spam"

    return "normal"