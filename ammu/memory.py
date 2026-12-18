"""Tasks, reminders and notes, stored as small files in the data/ folder."""
import json
import datetime as dt
import uuid

from .config import TASKS_FILE, REMINDERS_FILE, NOTES_FILE


def _load(path):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return []


def _save(path, items):
    path.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")


# ---- tasks -------------------------------------------------------------
def add_task(title, priority="medium", due=None):
    tasks = _load(TASKS_FILE)
    task = {"id": uuid.uuid4().hex[:6], "title": title, "priority": priority,
            "due": due, "done": False, "created": dt.datetime.now().isoformat(timespec="minutes")}
    tasks.append(task)
    _save(TASKS_FILE, tasks)
    return task


def list_tasks(include_done=False):
    return [t for t in _load(TASKS_FILE) if include_done or not t["done"]]


def complete_task(task_id_or_title):
    tasks = _load(TASKS_FILE)
    key = task_id_or_title.lower()
    for t in tasks:
        if not t["done"] and (t["id"] == key or key in t["title"].lower()):
            t["done"] = True
            _save(TASKS_FILE, tasks)
            return t
    return None


# ---- reminders ---------------------------------------------------------
def add_reminder(text, when_iso):
    when = dt.datetime.fromisoformat(when_iso)
    reminders = _load(REMINDERS_FILE)
    r = {"id": uuid.uuid4().hex[:6], "text": text, "when": when.isoformat(timespec="minutes"), "fired": False}
    reminders.append(r)
    _save(REMINDERS_FILE, reminders)
    return r


def list_reminders():
    return [r for r in _load(REMINDERS_FILE) if not r["fired"]]


def pop_due_reminders(now=None):
    now = now or dt.datetime.now()
    reminders = _load(REMINDERS_FILE)
    due = [r for r in reminders if not r["fired"] and dt.datetime.fromisoformat(r["when"]) <= now]
    for r in due:
        r["fired"] = True
    if due:
        _save(REMINDERS_FILE, reminders)
    return due


# ---- notes -------------------------------------------------------------
def add_note(text):
    stamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    with NOTES_FILE.open("a", encoding="utf-8") as f:
        f.write(f"- [{stamp}] {text}\n")


def read_notes(last_n=30):
    if not NOTES_FILE.exists():
        return ""
    return "".join(NOTES_FILE.read_text(encoding="utf-8").splitlines(keepends=True)[-last_n:])
