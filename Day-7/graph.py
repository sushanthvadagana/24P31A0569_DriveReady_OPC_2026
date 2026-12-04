"""Day 7 - graph.py - LangGraph workflow with owner approval.
Flow: classify -> faq_agent / order_agent / other_agent
An order goes to a human approval step (interrupt) before saving."""
from typing import TypedDict, Literal
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt
from langgraph.checkpoint.memory import InMemorySaver
from tools import llm, MENU, FAQS, find_item, save_order


class BakeryState(TypedDict):
    message: str
    intent: str
    reply: str
    order: dict | None
    pending_order: dict | None


class Intent(BaseModel):
    intent: Literal["faq", "order", "other"]


class Order(BaseModel):
    name: str = Field(description="Customer name")
    item: Literal["plum cake", "chocolate cake", "cupcake"]
    qty: int = Field(gt=0)
    date: str = Field(description="Delivery date, e.g. 12/12/2026")
    eggless: bool = False
    total: int = Field(ge=0)


def classify(state):
    out = llm.with_structured_output(Intent).invoke(
        "Classify this Sweet Crumbs bakery message into exactly one of: faq, order, other. "
        "Message: " + state["message"])
    return {"intent": out.intent}


def faq_agent(state):
    msg = state["message"].lower()
    for key, text in FAQS.items():
        if any(w in msg for w in key.replace("_", " ").split()):
            return {"reply": text}
    item = find_item(state["message"])
    if item:
        return {"reply": f"{item.title()} costs Rs {MENU[item]}."}
    ans = llm.invoke("You are the Sweet Crumbs FAQ assistant. Answer briefly: " + state["message"])
    return {"reply": ans.content}


def order_agent(state):
    if not find_item(state["message"]):
        return {"reply": "Please tell me what you want to order: plum cake, chocolate cake or cupcake."}
    order = llm.with_structured_output(Order).invoke(
        "Extract order details. Calculate total using prices: plum cake Rs 500, "
        "chocolate cake Rs 650, cupcake Rs 80. Order: " + state["message"])
    data = order.model_dump()
    return {"pending_order": data,
            "reply": f"Order ready for owner approval: {data['qty']} x {data['item'].title()} "
                     f"for {data['name']} (Total Rs {data['total']})."}


def approve(state):
    answer = interrupt("Approve this order? (yes/no)")
    ok = str(answer).lower().startswith("y")
    return {"order": state.get("pending_order") if ok else None}


def save(state):
    save_order(state["order"])
    return {"reply": "Order approved and saved. Thank you for ordering from Sweet Crumbs!"}


def decline(state):
    return {"reply": "Sorry, the owner did not approve this order. Please contact the bakery."}


def other_agent(state):
    return {"reply": "I'll check with the owner."}


def route(state):
    return state["intent"] if state["intent"] in ("faq", "order", "other") else "other"


builder = StateGraph(BakeryState)
for name, fn in [("classify", classify), ("faq_agent", faq_agent), ("order_agent", order_agent),
                 ("approve", approve), ("save", save), ("decline", decline), ("other_agent", other_agent)]:
    builder.add_node(name, fn)
builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", route,
                              {"faq": "faq_agent", "order": "order_agent", "other": "other_agent"})
builder.add_edge("order_agent", "approve")
builder.add_conditional_edges("approve", lambda s: "save" if s.get("order") else "decline",
                              {"save": "save", "decline": "decline"})
for node in ("faq_agent", "save", "decline", "other_agent"):
    builder.add_edge(node, END)
app = builder.compile(checkpointer=InMemorySaver())
