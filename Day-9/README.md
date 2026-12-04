# Agentic AI — Day 9: Capstone — Telegram Bot, Google Sheets & Gmail

## 🎯 Goal of the Day
Ship the Sweet Crumbs assistant as a real product: customers reach
the Day 8 team on Telegram, orders are saved to Google Sheets, and
the owner gets an email for every new order.

## 📚 What We Learned Today
- Putting an agent team behind a Telegram bot (`bot.py` replaces `app.py`)
- Async handlers: running sync LangGraph code with `asyncio.to_thread`
- Owner approval with inline Telegram buttons (Approve / Decline)
- Anti-spoofing: only `ADMIN_CHAT_ID` can approve an order
- Headless Google Sheets with a service account, CSV as fallback
- Gmail notifications using SMTP and an app password

## 🛠️ What We Built
- `bot.py` — Telegram entry point: `/start`, customer messages,
  and the owner's approval buttons
- `tools.py` — Day 8 helpers plus `get_sheet()` (Sheets first, CSV
  fallback) and `send_email()` (Gmail SMTP)
- `agents.py` — the Day 8 team; `operations` now also emails the
  owner (`OWNER_EMAIL`) after saving an order
- `team.py` — the supervisor team, unchanged from Day 8
- `agenticai_day9.py` — the full capstone in one file for Colab /
  terminal, with the same Sheets + Gmail behaviour

## 💻 Tech Stack Used
| Tool | Use |
|---|---|
| Python | Main language |
| LangChain + Groq (`openai/gpt-oss-20b`) | Worker + supervisor LLMs |
| LangGraph | Team graph, `interrupt` / `Command` |
| python-telegram-bot | Telegram bot, inline buttons |
| gspread | Google Sheets order storage |
| smtplib (stdlib) | Gmail notifications |
| Pydantic | `Order` and `NextStep` structured output |

## 🔑 Key Concepts Explained
- **bot.py replaces app.py:** the team does not change — only the
  front door changes, from terminal input to Telegram messages.
- **asyncio.to_thread:** Telegram handlers are async and LangGraph
  `invoke` is sync. Calling it directly would block the bot for
  every customer, so each invoke runs in a separate thread.
- **Inline buttons + thread_id:** the approval message carries
  `approve:<thread_id>` / `decline:<thread_id>`, so the bot knows
  exactly which paused order to resume.
- **Anti-spoofing:** anyone can press a button, so the handler first
  checks `query.from_user.id == ADMIN_CHAT_ID`. Everyone else gets
  "You are not authorised to approve orders."
- **Adapters:** Sheets and Gmail are just adapters around the same
  team. If Sheets fails, the order still lands in the CSV; if email
  fails, it is logged — the customer never sees an error.

## 🚀 How to Run the Project
```bash
python -m venv .venv
pip install -r requirements.txt
# copy .env.example to .env and fill every value
# share your Google Sheet with the service-account email
python bot.py
# open your bot in Telegram and send /start
# Colab / single-file version:
python agenticai_day9.py
```

## 📁 Project Files
| File | What it does |
|---|---|
| `agenticai_day9.py` | Full capstone in one file (Colab friendly) |
| `agenticAI_Day9.ipynb` | Same capstone as a notebook |
| `bot.py` | Telegram entry point |
| `tools.py` / `agents.py` / `team.py` | Modular team + Sheets/Gmail adapters |
| `requirements.txt` | Python packages |
| `.env.example` / `.gitignore` | Secrets template / git protection |
| `README.md` | This guide |

## ✅ Outcome of Day 9
Sweet Crumbs is now a complete One Person Company assistant:
customers chat on Telegram, the supervisor team answers and takes
orders, the owner approves from Telegram, orders land in Google
Sheets, and a confirmation email goes to the owner — the full
Day 1 to Day 9 journey in one product.

## 📌 Roadmap
- Day 1: Getting Started with Agentic AI
- Day 2: Prompt Engineering & LLM Parameters
- Day 3: Adding Memory to the Agent
- Day 4: Tools & Structured Output
- Day 5: Memory (Threads) & RAG with ChromaDB
- Day 6: Final Project — Multi-Agent Business Assistant
- Day 7: VS Code Project & Owner Approval
- Day 8: Multi-Agent Team with Supervisor & Logging
- Day 9: Capstone — Telegram Bot, Google Sheets & Gmail
