"""Jarvis - your personal daily assistant (step 1: daily briefing).

Usage:
    python jarvis.py              # morning briefing from my_day.md, spoken out loud
    python jarvis.py ask "Should I take the evening class or the weekend one?"
    python jarvis.py --quiet      # briefing without speaking
"""
import sys
import datetime
from pathlib import Path

import anthropic

HERE = Path(__file__).resolve().parent
MY_DAY = HERE / "my_day.md"
BRIEFINGS = HERE / "briefings"
MODEL = "claude-opus-5-5"

SYSTEM = """You are Jarvis, the personal assistant of the person who built you. \
Address them as "boss". You help them run their day.
Be direct, warm and practical. Plain sentences, no jargon.
Keep it short enough to be read aloud in about one minute unless asked for more.
Never invent tasks, events or facts that are not in what they gave you."""

BRIEFING_PROMPT = """Today is {today}. Here is everything I wrote down about my life and my day:

<my_day>
{notes}
</my_day>

Give me my morning briefing:
1. A one-line greeting.
2. The 3 most important things for today, in order, each with one line on why it matters.
3. What can wait or be dropped today, and why.
4. For any decision I mentioned: the pros and the cons, then your recommendation.
5. One reminder about deadlines or anything I might forget.
"""


def ask_claude(prompt: str) -> str:
    client = anthropic.Anthropic()  # uses ANTHROPIC_API_KEY or `ant auth login`
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM,
        thinking={"type": "adaptive"},
        output_config={"effort": "medium"},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": prompt}],
    )
    if response.stop_reason == "refusal":
        return "Sorry boss, I couldn't answer that one."
    return "".join(b.text for b in response.content if b.type == "text").strip()


def speak(text: str) -> None:
    try:
        import pyttsx3
    except ImportError:
        print("(Install pyttsx3 to hear Jarvis speak: pip install pyttsx3)")
        return
    engine = pyttsx3.init()
    engine.setProperty("rate", 175)
    engine.say(text.replace("*", "").replace("#", ""))
    engine.runAndWait()


def save(text: str, kind: str) -> Path:
    BRIEFINGS.mkdir(exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M")
    path = BRIEFINGS / f"{stamp}_{kind}.md"
    path.write_text(text, encoding="utf-8")
    return path


def main() -> None:
    args = sys.argv[1:]
    quiet = "--quiet" in args
    args = [a for a in args if a != "--quiet"]

    if args and args[0] == "ask":
        question = " ".join(args[1:]).strip()
        if not question:
            question = input("What do you want to decide, boss? ")
        notes = MY_DAY.read_text(encoding="utf-8") if MY_DAY.exists() else ""
        prompt = (
            f"Background about my life:\n<my_day>\n{notes}\n</my_day>\n\n"
            f"My question: {question}\n\n"
            "Give me the pros, the cons, what matters most here, and your recommendation."
        )
        kind = "ask"
    else:
        if not MY_DAY.exists():
            sys.exit("my_day.md not found. Write your tasks and plans there first.")
        prompt = BRIEFING_PROMPT.format(
            today=datetime.date.today().strftime("%A, %d %B %Y"),
            notes=MY_DAY.read_text(encoding="utf-8"),
        )
        kind = "briefing"

    print("Jarvis is thinking...\n")
    answer = ask_claude(prompt)
    print(answer)
    print(f"\n(Saved to {save(answer, kind)})")
    if not quiet:
        speak(answer)


if __name__ == "__main__":
    main()
