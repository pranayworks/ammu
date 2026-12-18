"""Things Ammu can do on your laptop. Each tool = a schema Claude sees + a Python function."""
import datetime as dt
import json
import os
import re
import subprocess
import sys
import urllib.parse
import webbrowser

from . import memory, google_services
from .config import MY_DAY

# Friendly names -> what Windows should launch.
APPS = {
    "notepad": "notepad", "calculator": "calc", "paint": "mspaint",
    "file explorer": "explorer", "explorer": "explorer", "files": "explorer",
    "settings": "ms-settings:", "command prompt": "cmd", "terminal": "wt",
    "task manager": "taskmgr", "chrome": "chrome", "edge": "msedge",
    "vs code": "code", "vscode": "code", "word": "winword", "excel": "excel",
    "powerpoint": "powerpnt", "spotify": "spotify:", "whatsapp": "whatsapp:",
    "camera": "microsoft.windows.camera:", "calendar": "outlookcal:",
    "mail": "outlookmail:", "store": "ms-windows-store:", "photos": "ms-photos:",
}


def _start(target):
    if sys.platform == "win32":
        os.startfile(target)  # opens apps, URLs and protocol links like ms-settings:
    else:
        subprocess.Popen(["xdg-open", target])


# ---- implementations ---------------------------------------------------
def open_website(url):
    if not re.match(r"^https?://", url):
        url = "https://" + url
    webbrowser.open(url)
    return f"Opened {url}"


def search_web(query):
    webbrowser.open("https://www.google.com/search?q=" + urllib.parse.quote_plus(query))
    return f"Searched Google for: {query}"


def play_youtube(query):
    webbrowser.open("https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(query))
    return f"Opened YouTube results for: {query}"


def open_app(name):
    key = name.lower().strip()
    target = APPS.get(key)
    if target is None:
        if not re.fullmatch(r"[\w .\-]{1,40}", key):
            return f"Refused: '{name}' doesn't look like an app name."
        target = key
    try:
        _start(target)
        return f"Opened {name}"
    except OSError as e:
        return f"Couldn't open {name}: {e}. Known apps: {', '.join(sorted(APPS))}"


def get_datetime():
    return dt.datetime.now().strftime("%A, %d %B %Y, %I:%M %p")


def system_status():
    try:
        import psutil
    except ImportError:
        return "psutil not installed"
    info = {"cpu_percent": psutil.cpu_percent(interval=0.5),
            "memory_percent": psutil.virtual_memory().percent}
    bat = psutil.sensors_battery()
    if bat:
        info["battery_percent"] = bat.percent
        info["charging"] = bat.power_plugged
    return json.dumps(info)


def read_my_day():
    return MY_DAY.read_text(encoding="utf-8") if MY_DAY.exists() else "(my_day.md is empty)"


def add_task(title, priority="medium", due=""):
    return json.dumps(memory.add_task(title, priority, due or None))


def list_tasks():
    return json.dumps(memory.list_tasks()) or "[]"


def complete_task(task):
    t = memory.complete_task(task)
    return f"Marked done: {t['title']}" if t else f"No open task matched '{task}'"


def set_reminder(text, when):
    try:
        r = memory.add_reminder(text, when)
    except ValueError:
        return "Bad time format. Use ISO like 2026-12-19T09:30"
    return f"Reminder set for {r['when']}: {text}"


def list_reminders():
    return json.dumps(memory.list_reminders())


def save_note(text):
    memory.add_note(text)
    return "Saved."


def read_notes():
    return memory.read_notes() or "(no notes yet)"


def check_email(max_results=10):
    if not google_services.is_configured():
        return "Gmail isn't connected yet. See 'Connect Gmail and Calendar' in the README."
    return json.dumps(google_services.unread_emails(max_results), ensure_ascii=False)


def check_calendar(days=1):
    if not google_services.is_configured():
        return "Google Calendar isn't connected yet. See 'Connect Gmail and Calendar' in the README."
    return json.dumps(google_services.upcoming_events(days), ensure_ascii=False)


# ---- schemas -----------------------------------------------------------
def _tool(name, description, props=None, required=None):
    return {"name": name, "description": description, "strict": True,
            "input_schema": {"type": "object", "properties": props or {},
                             "required": required or [], "additionalProperties": False}}


S = {"type": "string"}
SCHEMAS = [
    _tool("open_website", "Open a website in the browser.", {"url": S}, ["url"]),
    _tool("search_web", "Search Google in the browser.", {"query": S}, ["query"]),
    _tool("play_youtube", "Open YouTube search results for a song, video or topic.", {"query": S}, ["query"]),
    _tool("open_app", "Open an app on the laptop, e.g. notepad, calculator, chrome, vs code, settings, spotify, whatsapp.",
          {"name": S}, ["name"]),
    _tool("get_datetime", "Get the current local date and time."),
    _tool("system_status", "Get battery, CPU and memory usage of the laptop."),
    _tool("read_my_day", "Read the user's my_day.md: their plans, goals, decisions and things to remember."),
    _tool("add_task", "Add a task to the user's to-do list.",
          {"title": S, "priority": {"type": "string", "enum": ["high", "medium", "low"]},
           "due": {"type": "string", "description": "Due date YYYY-MM-DD, or empty string if none"}},
          ["title", "priority", "due"]),
    _tool("list_tasks", "List the user's open tasks."),
    _tool("complete_task", "Mark a task done, by id or part of its title.", {"task": S}, ["task"]),
    _tool("set_reminder", "Set a reminder. Ammu will say it out loud at that time while running.",
          {"text": S, "when": {"type": "string", "description": "Local time, ISO format YYYY-MM-DDTHH:MM"}},
          ["text", "when"]),
    _tool("list_reminders", "List upcoming reminders."),
    _tool("save_note", "Save something the user wants remembered (a fact, idea, preference).", {"text": S}, ["text"]),
    _tool("read_notes", "Read the user's saved notes and things Ammu was asked to remember."),
    _tool("check_email", "Read the user's unread Gmail inbox (sender, subject, snippet). Read-only.",
          {"max_results": {"type": "integer"}}, ["max_results"]),
    _tool("check_calendar", "Read upcoming Google Calendar events. Read-only.",
          {"days": {"type": "integer"}}, ["days"]),
]

FUNCS = {
    "open_website": open_website, "search_web": search_web, "play_youtube": play_youtube,
    "open_app": open_app, "get_datetime": get_datetime, "system_status": system_status,
    "read_my_day": read_my_day, "add_task": add_task, "list_tasks": list_tasks,
    "complete_task": complete_task, "set_reminder": set_reminder, "list_reminders": list_reminders,
    "save_note": save_note, "read_notes": read_notes, "check_email": check_email,
    "check_calendar": check_calendar,
}


def run(name, args):
    fn = FUNCS.get(name)
    if fn is None:
        return f"Unknown tool {name}", True
    try:
        return str(fn(**args)), False
    except Exception as e:  # report the failure back to Claude instead of crashing
        return f"{type(e).__name__}: {e}", True
