!pip install -q langchain langchain-groq gspread

import os
from google.colab import userdata, auth

os.environ["GROQ_API_KEY"] = userdata.get("GROQ_API_KEY")

from langchain_groq import ChatGroq

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_retries=3
)

auth.authenticate_user()

import gspread
from google.auth import default

creds, _ = default()
gc = gspread.authorize(creds)

sh = gc.create("Sweet Crumbs Orders")
ws = sh.sheet1

ws.append_row([
    "name", "item", "qty", "date", "eggless", "total"
])

print("Sheet ready:", sh.url)

from typing import Literal
from pydantic import BaseModel, Field
from langchain.tools import tool

MENU = {
    "plum cake": 500,
    "chocolate cake": 650,
    "cupcake": 80
}

HOURS = {
    "monday": "9 am to 8 pm",
    "tuesday": "9 am to 8 pm",
    "wednesday": "9 am to 8 pm",
    "thursday": "9 am to 8 pm",
    "friday": "9 am to 8 pm",
    "saturday": "9 am to 8 pm",
    "sunday": "10 am to 6 pm"
}

class Order(BaseModel):
    """A cake order taken from a customer's chat message."""

    name: str = Field(description="Customer's first name")

    item: Literal[
        "plum cake",
        "chocolate cake",
        "cupcake"
    ] = Field(description="Menu item")

    qty: int = Field(description="How many", ge=1)

    date: str = Field(
        description="Pickup date as the customer said it"
    )

    eggless: bool = Field(
        description="True if the customer asked for eggless"
    )

@tool
def get_price(item: str, qty: int = 1) -> str:
    """Get the total price in rupees for a quantity of one menu item.

    Args:
        item: Menu item, e.g. "plum cake", "chocolate cake" or "cupcake"
        qty: How many the customer wants
    """
    price = MENU.get(item.lower().strip())

    if price is None:
        return f"'{item}' is not on the menu. We have: {', '.join(MENU)}."

    return f"{qty} x {item} = Rs {price * qty}"


@tool
def is_open(day: str) -> str:
    """Check the bakery's opening hours for a day of the week."""

    hours = HOURS.get(day.lower().strip())

    return (
        f"Open {hours} on {day}."
        if hours
        else f"'{day}' is not a day of the week."
    )


@tool
def log_order(
    name: str,
    item: str,
    qty: int,
    date: str,
    eggless: bool
) -> str:
    """Save a confirmed cake order to the Orders sheet.
    Use only when the customer has given their name,
    item, quantity and pickup date.
    """

    try:
        order = Order(
            name=name,
            item=item.lower().strip(),
            qty=qty,
            date=date,
            eggless=eggless
        )

    except Exception as e:
        return f"Could not save the order: {e}. Ask the customer to correct it."

    total = MENU[order.item] * order.qty

    ws.append_row([
        order.name,
        order.item,
        order.qty,
        order.date,
        "yes" if order.eggless else "no",
        total
    ])

    return (
        f"Saved: {order.qty} x {order.item} for "
        f"{order.name} on {order.date}, Rs {total}."
    )

from langchain.agents import create_agent

SYSTEM = """ROLE: You are the friendly order assistant for Sweet Crumbs Home Bakery.

FACTS: Orders need 24 hours' notice. All cakes have eggless versions.

RULES:
Always use get_price for prices and is_open for timings; never guess them.
Before log_order, make sure you have name, item, quantity and pickup date.
Ask the customer if any required detail is missing.
After saving, read the order back with the total.

FORMAT:
Under 60 words, friendly, English or Telugu matching the customer.
"""

agent = create_agent(
    model=llm,
    tools=[get_price, is_open, log_order],
    system_prompt=SYSTEM
)

history = []
last_result = None

def chat(text: str) -> str:
    global history, last_result

    try:
        last_result = agent.invoke({
            "messages": history + [
                {"role": "user", "content": text}
            ]
        })

        history = last_result["messages"]

        return history[-1].content

    except Exception as e:
        print("Agent error:", e)
        return "Sorry, I'm a little busy. Please try again in a minute."

print(chat("Are you open on Sunday? How much are 2 chocolate cakes?"))

print(chat("I'm Ravi. Please book 2 eggless chocolate cakes for 24 Dec."))

@tool
def check_order_availability(hours_until_order: int) -> str:
    """Check whether an order meets the 24-hour advance notice policy."""

    if hours_until_order >= 24:
        return "Order can be accepted."

    return "Order requires at least 24 hours' notice."

print(check_order_availability.invoke({
    "hours_until_order": 48
}))

print(check_order_availability.invoke({
    "hours_until_order": 12
}))

extractor = llm.with_structured_output(Order)

messages = [
    "hi ravi here, need 2 plum cakes for 24th dec, eggless pls",
    "I am Sita. Can I get one chocolate cake on Sunday?",
    "Hey, John wants 5 cupcakes for 28 December, not eggless",
    "This is Ahmed, please arrange 3 chocolate cakes for tomorrow, eggless",
    "Hello, I'm Priya. Need 4 cupcakes on 30 Dec."
]

for message in messages:
    try:
        order = extractor.invoke(message)
        print("\nCustomer message:", message)
        print("Structured order:", order)
    except Exception as e:
        print("\nCould not extract order:", e)

invalid_messages = [
    "I want 2 donuts.",
    "I need 0 cupcakes."
]

for message in invalid_messages:
    try:
        order = extractor.invoke(message)
        print(order)
    except Exception as e:
        print("Invalid order:", e)

invalid_messages = [
    "I want 2 donuts.",
    "I need 0 cupcakes."
]

for message in invalid_messages:
    try:
        order = extractor.invoke(message)
        print(order)
    except Exception as e:
        print("Invalid order:", e)

@tool("tool1")
def get_price(item: str, qty: int = 1) -> str:
    """does stuff"""
    price = MENU.get(item.lower().strip())

    if price is None:
        return "Item not available."

    return f"Total price: Rs {price * qty}"

print(chat("How much are 2 chocolate cakes?"))

result = agent.invoke({
    "messages": [
        {"role": "user", "content": "What is the price of 2 chocolate cakes?"}
    ]
})

print(result["messages"][-1].content)

trace_result = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": "Are you open on Sunday and what is the price of 2 cupcakes?"
        }
    ]
})

for message in trace_result["messages"]:
    message.pretty_print()

from langchain.messages import AIMessage, ToolMessage

messages = trace_result["messages"]

model_messages = [
    m for m in messages
    if isinstance(m, AIMessage)
]

tool_messages = [
    m for m in messages
    if isinstance(m, ToolMessage)
]

print("AI messages:", len(model_messages))
print("Tool results:", len(tool_messages))

!pip install -q chromadb

!pip install -q --upgrade chromadb opentelemetry-api opentelemetry-sdk opentelemetry-semantic-conventions

!pip install -q chromadb

import chromadb

FAQS = {
    "delivery": "We deliver within 5 km of the bakery. Delivery is Rs 50, free for orders above Rs 1,000.",

    "payment": "We accept UPI and cash. Orders above Rs 1,000 need a 50% advance by UPI.",

    "cancellation": "Cancellation is free up to 12 hours before pickup. After that, the advance is not refunded.",

    "photo_cake": "Photo cakes and custom designs need 48 hours' notice.",

    "notice": "Regular orders need 24 hours' notice.",

    "eggless": "All our cakes have eggless versions at the same price.",

    "allergens": "Plum cake contains nuts and dried fruit. Cupcakes and chocolate cake are nut-free.",

    "storage": "Keep cakes in the fridge and eat them within 3 days.",

    "message": "A message on the cake is free, up to 20 letters.",

    "candles": "Candles are free with every cake.",

    "discounts": "Bulk-order discounts need the owner's approval.",

    "pickup": "Pickup is Monday to Saturday 9 am to 8 pm, Sunday 10 am to 6 pm."
}

client = chromadb.Client()

faq = client.get_or_create_collection(
    name="sweet_crumbs_faq"
)

faq.upsert(
    ids=list(FAQS.keys()),
    documents=list(FAQS.values())
)

print(faq.count(), "facts stored")


results = faq.query(
    query_texts=["Can you send the cake to my house?"],
    n_results=2
)

print(results["documents"][0])

results = faq.query(
    query_texts=["What is your delivery policy and delivery charge?"],
    n_results=3
)

print(results["documents"][0])

@tool
def search_faq(question: str) -> str:
    """
    Search Sweet Crumbs policies and FAQs:
    delivery, payment, cancellation, photo cakes,
    allergens, storage, candles and cake messages.

    Use for policy questions, not prices or opening hours.
    """

    results = faq.query(
        query_texts=[question],
        n_results=3
    )

    return "\n".join(results["documents"][0])

print(search_faq.invoke({
    "question": "Is plum cake safe for someone with a nut allergy?"
}))

from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents import create_agent

SYSTEM = """
ROLE:
You are the friendly assistant for Sweet Crumbs Home Bakery.

RULES:
Use get_price for prices.
Use is_open for opening hours.
For policy questions, use search_faq.
Answer policy questions ONLY from retrieved information.
If the answer is not available, say:
"I'll check with the owner."

Before log_order, make sure you have:
customer name, item, quantity and pickup date.
Ask for missing information.

FORMAT:
Keep answers under 60 words.
Use friendly English or Telugu matching the customer.
"""

agent = create_agent(
    model=llm,
    tools=[get_price, is_open, log_order, search_faq],
    system_prompt=SYSTEM,
    checkpointer=InMemorySaver()
)

def chat(thread_id: str, text: str) -> str:

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    try:
        result = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": text
                    }
                ]
            },
            config
        )

        return result["messages"][-1].content

    except Exception as e:
        print("Agent error:", e)
        return "Sorry, please try again."

print(chat(
    "ravi",
    "Hi, I'm Ravi. Do you deliver? My order is about Rs 1,300."
))

print(chat(
    "ravi",
    "Does the plum cake have nuts?"
))

print(chat(
    "sravani",
    "Can I cancel tomorrow morning if I pick up tomorrow evening?"
))

print(chat(
    "ravi",
    "What's my name, and will I pay for delivery?"
))

import chromadb

FAQS = {
    "delivery": "We deliver within 5 km of the bakery. Delivery is Rs 50, free for orders above Rs 1,000.",

    "payment": "We accept UPI and cash. Orders above Rs 1,000 need a 50% advance by UPI.",

    "cancellation": "Cancellation is free up to 12 hours before pickup. After that, the advance is not refunded.",

    "photo_cake": "Photo cakes and custom designs need 48 hours' notice.",

    "notice": "Regular orders need 24 hours' notice.",

    "eggless": "All our cakes have eggless versions at the same price.",

    "allergens": "Plum cake contains nuts and dried fruit. Cupcakes and chocolate cake are nut-free.",

    "storage": "Keep cakes in the fridge and eat them within 3 days.",

    "message": "A message on the cake is free, up to 20 letters.",

    "candles": "Candles are free with every cake.",

    "discounts": "Bulk-order discounts need the owner's approval.",

    "pickup": "Pickup is Monday to Saturday 9 am to 8 pm, Sunday 10 am to 6 pm.",

    "birthday": "Birthday cakes can be customized with names and decorations.",

    "flavours": "Available flavours include chocolate, vanilla and butterscotch.",

    "minimum_order": "Custom cake orders require advance confirmation.",

    "refund": "Refunds follow the bakery's cancellation policy.",

    "customization": "Custom cake designs must be confirmed with the owner."
}

client = chromadb.Client()

faq = client.get_or_create_collection(
    name="sweet_crumbs_faq"
)

faq.upsert(
    ids=list(FAQS.keys()),
    documents=list(FAQS.values())
)

print(faq.count(), "facts stored")

print(chat("unknown_customer", "Do you sell biryani?"))

tests = [
    ("test1", "Do you deliver?"),
    ("test2", "Is plum cake nut-free?"),
    ("test3", "How much notice for a photo cake?"),
    ("test4", "Can I pay by UPI?"),
    ("test5", "Do you sell biryani?")
]

for thread, question in tests:
    print("\nQuestion:", question)
    print("Answer:", chat(thread, question))

from typing import Literal
from pydantic import BaseModel, Field

class Intent(BaseModel):
    intent: Literal["order", "faq", "other"] = Field(
        description=(
            "order = wants to buy or book cakes; "
            "faq = asks about prices, timings or policies; "
            "other = greetings or unrelated questions"
        )
    )

classifier = llm.with_structured_output(Intent)

def handle(message: str) -> str:

    intent = classifier.invoke(message).intent

    if intent == "order":
        return "Send to Order Agent"

    elif intent == "faq":
        return "Send to FAQ Agent"

    else:
        return "Send to Other Handler"

print(handle("Do you deliver to my area?"))

print(handle("Book two plum cakes for Saturday"))

print(handle("Good morning!"))

!pip install -q langgraph

from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field

from langgraph.graph import StateGraph, START, END
from langchain.agents import create_agent

class BakeryState(TypedDict):
    message: str
    intent: str
    reply: str


class Intent(BaseModel):
    intent: Literal["order", "faq", "other"] = Field(
        description=(
            "order = wants to buy or book cakes; "
            "faq = asks about prices, timings or policies; "
            "other = greetings or unrelated questions"
        )
    )


classifier = llm.with_structured_output(Intent)

FAQ_PROMPT = """
You answer questions for Sweet Crumbs Home Bakery.

Use get_price for prices.
Use is_open for opening hours.
Use search_faq for policies.

Never guess information.

If the answer is not found, say:
I'll check with the owner.

Keep answers under 50 words.
"""

ORDER_PROMPT = """
You take cake orders for Sweet Crumbs Home Bakery.

Use get_price for totals.

Before log_order, make sure you have:
customer name, item, quantity and pickup date.

Ask for missing information.

After saving, read the order back.

Keep answers under 60 words.
"""

faq_agent = create_agent(
    model=llm,
    tools=[search_faq, get_price, is_open],
    system_prompt=FAQ_PROMPT
)

order_agent = create_agent(
    model=llm,
    tools=[get_price, log_order],
    system_prompt=ORDER_PROMPT
)

def classify(state: BakeryState) -> dict:

    return {
        "intent": classifier.invoke(
            state["message"]
        ).intent
    }

def ask_agent(agent, message: str) -> str:

    result = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": message
            }
        ]
    })

    return result["messages"][-1].content

def answer_faq(state: BakeryState) -> dict:

    return {
        "reply": ask_agent(
            faq_agent,
            state["message"]
        )
    }

def take_order(state: BakeryState) -> dict:

    return {
        "reply": ask_agent(
            order_agent,
            state["message"]
        )
    }

def other(state: BakeryState) -> dict:

    return {
        "reply": (
            "Hello from Sweet Crumbs! "
            "I can help with cakes, prices, "
            "orders and our policies."
        )
    }

def route(state: BakeryState) -> str:

    return state["intent"]

builder = StateGraph(BakeryState)

builder.add_node("classify", classify)
builder.add_node("faq", answer_faq)
builder.add_node("order", take_order)
builder.add_node("other", other)

builder.add_edge(START, "classify")

builder.add_conditional_edges(
    "classify",
    route,
    {
        "order": "order",
        "faq": "faq",
        "other": "other"
    }
)

builder.add_edge("faq", END)
builder.add_edge("order", END)
builder.add_edge("other", END)

graph = builder.compile()

from IPython.display import Image, display

display(
    Image(
        graph.get_graph().draw_mermaid_png()
    )
)

tests = [
    "Do you deliver to my area?",

    "I'm Ravi, book 2 eggless plum cakes for 24 Dec",

    "Good morning!",

    "Is the plum cake nut-free?"
]

for msg in tests:

    print("\nCustomer:", msg)

    for step in graph.stream(
        {"message": msg},
        stream_mode="updates"
    ):

        print("  ", step)

print("FAQ agent:", faq_agent)
print("Order agent:", order_agent)

def other(state: BakeryState) -> dict:
    return {
        "reply": "Hello from Sweet Crumbs! I can help with cakes, prices, orders and our policies."
    }

for msg in ["Good morning!", "What is your delivery charge?", "I want to order a cake"]:
    print(msg, "→", classifier.invoke(msg).intent)

result = graph.invoke({"message": "Good morning!"})

print("Intent:", result["intent"])
print("Reply:", result["reply"])

result = graph.invoke({
    "message": "What is your delivery charge?"
})

print("Intent:", result["intent"])
print("Reply:", result["reply"])

class BakeryState(TypedDict):
    message: str
    intent: str
    reply: str

Literal["order", "faq", "other"]
