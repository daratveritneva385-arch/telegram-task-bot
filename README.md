# Telegram Task Bot

This is a personal productivity Telegram bot built with Python and the `telebot` library. It helps manage daily tasks, track habits, and set reminders.

## 🚀 Features:
- **Tasks:** Add, view, delete, and mark tasks as done (✅).
- **Reminders:** Set time-based reminders using background threads (`threading`).
- **Habit Tracker:** Add habits, delete them, and get automatic evening check-ins with streak counting.
- **Statistics:** View a summary of completed tasks and habit streaks.
- **Commands:** Quick access via `/add`, `/list`, `/stats`.

## 🛠 Technologies Used:
- Python
- `pyTelegramBotAPI` (telebot)
- File handling (`.txt` files)
- Date & Time (`datetime`)
- Multithreading (`threading`)

## ⚙️ How to run:
1. Install the required library: `pip install pyTelegramBotAPI`
2. Create a `config.py` file and add your bot token: `TOKEN = "your_token_here"`
3. Create a `.gitignore` file and add `config.py` to it (to keep your token safe).
4. Run the script: `python bot.py`
