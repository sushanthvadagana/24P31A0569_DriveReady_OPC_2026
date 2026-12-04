"""
Agentic AI - Day 9: Capstone - Telegram Bot, Google Sheets & Gmail (Sweet Crumbs)
The Day 8 supervisor team becomes the final product: orders are saved
to Google Sheets (CSV fallback), the owner gets an email for every
new order, and customers can reach the same team on Telegram (bot.py).
This is the single-file (Colab / terminal) version of the capstone.
The modular VS Code version is in tools.py + agents.py + team.py +
bot.py in this same folder.
"""
import os
import csv
import smtplib
import logging
from email.message import EmailMessage
from typing import TypedDict, Literal
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from langgraph.types import Command, interrupt
from langgraph.checkpoint.memory import InMemorySaver


def load_api_key():
    try:
        from google.colab import userdata
        key = userdata.get("GROQ_API_KEY")
        if key:
            os.environ["GROQ_API_KEY"] = key
            return
    except Exception:
        pass
    load_dotenv()
    if not os.environ.get("GROQ_API_KEY"):
        raise ValueError("GROQ_API_KEY not found")


def create_llm(temperature=0.2):
    return ChatGroq(model="openai/gpt-oss-20b", temperature=temperature, max_retries=3)


load_api_key()
llm = create_llm()
supervisor_llm = create_llm(temperature=0)

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
                    handlers=[logging.FileHandler("team.log"), logging.StreamHandler()])
logger = logging.getLogger("sweetcrumbs")

MENU = {"plum cake": 500, "chocolate cake": 650, "cupcake": 80}
FAQS = {
    "delivery": "Yes, we deliver within 5 km. Delivery is free for orders above Rs 500.",
    "opening_hours": "We are open Monday to Saturday from 10 AM to 9 PM. We are closed on Sunday.",
    "eggless": "Yes, we have eggless options for all cakes. Please mention eggless while ordering.",
    "payment": "We accept cash, UPI and cards.",
    "minimum_order": "The minimum order value is Rs 200.",
    "refund_policy": "Refunds are available within 24 hours of delivery if the cake is damaged.",
    "order_notice": "Please order at least 24 hours in advance so we can bake fresh for you.",
}


class Order(BaseModel):
    name: str = Field(description="Customer name")
    item: Literal["plum cake", "chocolate cake", "cupcake"]
    qty: int = Field(gt=0)
    date: str = Field(description="Delivery date, e.g. 12/12/2026")
    eggless: bool = False
    total: int = Field(ge=0)


class NextStep(BaseModel):
    next: Literal["faq", "order", "general", "FINISH"]


class TeamState(TypedDict):
    message: str
    reply: str
    order: dict | None
    pending_order: dict | None
    done: list
    next: str
    post: str


def find_item(message):
    for item in MENU:
        if item in message.lower():
            return item
    return None


def send_email(to, subject, body):
    try:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = os.environ["GMAIL_ADDRESS"]
        msg["To"] = to
        msg.set_content(body)
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
            s.login(os.environ["GMAIL_ADDRESS"], os.environ["GMAIL_APP_PASSWORD"])
            s.send_message(msg)
        logger.info("Email sent to %s", to)
    except Exception as e:
        logger.warning("Email failed: %s", e)


def save_order(order, path="data/sweetCrumbsOrders.csv"):
    try:
        import gspread
        from google.auth import default
        creds, _ = default()
        gc = gspread.authorize(creds)
        ws = gc.open("Sweet Crumbs Orders").sheet1
        ws.append_row([order["name"], order["item"], order["qty"],
                       order["date"], order["eggless"], order["total"]])
        return
    except Exception:
        pass  # Sheets not available - fall back to CSV below
    os.makedirs("data", exist_ok=True)
    fields = ["name", "item", "qty", "date", "eggless", "total"]
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if new:
            w.writeheader()
        w.writerow({k: order.get(k, "") for k in fields})


def supervisor(state):
    done = state.get("done", [])
    post = state.get("post", "")
    if post == "approved":
        return {"next": "operations"}
    if post == "declined":
        return {"next": "decline"}
    if state.get("pending_order") and "order" in done:
        return {"next": "owner_approval"}
    if "faq" in done or "general" in done or "order" in done:
        return {"next": "FINISH"}
    out = supervisor_llm.with_structured_output(NextStep).invoke(
        "You are the Sweet Crumbs supervisor. Choose exactly one next agent: "
        "faq (price, timings, delivery, policy), order (customer wants to order), "
        f"general (everything else). Done so far: {done}. Message: {state['message']}")
    logger.info("Supervisor chose: %s", out.next)
    return {"next": out.next}


def faq_agent(state):
    msg = state["message"].lower()
    reply = None
    for key, text in FAQS.items():
        if any(w in msg for w in key.replace("_", " ").split() if len(w) > 3):
            reply = text
            break
    if reply is None:
        item = find_item(state["message"])
        if item:
            reply = f"{item.title()} costs Rs {MENU[item]}."
        else:
            reply = llm.invoke("You are the Sweet Crumbs FAQ assistant. Answer briefly: "
                               + state["message"]).content
    return {"reply": reply, "done": state.get("done", []) + ["faq"]}


def order_agent(state):
    if not find_item(state["message"]):
        return {"reply": "Please tell me what you want to order: plum cake, chocolate cake or cupcake.",
                "done": state.get("done", []) + ["order"]}
    order = llm.with_structured_output(Order).invoke(
        "Extract order details. Calculate total using prices: plum cake Rs 500, "
        "chocolate cake Rs 650, cupcake Rs 80. Order: " + state["message"])
    data = order.model_dump()
    return {"pending_order": data,
            "reply": f"Order ready for owner approval: {data['qty']} x {data['item'].title()} "
                     f"for {data['name']} (Total Rs {data['total']}).",
            "done": state.get("done", []) + ["order"]}


def general_agent(state):
    ans = llm.invoke("You are a friendly assistant for Sweet Crumbs Bakery. If the question is "
                     "not related to the bakery, reply exactly: I'll check with the owner. "
                     "Question: " + state["message"])
    return {"reply": ans.content, "done": state.get("done", []) + ["general"]}


def owner_approval(state):
    answer = interrupt("Approve this order? (yes/no)")
    ok = str(answer).lower().startswith("y")
    return {"order": state.get("pending_order") if ok else None,
            "post": "approved" if ok else "declined"}


def operations(state):
    save_order(state["order"])
    owner = os.environ.get("OWNER_EMAIL")
    if owner:
        o = state["order"]
        send_email(owner, "New Sweet Crumbs order",
                   f"Customer: {o['name']}\nItem: {o['item']}\nQty: {o['qty']}\n"
                   f"Date: {o['date']}\nEggless: {o['eggless']}\nTotal: Rs {o['total']}")
    return {"reply": "Order approved and saved. Thank you for ordering from Sweet Crumbs!",
            "post": "saved"}


def decline(state):
    return {"reply": "Sorry, the owner did not approve this order. Please contact the bakery.",
            "post": "done"}


builder = StateGraph(TeamState)
builder.add_node("supervisor", supervisor)
builder.add_node("faq", faq_agent)
builder.add_node("order", order_agent)
builder.add_node("general", general_agent)
builder.add_node("owner_approval", owner_approval)
builder.add_node("operations", operations)
builder.add_node("decline", decline)
builder.add_edge(START, "supervisor")
builder.add_conditional_edges("supervisor", lambda s: s.get("next", "FINISH"),
                              {"faq": "faq", "order": "order", "general": "general",
                               "owner_approval": "owner_approval", "operations": "operations",
                               "decline": "decline", "FINISH": END})
builder.add_edge("faq", "supervisor")
builder.add_edge("order", "supervisor")
builder.add_edge("general", "supervisor")
builder.add_conditional_edges("owner_approval",
                              lambda s: "operations" if s.get("order") else "decline",
                              {"operations": "operations", "decline": "decline"})
builder.add_edge("operations", END)
builder.add_edge("decline", END)
team = builder.compile(checkpointer=InMemorySaver())


def main():
    tests = ["What is the price of plum cake?",
             "Do you deliver?",
             "I want to order 2 chocolate cakes for Anu on 12/12/2026",
             "I want to order biryani"]
    for i, msg in enumerate(tests):
        config = {"configurable": {"thread_id": f"day9-test-{i}"}}
        print("\nYou:", msg)
        result = team.invoke({"message": msg, "reply": "", "order": None,
                              "pending_order": None, "done": [], "next": "", "post": ""},
                             config, {"recursion_limit": 15})
        if result.get("__interrupt__"):
            print("Pending order:", result.get("pending_order"))
            result = team.invoke(Command(resume="yes"), config, {"recursion_limit": 15})
        print("Sweet Crumbs:", result.get("reply"))
        logger.info("Finished test %s", i + 1)


if __name__ == "__main__":
    main()
