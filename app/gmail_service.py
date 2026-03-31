import base64
from pathlib import Path

try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
except ImportError:  # pragma: no cover - depends on optional dependency
    Request = None
    Credentials = None
    InstalledAppFlow = None
    build = None

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
BASE_DIR = Path(__file__).resolve().parent.parent
TOKEN_PATH = BASE_DIR / "token.json"
CREDENTIALS_PATH = BASE_DIR / "credentials.json"


def get_gmail_service():
    if not all([Request, Credentials, InstalledAppFlow, build]):
        raise RuntimeError("Google API dependencies are not installed.")

    creds = None

    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CREDENTIALS_PATH.exists():
                raise FileNotFoundError(
                    f"Missing Gmail OAuth credentials file at {CREDENTIALS_PATH}"
                )

            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_PATH),
                SCOPES,
            )
            creds = flow.run_local_server(port=0)

        TOKEN_PATH.write_text(creds.to_json())

    return build("gmail", "v1", credentials=creds)


def decode_base64_data(data):
    if not data:
        return ""

    padded_data = data + "=" * (-len(data) % 4)

    try:
        return base64.urlsafe_b64decode(padded_data).decode("utf-8", errors="ignore")
    except Exception:
        return ""


def extract_body(payload):
    mime_type = payload.get("mimeType", "")
    body_data = payload.get("body", {}).get("data")

    if mime_type == "text/plain" and body_data:
        return decode_base64_data(body_data)

    html_fallback = ""

    for part in payload.get("parts", []):
        part_body = extract_body(part)
        if not part_body:
            continue

        if part.get("mimeType") == "text/plain":
            return part_body

        if not html_fallback:
            html_fallback = part_body

    if html_fallback:
        return html_fallback

    if body_data:
        return decode_base64_data(body_data)

    return ""


def _extract_header(headers, name):
    header_name = name.lower()
    for header in headers:
        if header.get("name", "").lower() == header_name:
            return header.get("value", "")
    return ""


def fetch_latest_emails(max_results=5):
    service = get_gmail_service()

    results = service.users().messages().list(
        userId="me",
        maxResults=max_results,
    ).execute()

    messages = results.get("messages", [])
    email_list = []

    for msg in messages:
        msg_data = service.users().messages().get(
            userId="me",
            id=msg["id"],
        ).execute()

        payload = msg_data.get("payload", {})
        headers = payload.get("headers", [])
        body = extract_body(payload) or msg_data.get("snippet", "")

        email_list.append(
            {
                "gmail_id": msg["id"],
                "sender": _extract_header(headers, "From"),
                "subject": _extract_header(headers, "Subject"),
                "body": body,
            }
        )

    return email_list
