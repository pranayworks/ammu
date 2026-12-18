from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

MY_DAY = ROOT / "my_day.md"
TASKS_FILE = DATA / "tasks.json"
REMINDERS_FILE = DATA / "reminders.json"
NOTES_FILE = DATA / "notes.md"
BRIEFINGS = DATA / "briefings"
GOOGLE_CREDENTIALS = ROOT / "credentials.json"   # downloaded from Google Cloud (see README)
GOOGLE_TOKEN = DATA / "google_token.json"

MODEL = "claude-opus-5-5"
ASSISTANT_NAME = "Ammu"
WAKE_WORDS = ("ammu", "amu", "jarvis")
USER_TITLE = "boss"
