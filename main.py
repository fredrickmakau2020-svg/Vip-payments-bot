import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from flask import Flask
import threading

TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))

PAYPAL = "musaucynthia2025@gmail.com"
SKRILL = "daily98payments@gmail.com"
MPESA = "+254721786896 (Cynthia Musau)"
AIRTEL = "+254732065233"
USDT_ADDRESS = "TSjpdAzgZEzqpP3BRmqtjDMZVxr2fq2SsF"
WU_NAME = "Fredrick Muthemba Makau"
WU_COUNTRY = "Kenya - Nairobi"
WU_CONTACT = "+254732065233"
BANK_INFO = "Contact Admin for Bank Details"

VIPS = {
    "gold": {"name": "🥇 GOLD VIP - BANKER TICKET", "desc": "2-5 Odds Daily. Our strongest, safest ticket.", "plans": {"3 Days - €20": 20, "1 Week - €40": 40, "1 Month - €100": 100}},
    "single": {"name": "🥈 VALUE SINGLE VIP", "desc": "1 Match A Day. One clean, high-confidence pick.", "plans": {"1 Week - €35": 35, "1 Month - €80": 80}},
    "classic": {"name": "🥉 CLASSIC VIP - USA SPORTS", "desc": "NBA, MLB & NHL - 2+ Odds Daily.", "plans": {"1 Week - €30": 30, "1 Month - €70": 70}},
    "all": {"name": "🔥 BEST VALUE - ALL 3 PLANS", "desc": "Gold + Single + Classic. Everything. One price.", "plans": {"1 Week - €69 (Save €36)": 69, "1 Month - €150 (Save €100)": 150}},
}

PAYMENTS = {
    "usdt": f"💎 CRYPTO USDT (TRC20)\n\nSend to:\n{USDT_ADDRESS}\nNetwork: TRC20\n\nSend screenshot + Transaction Hash",
    "paypal": f"🅿️ PAYPAL\n\nSend to:\n{PAYPAL}\nUse Friends & Family\n\nSend screenshot + Your PayPal Email",
    "skrill": f"💳 SKRILL\n\nSend to:\n{SKRILL}\n\nSend screenshot + Your Skrill Email",
    "bank": f"🏦 BANK TRANSFER\n\n{BANK_INFO}\n\nSend screenshot + Reference",
    "mobile": f"📱 MOBILE MONEY\n\nM-Pesa (KE): {MPESA}\nAirtel (KE): {AIRTEL}\n\nSend M-Pesa / Airtel Code + Screenshot",
    "wu": f"🌍 WESTERN UNION / MONEYGRAM\n\nReceiver Name: {WU_NAME}\nCountry: {WU_COUNTRY}\nContact: {WU_CONTACT}\n\nSend:\n1. MTCN Number\n2. Sender Full Name\n3. Country You Sent From\n4. Photo of Receipt",
}

user_state = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton(v["name"], callback_data=f"vip_{k}")] for k, v in VIPS.items()]
    await update.message.reply_text("👑 Welcome to PREMIUM VIP!\n\nChoose your VIP Plan:", reply_markup=InlineKeyboardMarkup(keyboard))

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user_id = query.from_user.id
    if data.startswith("vip_"):
        vip_key = data.split("_")[1]
        vip = VIPS[vip_key]
        user_state[user_id] = {"vip": vip_key}
        text = f"{vip['name']}\n{vip['desc']}\n\n💰 PRICE LIST:\n"
        for p in vip["plans"]:
            text += f"• {p}\n"
        text += "\nChoose duration:"
        keyboard = [[InlineKeyboardButton(p, callback_data=f"plan_{vip_key}_{i}")] for i, p in enumerate(vip["plans"])]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
    elif data.startswith("plan_"):
        _, vip_key, idx = data.split("_")
        plan_name = list(VIPS[vip_key]["plans"].keys())[int(idx)]
        price = VIPS[vip_key]["plans"][plan_name]
        user_state[user_id] = {"vip": vip_key, "plan": plan_name, "price": price}
        keyboard = [
            [InlineKeyboardButton("💎 Crypto USDT", callback_data="pay_usdt")],
            [InlineKeyboardButton("🅿️ PayPal", callback_data="pay_paypal")],
            [InlineKeyboardButton("💳 Skrill", callback_data="pay_skrill")],
            [InlineKeyboardButton("🏦 Bank Transfer", callback_data="pay_bank")],
            [InlineKeyboardButton("📱 Mobile Money", callback_data="pay_mobile")],
            [InlineKeyboardButton("🌍 Western Union / MoneyGram", callback_data="pay_wu")],
        ]
        await query.edit_message_text(f"✅ You selected:\n{VIPS[vip_key]['name']}\n{plan_name} - €{price}\n\nChoose Payment Method:", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data.startswith("pay_"):
        pay_key = data.split("_")[1]
        user_state[user_id]["payment"] = pay_key
        await query.edit_message_text(f"{PAYMENTS[pay_key]}\n\nAfter paying, send your proof here (code / screenshot / MTCN).")
    elif data.startswith("approve_"):
        tid = int(data.split("_")[1])
        await context.bot.send_message(tid, "✅ Payment Approved! Welcome to VIP 👑\nAdmin will send you the VIP group link shortly.")
        await query.edit_message_text("✅ Approved!")
    elif data.startswith("decline_"):
        tid = int(data.split("_")[1])
        await context.bot.send_message(tid, "❌ Payment not confirmed. Please contact admin.")
        await query.edit_message_text("❌ Declined!")

async def handle_proof(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.from_user.id
    s = user_state.get(user_id, {})
    vip_name = VIPS.get(s.get("vip", ""), {}).get("name", "Unknown")
    text = update.message.text or "Screenshot sent"
    keyboard = [[InlineKeyboardButton("✅ Approve", callback_data=f"approve_{user_id}"), InlineKeyboardButton("❌ Decline", callback_data=f"decline_{user_id}")]]
    await context.bot.send_message(ADMIN_ID, f"💰 NEW PAYMENT\nUser: @{update.from_user.username} ({user_id})\nVIP: {vip_name}\nPlan: {s.get('plan')}\nPrice: €{s.get('price')}\nMethod: {s.get('payment')}\nProof: {text}", reply_markup=InlineKeyboardMarkup(keyboard))
    await update.message.reply_text("📩 Proof received! Admin will approve you shortly.")

app = Flask(__name__)
@app.route("/")
def home():
    return "Bot is running!"

def run_bot():
    application = Application.builder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_handler))
    application.add_handler(MessageHandler(filters.TEXT | filters.PHOTO, handle_proof))
    application.run_polling()

if __name__ == "__main__":
    threading.Thread(target=lambda: app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))).start()
    run_bot()
