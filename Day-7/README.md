# Agentic AI — Day 7: VS Code Project & Owner Approval

## 🎯 Goal of the Day
Move the Sweet Crumbs assistant out of a single Colab notebook into a
VS Code style project, and add a human step in the workflow: an order
is saved only after the bakery owner approves it.

## 📚 What We Learned Today
- Splitting one big file into modules: `tools.py`, `graph.py`, `app.py`
- Keeping secrets in a `.env` file and protecting them with `.gitignore`
- Hand-offs inside a graph: assistant → owner approval → save / decline
- Pausing a LangGraph workflow with `interrupt()`
- Resuming a paused workflow with `Command(resume=...)`
- Why `interrupt()` needs a checkpointer (`InMemorySaver`)

## 🛠️ What We Built
- `tools.py` — the shared LLM, menu, FAQs and order saving (CSV)
- `graph.py` — the Day 6 router (faq / order / other) plus a new
  `approve` node between the order agent and saving
- `app.py` — a terminal chat loop; when an order is pending, the
  owner is asked "approve this order? (yes/no)"
- `agenticai_day7.py` — the same full workflow in one file, for Colab

## 💻 Tech Stack Used
| Tool | Use |
|---|---|
| Python | Main language |
| LangChain + Groq (`openai/gpt-oss-20b`) | LLM |
| LangGraph | Workflow, `interrupt` / `Command`, checkpointer |
| Pydantic | `Order` and `Intent` structured output |
| python-dotenv | Loading `GROQ_API_KEY` from `.env` |
| Google Sheets / CSV | Order storage (CSV fallback in the modular version) |

## 🔑 Key Concepts Explained
- **Modular files:** each file has one job, so the project is easy
  to change and reuse — the Day 6 notebook had everything mixed.
- **Secrets:** the API key lives only in `.env`. `.gitignore` stops
  `.env`, `.venv`, `data/` and `credentials.json` from going to GitHub.
- **interrupt / resume:** `order_agent` fills `pending_order`, then
  `approve` calls `interrupt(...)` and the graph pauses. The owner's
  answer resumes it: yes → `save`, no → `decline`.
- **Checkpointer:** without `InMemorySaver` the paused graph would
  forget the pending order, so approval would be impossible.

## 🚀 How to Run the Project
```bash
python -m venv .venv
pip install -r requirements.txt
# copy .env.example to .env and add your GROQ_API_KEY
python app.py
# Colab / single-file version:
python agenticai_day7.py
```

## 📁 Project Files
| File | What it does |
|---|---|
| `agenticai_day7.py` | Full Day 7 workflow in one file (Colab friendly) |
| `agenticAI_Day7.ipynb` | Same workflow as a notebook |
| `tools.py` / `graph.py` / `app.py` | Modular VS Code version |
| `requirements.txt` | Python packages |
| `.env.example` / `.gitignore` | Secrets template / git protection |
| `README.md` | This guide |

## ✅ Outcome of Day 7
The Sweet Crumbs assistant now runs as a small project, and no order
reaches storage without the owner's approval.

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
