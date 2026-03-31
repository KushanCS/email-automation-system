from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session


from app.database import SessionLocal, engine, Base
from app.schemas import EmailRequest, EmailResponse
from app.services import process_email, get_filtered_emails
from app.gmail_service import fetch_latest_emails
from app.scheduler import start_scheduler


app = FastAPI()

@app.on_event("startup")
def start_background_tasks():
    start_scheduler()

Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def root():
    return {"message": "API is running"}


@app.post("/process-email", response_model=EmailResponse)
def process_email_api(email: EmailRequest, db: Session = Depends(get_db)):
    return process_email(email, db)


@app.get("/emails")
def get_emails(
    status: str = None,
    sender: str = None,
    db: Session = Depends(get_db)
):
    return get_filtered_emails(db, status=status, sender=sender)


@app.get("/sync-gmail")
def sync_gmail(db: Session = Depends(get_db)):
    gmail_emails = fetch_latest_emails(max_results=5)

    synced_results = []

    for email_data in gmail_emails:
        email_request = EmailRequest(**email_data)
        result = process_email(email_request, db)

        synced_results.append({
            "sender": email_request.sender,
            "subject": email_request.subject,
            "status": result["status"]
        })

    return {
        "message": "Gmail sync completed",
        "synced_count": len(synced_results),
        "results": synced_results
    }
