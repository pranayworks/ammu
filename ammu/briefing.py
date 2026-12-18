"""Morning briefing: priorities for today, what can wait, pros and cons of open decisions."""
import datetime as dt

from .config import BRIEFINGS

PROMPT = """Give me my morning briefing for today. Use your tools to read my_day, my tasks, reminders, \
notes, calendar and unread email (skip any that aren't connected). Then tell me:
1. A one-line greeting.
2. The 3 most important things today, in order, each with why it matters.
3. What can wait or be dropped today.
4. For any decision I'm weighing: pros, cons and your recommendation.
5. One thing I might forget.
Keep it short enough to read aloud in about a minute."""


def run(brain):
    text = brain.ask(PROMPT)
    BRIEFINGS.mkdir(parents=True, exist_ok=True)
    path = BRIEFINGS / f"{dt.datetime.now():%Y-%m-%d_%H%M}.md"
    path.write_text(text, encoding="utf-8")
    return text
