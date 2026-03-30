from apscheduler.schedulers.background import BackgroundScheduler
from app.gmail_service import fetch_latest_emails
from app.services import process_email
from app.database import SessionLocal


def sync_gmail_job():
    print("JOB STARTED")

    db = SessionLocal()

    try:
        emails = fetch_latest_emails(max_results=5)
        print("📨 Emails fetched:", len(emails))

        for email_data in emails:
            print("Processing:", email_data["subject"])

            process_email(
                email=email_data_to_schema(email_data),
                db=db
            )

    finally:
        db.close()


# helper (important)
from app.schemas import EmailRequest

def email_data_to_schema(email_data):
    return EmailRequest(**email_data)


def start_scheduler():
    scheduler = BackgroundScheduler()

    # run every 1 minute
    scheduler.add_job(sync_gmail_job, "interval", minutes=1)

    scheduler.start()

    print("Scheduler started...")