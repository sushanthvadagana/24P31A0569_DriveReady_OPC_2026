"""
Agentic AI - Day 7: VS Code Project + Owner Approval (Sweet Crumbs)
Day 6 gave Sweet Crumbs a multi-agent assistant in Colab.
Day 7 moves the same assistant into a VS Code style workflow and
adds a human step: no order is saved until the owner approves it.
The graph pauses with interrupt() and resumes with Command(resume=...).
"""
import os
import csv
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
    item: Literal["plum cake", "chocolate cake", "cupcake"] = Field(description="Item from the menu")
    qty: int = Field(gt=0, description="Quantity, must be more than 0")
    date: str = Field(description="Delivery date, e.g. 12/12/2026")
    eggless: bool = Field(default=False, description="True if the order is eggless")
    total: int = Field(ge=0, description="qty x price of the item")


class Intent(BaseModel):
    intent: Literal["faq", "order", "other"]


class BakeryState(TypedDict):
    message: str
    intent: str
    reply: str
    order: dict | None
    pending_order: dict | None


def find_item(message):
    for item in MENU:
        if item in message.lower():
            return item
    return None


def extract_order(user_input):
    return llm.with_structured_output(Order).invoke(
        "Extract order details. Calculate total using prices: "
        "plum cake Rs 500, chocolate cake Rs 650, cupcake Rs 80. Order: " + user_input)


def save_order(order, path="data/sweetCrumbsOrders.csv"):
    try:
        import gspread
        from google.auth import default
        creds, _ = default()
        gc = gspread.authorize(creds)
        ws = gc.open("Sweet Crumbs Orders").sheet1
        ws.append_row([order["name"], order["item"], order["qty"],
                       order["date"], order["eggless"], order["total"]])
        return "sheet"
    except Exception:
        os.makedirs("data", exist_ok=True)
        fields = ["name", "item", "qty", "date", "eggless", "total"]
        new = not os.path.exists(path)
        with open(path, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            if new:
                w.writeheader()
            w.writerow({k: order.get(k, "") for k in fields})
        return "csv"


def classify(state):
    out = llm.with_structured_output(Intent).invoke(
        "Classify this Sweet Crumbs bakery message into exactly one of: faq, order, other. "
        "Message: " + state["message"])
    return {"intent": out.intent}


def faq_agent(state):
    msg = state["message"].lower()
    for key, text in FAQS.items():
        words = key.replace("_", " ").split()
        if any(w in msg for w in words) or (key == "opening_hours" and ("open" in msg or "hours" in msg or "sunday" in msg)):
            return {"reply": text}
    item = find_item(state["message"])
    if item:
        return {"reply": f"{item.title()} costs Rs {MENU[item]}."}
    ans = llm.invoke("You are the Sweet Crumbs FAQ assistant. Answer briefly: " + state["message"])
    return {"reply": ans.content}


def order_agent(state):
    item = find_item(state["message"])
    if not item:
        return {"reply": "Please tell me what you want to order: plum cake, chocolate cake or cupcake."}
    order = extract_order(state["message"])
    data = order.model_dump()
    return {"pending_order": data,
            "reply": f"Order ready for owner approval: {data['qty']} x {data['item'].title()} "
                     f"for {data['name']} on {data['date']} (Total Rs {data['total']})."}


def approve(state):
    answer = interrupt("Approve this order? (yes/no)")
    ok = str(answer).lower().startswith("y")
    return {"order": state.get("pending_order") if ok else None}


def save(state):
    where = save_order(state["order"])
    return {"reply": f"Order approved and saved ({where}). Thank you for ordering from Sweet Crumbs!"}


def decline(state):
    return {"reply": "Sorry, the owner did not approve this order. Please contact the bakery."}


def other_agent(state):
    return {"reply": "I'll check with the owner."}


def route(state):
    return state["intent"] if state["intent"] in ("faq", "order", "other") else "other"


def route_after_approve(state):
    return "save" if state.get("order") else "decline"


builder = StateGraph(BakeryState)
for name, fn in [("classify", classify), ("faq_agent", faq_agent), ("order_agent", order_agent),
                 ("approve", approve), ("save", save), ("decline", decline), ("other_agent", other_agent)]:
    builder.add_node(name, fn)
builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", route,
                              {"faq": "faq_agent", "order": "order_agent", "other": "other_agent"})
builder.add_edge("order_agent", "approve")
builder.add_conditional_edges("approve", route_after_approve, {"save": "save", "decline": "decline"})
for node in ("faq_agent", "save", "decline", "other_agent"):
    builder.add_edge(node, END)
app = builder.compile(checkpointer=InMemorySaver())


def main():
    config = {"configurable": {"thread_id": "day7-chat"}}
    tests = ["What are your opening hours?",
             "I want to order 2 chocolate cakes for Anu on 12/12/2026",
             "I want to order biryani"]
    for msg in tests:
        print("\nYou:", msg)
        result = app.invoke({"message": msg, "intent": "", "reply": "",
                             "order": None, "pending_order": None}, config)
        if result.get("__interrupt__"):
            print("Pending order:", result.get("pending_order"))
            result = app.invoke(Command(resume="yes"), config)
        print("Sweet Crumbs:", result.get("reply"))


if __name__ == "__main__":
    main()
