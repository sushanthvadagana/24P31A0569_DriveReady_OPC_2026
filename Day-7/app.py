"""Day 7 - app.py - Terminal runner for the Sweet Crumbs assistant.
Orders pause the graph; the owner types yes/no to resume it."""
import uuid
from langgraph.types import Command
from graph import app

thread_id = str(uuid.uuid4())
config = {"configurable": {"thread_id": thread_id}}

print("Sweet Crumbs Assistant - type q to quit")
while True:
    msg = input("You: ").strip()
    if msg.lower() == "q":
        break
    result = app.invoke({"message": msg, "intent": "", "reply": "",
                         "order": None, "pending_order": None}, config)
    if result.get("__interrupt__"):
        print("Pending order:", result.get("pending_order"))
        answer = input("Owner - approve this order? (yes/no): ").strip()
        result = app.invoke(Command(resume=answer), config)
    print("Sweet Crumbs:", result.get("reply", "Sorry, I could not process that request."))
