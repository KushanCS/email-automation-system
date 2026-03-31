Email Automation System 

An AI-powered backend system that automatically reads Gmail emails, classifies them, summarizes important content, and sends notifications via Telegram.

⸻

Features
	•	Gmail Integration
Connects securely using Google OAuth and fetches emails using Gmail API.
	•	Email Cleaning & Processing
Converts HTML emails into clean readable text and masks sensitive data (OTP, links).
	•	AI Summarization
Uses Transformer models (T5) to generate concise summaries of emails.
	•	Smart Classification
Detects email types such as:
	•	OTP
	•	Verification
	•	Finance
	•	Job
	•	Spam
	•	Normal
	•	Telegram Notifications


Automatically fetches and processes emails at regular intervals.
	•	Duplicate Prevention
Uses Gmail message ID to avoid processing the same email multiple times.

⸻

Tech Stack
	•	Backend: FastAPI
	•	Database: SQLite
	•	AI Models: Hugging Face Transformers (T5)
	•	Scheduler: APScheduler
	•	Messaging: Telegram Bot API
	•	Email API: Gmail API (OAuth 2.0)

⸻

Project Structure

email_automation/
│
├── app/
│   ├── main.py               # FastAPI app entry point
│   ├── gmail_service.py     # Gmail API integration
│   ├── services.py          # Core logic (processing, classification)
│   ├── ai_service.py        # AI summarization & classification
│   ├── telegram_service.py  # Telegram bot integration
│   ├── scheduler.py         # Background job scheduler
│   ├── models.py            # Database models
│   ├── schemas.py           # Pydantic schemas
│   ├── database.py          # DB connection
│   └── utils.py             # Cleaning, masking utilities
│
├── .env                     # Environment variables (NOT committed)
├── credentials.json         # Gmail OAuth credentials (NOT committed)
├── token.json               # Gmail access token (NOT committed)
└── README.md


⸻

⚙️ Setup Instructions

1. Clone repository

git clone https://github.com/KushanCS/email-automation-system.git
cd email-automation-system


⸻

2. Create virtual environment

python3 -m venv .venv
source .venv/bin/activate


⸻

3. Install dependencies

python -m pip install -r requirements.txt


⸻

4. Configure environment variables

Create .env file:

TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id


⸻

5. Add Gmail credentials
	•	Download credentials.json from Google Cloud Console
	•	Place it in the project root

⸻

6. Run the application

python -m uvicorn app.main:app --reload


To build a scalable SaaS platform that helps users quickly understand important emails without manually checking their inbox.

⸻

Author

Kushan S. Chamikara
Sri Lanka Institute of Information Technology (SLIIT)
