"""Day 9 - agents.py - The Sweet Crumbs worker agents (Day 8 team +
an email notification to the owner after an order is saved).
faq_agent      : menu prices + bakery policy FAQs
order_agent    : extracts a structured Order, keeps it pending
general_agent  : everything else, with the owner fallback line
owner_approval : pauses for a human yes/no (interrupt)
operations     : saves an approved order
decline        : polite refusal after a no"""
from typing import TypedDict, Literal
from pydantic import BaseModel, Field
from langgraph.types import interrupt
import os
from tools import llm, MENU, find_item, search_faq, save_order, send_email


class AgentState(TypedDict):
    message: str
    reply: str
    order: dict | None
    pending_order: dict | None
    done: list
    next: str
    post: str


class Order(BaseModel):
    name: str = Field(description="Customer name")
    item: Literal["plum cake", "chocolate cake", "cupcake"]
    qty: int = Field(gt=0)
    date: str = Field(description="Delivery date, e.g. 12/12/2026")
    eggless: bool = False
    total: int = Field(ge=0)


def faq_agent(state):
    text = search_faq(state["message"])
    if text:
        reply = text
    else:
        item = find_item(state["message"])
        if item:
            reply = f"{item.title()} costs Rs {MENU[item]}."
        else:
            ans = llm.invoke("You are the Sweet Crumbs FAQ assistant. Answer briefly: " + state["message"])
            reply = ans.content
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
