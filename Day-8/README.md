# Agentic AI — Day 8: Multi-Agent Team with Supervisor & Logging

## 🎯 Goal of the Day
Turn the Sweet Crumbs agents into a team: a supervisor decides who
works next, every worker reports back to the supervisor, and the run
is protected by logging and a recursion limit.

## 📚 What We Learned Today
- The supervisor pattern: one boss agent, many worker agents
- Code rules first, LLM second, inside the supervisor
- Workers reporting back (`done` list in the shared state)
- Human approval inside a team (`owner_approval` with `interrupt`)
- Guardrails: logging to `team.log` and `recursion_limit=15`

## 🛠️ What We Built
- A supervisor that routes to `faq`, `order` or `general`, and then
  to `owner_approval` → `operations` / `decline` when an order is pending
- Worker agents: FAQ agent (prices + policies), order agent
  (structured `Order` extraction), general agent (owner fallback)
- `operations` saves only approved orders, in the same sheet format
  as Day 4: `name,item,qty,date,eggless,total`
- A modular version (`tools.py`, `agents.py`, `team.py`, `app.py`)
  and a single-file version (`agenticai_day8.py`) with the same logic

## 💻 Tech Stack Used
| Tool | Use |
|---|---|
| Python | Main language |
| LangChain + Groq (`openai/gpt-oss-20b`) | Worker LLMs, supervisor LLM (temperature 0) |
| LangGraph | Team graph, checkpointer, `interrupt` / `Command` |
| Pydantic | `Order` and `NextStep` structured output |
| logging (stdlib) | `team.log` + console logs |
| CSV / Google Sheets | Order storage format from Day 4 |

## 🔑 Key Concepts Explained
- **Supervisor pattern:** workers never call each other. They finish
  their job, update the state, and control returns to the supervisor.
- **Code rules first:** an approved order goes straight to
  `operations`, a declined one to `decline`, a finished FAQ job to
  FINISH. The LLM supervisor is called only for a fresh message,
  which saves time, cost and surprises.
- **Recursion limit:** a team that keeps routing in circles is
  stopped at 15 steps instead of looping forever.
- **Logging:** every supervisor choice and finish is written to
  `team.log`, so a wrong answer can be traced to the exact step.

## 🚀 How to Run the Project
```bash
python -m venv .venv
pip install -r requirements.txt
# copy .env.example to .env and add your GROQ_API_KEY
python app.py
cat team.log
# Colab / single-file version:
python agenticai_day8.py
```

## 📁 Project Files
| File | What it does |
|---|---|
| `agenticai_day8.py` | Full Day 8 team in one file (Colab friendly) |
| `agenticAI_Day8.ipynb` | Same team as a notebook |
| `tools.py` / `agents.py` / `team.py` / `app.py` | Modular VS Code version |
| `requirements.txt` | Python packages |
| `.env.example` / `.gitignore` | Secrets template / git protection |
| `README.md` | This guide |

## ✅ Outcome of Day 8
Sweet Crumbs now runs as a supervised team: FAQ, order and general
agents work under one supervisor, orders still need owner approval,
and every run is logged and loop-safe.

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
