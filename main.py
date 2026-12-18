"""Ammu - your personal AI assistant.

    py main.py              voice mode: say "Ammu, ..." to talk to her
    py main.py --text       type instead of talking
    py main.py briefing     morning briefing (spoken)
    py main.py ask "..."    one question, e.g. pros and cons of a decision
"""
import sys
import threading
import time

from ammu import briefing, memory
from ammu.brain import Brain
from ammu.config import WAKE_WORDS, USER_TITLE
from ammu.voice import speak


def show_action(name, args):
    print(f"  [doing: {name} {args if args else ''}]")


def reminder_watcher(stop):
    while not stop.is_set():
        for r in memory.pop_due_reminders():
            speak(f"Reminder, {USER_TITLE}: {r['text']}")
        stop.wait(20)


def strip_wake_word(heard):
    low = heard.lower()
    for w in WAKE_WORDS:
        i = low.find(w)
        if i != -1:
            return heard[i + len(w):].strip(" ,.!?")
    return None


def voice_loop(brain):
    from ammu.voice import Ears
    ears = Ears()
    speak(f"Ammu is online. Say my name when you need me, {USER_TITLE}.")
    while True:
        heard = ears.listen()
        if not heard:
            continue
        print(f"(heard: {heard})")
        command = strip_wake_word(heard)
        if command is None:
            continue
        if command == "":
            speak(f"Yes {USER_TITLE}?")
            command = ears.listen(timeout=6)
            if not command:
                continue
        # conversation mode: keep listening for follow-ups without the wake word
        while command:
            if command.lower() in ("stop", "goodbye", "go to sleep", "that's all", "thats all"):
                speak(f"Okay {USER_TITLE}. I'm here if you need me.")
                break
            speak(brain.ask(command, on_action=show_action))
            command = ears.listen(timeout=5)
            if command:
                print(f"(heard: {command})")


def text_loop(brain):
    print(f"Ammu (text mode). Type 'exit' to quit, 'reset' to start a fresh conversation.\n")
    while True:
        try:
            text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if text.lower() in ("exit", "quit"):
            break
        if text.lower() == "reset":
            brain.reset()
            print("(fresh conversation)")
            continue
        if text:
            speak(brain.ask(text, on_action=show_action))


def main():
    args = sys.argv[1:]
    brain = Brain()
    if args and args[0] == "briefing":
        speak(briefing.run(brain))
        return
    if args and args[0] == "ask":
        speak(brain.ask(" ".join(args[1:]) or input("Question: "), on_action=show_action))
        return

    stop = threading.Event()
    threading.Thread(target=reminder_watcher, args=(stop,), daemon=True).start()
    try:
        if "--text" in args:
            text_loop(brain)
        else:
            try:
                voice_loop(brain)
            except (ImportError, OSError) as e:
                print(f"Voice mode isn't available ({e}). Switching to text mode.")
                text_loop(brain)
    except KeyboardInterrupt:
        pass
    finally:
        stop.set()
        speak(f"Goodbye {USER_TITLE}.")
        time.sleep(0.2)


if __name__ == "__main__":
    main()
