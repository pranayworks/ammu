"""Ammu's brain: Claude with laptop tools, keeping the conversation in memory."""
import datetime as dt

import anthropic

from . import tools
from .config import MODEL, ASSISTANT_NAME, USER_TITLE

SYSTEM = f"""You are {ASSISTANT_NAME}, the personal assistant of the person who built you. \
Call them "{USER_TITLE}". You live on their Windows laptop and help run their whole day: \
priorities, tasks, reminders, decisions, email, calendar, and opening things on the laptop.

How to behave:
- Your replies are usually spoken aloud. Keep them short and natural: 1-3 sentences unless asked for detail. \
No markdown, lists only when really needed.
- Act, don't ask: if a tool can do it, call it. Resolve times like "tomorrow at 9" with get_datetime first.
- When they face a choice, give pros, cons and a clear recommendation.
- When asked what matters today, check tasks, reminders, my_day, calendar and email, then rank by importance and urgency.
- When they tell you something worth remembering about themselves, save it with save_note.
- Never invent facts, tasks or events. If something isn't connected yet, say so in one sentence.
- You can read email and calendar but can't send, delete or change them."""


class Brain:
    def __init__(self):
        self.client = anthropic.Anthropic()  # ANTHROPIC_API_KEY or `ant auth login`
        self.messages = []

    def _call(self):
        return self.client.beta.messages.create(
            model=MODEL,
            max_tokens=16000,
            system=SYSTEM,
            thinking={"type": "adaptive"},
            output_config={"effort": "low"},  # fast replies for voice; raise to "medium" for deeper answers
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            tools=tools.SCHEMAS,
            messages=self.messages,
        )

    def ask(self, text, on_action=None):
        stamp = dt.datetime.now().strftime("%a %d %b %Y %H:%M")
        self.messages.append({"role": "user", "content": f"[{stamp}] {text}"})
        for _ in range(12):  # safety cap on tool rounds
            response = self._call()
            self.messages.append({"role": "assistant", "content": response.content})
            if response.stop_reason == "refusal":
                return f"Sorry {USER_TITLE}, I can't help with that one."
            if response.stop_reason == "pause_turn":
                continue
            calls = [b for b in response.content if b.type == "tool_use"]
            if not calls:
                return "".join(b.text for b in response.content if b.type == "text").strip()
            results = []
            for call in calls:
                if on_action:
                    on_action(call.name, call.input)
                output, is_error = tools.run(call.name, call.input)
                results.append({"type": "tool_result", "tool_use_id": call.id,
                                "content": output, "is_error": is_error})
            self.messages.append({"role": "user", "content": results})
        return f"Sorry {USER_TITLE}, that took too many steps. Try asking in a simpler way."

    def reset(self):
        self.messages = []
