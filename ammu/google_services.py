"""Optional read-only access to Gmail and Google Calendar.

Works only after you put credentials.json in the ammu folder (see README).
Ammu can READ mail and events. It never sends, deletes or changes anything.
"""
import datetime as dt

from .config import GOOGLE_CREDENTIALS, GOOGLE_TOKEN

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/calendar.readonly",
]


def is_configured():
    return GOOGLE_CREDENTIALS.exists()


def _creds():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    creds = None
    if GOOGLE_TOKEN.exists():
        creds = Credentials.from_authorized_user_file(str(GOOGLE_TOKEN), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(GOOGLE_CREDENTIALS), SCOPES)
            creds = flow.run_local_server(port=0)  # opens your browser once to sign in
        GOOGLE_TOKEN.write_text(creds.to_json(), encoding="utf-8")
    return creds


def unread_emails(max_results=10):
    from googleapiclient.discovery import build

    svc = build("gmail", "v1", credentials=_creds())
    res = svc.users().messages().list(userId="me", q="is:unread in:inbox", maxResults=max_results).execute()
    out = []
    for m in res.get("messages", []):
        msg = svc.users().messages().get(userId="me", id=m["id"], format="metadata",
                                         metadataHeaders=["From", "Subject", "Date"]).execute()
        headers = {h["name"]: h["value"] for h in msg["payload"]["headers"]}
        out.append({"from": headers.get("From", ""), "subject": headers.get("Subject", ""),
                    "date": headers.get("Date", ""), "snippet": msg.get("snippet", "")})
    return out


def upcoming_events(days=1):
    from googleapiclient.discovery import build

    svc = build("calendar", "v3", credentials=_creds())
    now = dt.datetime.now(dt.timezone.utc)
    res = svc.events().list(calendarId="primary", timeMin=now.isoformat(),
                            timeMax=(now + dt.timedelta(days=days)).isoformat(),
                            singleEvents=True, orderBy="startTime", maxResults=25).execute()
    return [{"summary": e.get("summary", "(no title)"),
             "start": e["start"].get("dateTime", e["start"].get("date")),
             "location": e.get("location", "")} for e in res.get("items", [])]
