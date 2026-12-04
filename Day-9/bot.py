"""Day 9 - bot.py - Telegram capstone for Sweet Crumbs.
Customers chat with the bot. Orders pause the team and are sent to
the owner's Telegram with Approve / Decline buttons.
Only the owner (ADMIN_CHAT_ID) can press those buttons."""
import os
import asyncio
import logging
import uuid
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (Application, CommandHandler, MessageHandler,
                          CallbackQueryHandler, filters, ContextTypes)
from langgraph.types import Command
from team import team

load_dotenv()
logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
                    handlers=[logging.FileHandler("team.log"), logging.StreamHandler()])
logger = logging.getLogger("sweetcrumbs")

TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
ADMIN_CHAT_ID = int(os.environ.get("ADMIN_CHAT_ID", "0"))
pending = {}  # thread_id -> {"chat_id": ..., "order": ...}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Hello! I am the Sweet Crumbs Bakery Assistant. "
        "Ask me about prices, timings, delivery, or place an order.")


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    state = {"message": text, "reply": "", "order": None,
             "pending_order": None, "done": [], "next": "", "post": ""}
    result = await asyncio.to_thread(team.invoke, state, config, {"recursion_limit": 15})
    if result.get("__interrupt__"):
        order = result.get("pending_order") or {}
        pending[thread_id] = {"chat_id": update.effective_chat.id, "order": order}
        buttons = InlineKeyboardMarkup([[
            InlineKeyboardButton("Approve", callback_data=f"approve:{thread_id}"),
            InlineKeyboardButton("Decline", callback_data=f"decline:{thread_id}"),
        ]])
        await context.bot.send_message(
            ADMIN_CHAT_ID,
            f"New Sweet Crumbs order\nCustomer: {order.get('name')}\n"
            f"Item: {order.get('item')}\nQty: {order.get('qty')}\n"
            f"Date: {order.get('date')}\nEggless: {order.get('eggless')}\n"
            f"Total: Rs {order.get('total')}",
            reply_markup=buttons)
        await update.message.reply_text("Your order is sent to the owner for approval.")
    else:
        await update.message.reply_text(result.get("reply", "Thanks! We will get back to you."))


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_CHAT_ID:
        await query.edit_message_text("You are not authorised to approve orders.")
        return
    action, thread_id = query.data.split(":", 1)
    item = pending.pop(thread_id, None)
    if item is None:
        await query.edit_message_text("This approval has expired.")
        return
    config = {"configurable": {"thread_id": thread_id}}
    result = await asyncio.to_thread(team.invoke, Command(resume="yes" if action == "approve" else "no"),
                                     config, {"recursion_limit": 15})
    reply = result.get("reply", "Done.")
    await query.edit_message_text(reply)
    await context.bot.send_message(item["chat_id"], reply)


def main():
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
    app.add_handler(CallbackQueryHandler(on_button))
    app.run_polling()


if __name__ == "__main__":
    main()
