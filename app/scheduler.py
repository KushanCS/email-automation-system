from apscheduler.schedulers.background import BackgroundScheduler

from app.database import SessionLocal
from app.gmail_service import fetch_latest_emails
from app.schemas import EmailRequest
from app.services import process_email

_scheduler = None


def sync_gmail_job():
    db = SessionLocal()

    try:
        emails = fetch_latest_emails(max_results=5)

        for email_data in emails:
            process_email(email=EmailRequest(**email_data), db=db)
    finally:
        db.close()


def start_scheduler():
    global _scheduler

    if _scheduler and _scheduler.running:
        return _scheduler

    _scheduler = BackgroundScheduler()
    _scheduler.add_job(
        sync_gmail_job,
        "interval",
        minutes=1,
        id="gmail_sync",
        replace_existing=True,
    )
    _scheduler.start()

    print("Scheduler started...")
    return _scheduler
