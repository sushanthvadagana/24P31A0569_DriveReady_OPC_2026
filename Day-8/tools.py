"""Day 8 - tools.py - Shared Sweet Crumbs helpers for the multi-agent team."""
import csv
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()
llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2, max_retries=3)

MENU = {"plum cake": 500, "chocolate cake": 650, "cupcake": 80}
FAQS = {
    "delivery": "Yes, we deliver within 5 km. Delivery is free for orders above Rs 500.",
    "opening_hours": "We are open Monday to Saturday from 10 AM to 9 PM. We are closed on Sunday.",
    "eggless": "Yes, we have eggless options for all cakes. Please mention eggless while ordering.",
    "payment": "We accept cash, UPI and cards.",
    "minimum_order": "The minimum order value is Rs 200.",
    "refund_policy": "Refunds are available within 24 hours of delivery if the cake is damaged.",
    "order_notice": "Please order at least 24 hours in advance so we can bake fresh for you.",
    "birthday_cake": "Yes, we make birthday cakes. Please order at least 24 hours in advance.",
    "cake_flavours": "Our main items are plum cake, chocolate cake and cupcakes.",
    "customization": "Yes, we can write a name or a short message on the cake.",
}


def find_item(message):
    for item in MENU:
        if item in message.lower():
            return item
    return None


def search_faq(message):
    msg = message.lower()
    for key, text in FAQS.items():
        if any(w in msg for w in key.replace("_", " ").split() if len(w) > 3):
            return text
    return None


def save_order(order, path="data/sweetCrumbsOrders.csv"):
    os.makedirs("data", exist_ok=True)
    fields = ["name", "item", "qty", "date", "eggless", "total"]
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if new:
            w.writeheader()
        w.writerow({k: order.get(k, "") for k in fields})
