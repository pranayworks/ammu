# Ammu, your personal AI assistant

Ammu lives on your Windows laptop. Say **"Ammu, ..."** and she:

- **Runs your day:** a morning briefing with your top 3 priorities, what can wait,
  and the pros and cons of decisions you're weighing.
- **Manages tasks and reminders:** "Ammu, remind me to call mom at 7",
  "add finish the assignment, high priority", "what's left today?"
- **Controls your laptop:** "open YouTube and play lofi", "open VS Code",
  "search for cheap flights to Goa", "how's my battery?"
- **Remembers you:** "remember that I prefer mornings for studying."
- **Reads Gmail and Google Calendar** once connected (read-only, it never sends or deletes).
- **Answers anything and helps you decide:** "should I buy the laptop now or wait?"

Her brain is Claude (`claude-opus-5-5`). Everything she stores, like tasks, reminders, notes and
briefings, stays in the `data/` folder on your laptop.

## Setup (about 15 minutes)

1. **Install Python 3.10+** from https://www.python.org/downloads/ and tick
   **"Add Python to PATH"**.
2. **Download this repo** (green Code button, then Download ZIP) and unzip it to, for example,
   `Documents\ammu`. Or run `git clone https://github.com/pranayworks/ammu`.
3. **Connect Claude.** In Command Prompt, run `ant auth login` and sign in with a Claude Console account.
   Or create an API key at https://platform.claude.com, then run `setx ANTHROPIC_API_KEY "your-key"`
   and reopen Command Prompt. It's pay-as-you-go, and normal daily use costs a few cents.
4. **Double-click `setup_windows.bat`.** It installs everything, schedules the 8 AM briefing,
   and makes Ammu start when you log in.
5. **Write your life into `my_day.md`:** goals, plans, decisions you're weighing.
6. **Double-click `start_ammu.bat`** and say "Ammu, what should I focus on today?"

## Ways to run

| Command | What it does |
|---|---|
| `py main.py` | Voice mode. Say "Ammu" and then your request. Say "stop" to end a conversation |
| `py main.py --text` | Type instead of talking |
| `py main.py briefing` | Morning briefing now |
| `py main.py ask "laptop now or later?"` | One question, with pros, cons and a recommendation |

## Connect Gmail and Calendar (optional)

1. Go to https://console.cloud.google.com, create a project, and enable the
   **Gmail API** and **Google Calendar API**.
2. Under **APIs & Services > OAuth consent screen**, choose External and add yourself as a test user.
3. Under **Credentials**, create an **OAuth client ID** of type **Desktop app**. Download the JSON,
   rename it `credentials.json` and put it in the ammu folder.
4. Ask Ammu "any new emails?". Your browser opens once to sign in, and after that she just works.

`credentials.json` and `data/` are listed in `.gitignore`, so they're never uploaded to GitHub.

## Troubleshooting

- **"pyaudio" fails to install:** run `py -m pip install pipwin` and then `py -m pipwin install pyaudio`.
  Until then, use `--text` mode.
- **She doesn't hear you:** check Windows Settings > Privacy > Microphone, and speak after
  "Calibrating microphone" finishes.
- **Speech recognition** uses Google's free online service, so voice mode needs internet.

## How it's built

```
main.py              voice / text / briefing / ask modes, reminder announcer
ammu/brain.py        Claude + tool loop + conversation memory
ammu/tools.py        everything Ammu can do (open apps, tasks, reminders, email...)
ammu/voice.py        speaking (offline Windows voices) and listening
ammu/memory.py       tasks, reminders, notes in data/
ammu/google_services.py  read-only Gmail and Calendar
ammu/briefing.py     morning briefing
```

To teach Ammu something new, add a function and its schema in `ammu/tools.py`.

## Roadmap

- [x] Daily briefing with priorities, pros and cons
- [x] Voice control and laptop actions
- [x] Tasks, reminders, personal notes
- [x] Gmail and Calendar (read-only)
- [ ] Desktop dashboard (Iron Man style screen like the reels)
- [ ] Phone call / WhatsApp alerts when you're away from the laptop
- [ ] Drafting email replies for you to approve
