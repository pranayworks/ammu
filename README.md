# Jarvis, step 1: daily briefing

Jarvis reads `my_day.md` every morning, tells you the 3 most important things
for today, what can wait, and the pros and cons of any decision you wrote down.
It prints the briefing, says it out loud, and saves a copy in `briefings/`.

## Setup on Windows (about 10 minutes)

1. **Install Python** from https://www.python.org/downloads/ and tick
   "Add Python to PATH" during setup.
2. **Put this `jarvis` folder** somewhere on your laptop, like `Documents\jarvis`.
3. **Give Jarvis its brain (Claude).** Make an account at
   https://platform.claude.com, then sign in once from a terminal with
   `ant auth login`, or create an API key there and run
   `setx ANTHROPIC_API_KEY "your-key"` in Command Prompt, then reopen it.
   This is pay-as-you-go: one briefing costs roughly a cent or two.
4. **Double-click `setup_windows.bat`.** It installs the packages and schedules
   the briefing for 8:00 AM every day.
5. **Edit `my_day.md`** with your real tasks, plans, decisions and goals.

## Using it

- `py jarvis.py` gives you the briefing now.
- `py jarvis.py ask "Should I buy the laptop now or wait?"` gives you pros, cons and a recommendation.
- `py jarvis.py --quiet` gives you the briefing without speaking it.

## Coming next

- Step 2: voice control ("Hey Jarvis, open YouTube").
- Step 3: Gmail and Google Calendar, so you don't have to type your day.
