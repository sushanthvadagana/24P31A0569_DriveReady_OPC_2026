"""Day 9 - team.py - Supervisor team, same structure as Day 8.
Only tools.py (Sheets + Gmail) and the entry point (bot.py) change.
Supervisor that routes work between Sweet Crumbs agents.
Code rules run first (pending / approved / finished states), the LLM
supervisor decides only for a fresh message."""
import os
from typing import TypedDict, Literal
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from agents import faq_agent, order_agent, general_agent, owner_approval, operations, decline

load_dotenv()
supervisor_llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0, max_retries=3)


class TeamState(TypedDict):
    message: str
    reply: str
    order: dict | None
    pending_order: dict | None
    done: list
    next: str
    post: str


class NextStep(BaseModel):
    next: Literal["faq", "order", "general", "FINISH"] = Field(
        description="Which agent should act next")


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
        "faq (price, timings, delivery, policy questions), "
        "order (the customer wants to order a cake), "
        "general (greetings and everything else). "
        f"Done so far: {done}. Message: {state['message']}")
    return {"next": out.next}


def route(state):
    return state.get("next", "FINISH")


builder = StateGraph(TeamState)
builder.add_node("supervisor", supervisor)
builder.add_node("faq", faq_agent)
builder.add_node("order", order_agent)
builder.add_node("general", general_agent)
builder.add_node("owner_approval", owner_approval)
builder.add_node("operations", operations)
builder.add_node("decline", decline)
builder.add_edge(START, "supervisor")
builder.add_conditional_edges("supervisor", route,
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
