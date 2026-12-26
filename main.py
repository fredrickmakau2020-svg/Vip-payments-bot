import os, time, threading, requests, json, datetime, urllib.parse, re, random, string, base64
from flask import Flask, request

TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = os.environ.get("ADMIN_ID")
BASE = f"https://api.telegram.org/bot{TOKEN}"
REDIS_URL = os.environ.get("UPSTASH_REDIS_REST_URL")
REDIS_TOKEN = os.environ.get("UPSTASH_REDIS_REST_TOKEN")
DASH_KEY = os.environ.get("ADMIN_DASH_KEY", "daily98admin123")

PAYPAL_CLIENT_ID = os.environ.get("PAYPAL_CLIENT_ID")
PAYPAL_SECRET = os.environ.get("PAYPAL_SECRET")
PAYPAL_MODE = (os.environ.get("PAYPAL_MODE", "live") or "live").lower().strip()
PAYPAL_API = "https://api-m.paypal.com" if PAYPAL_MODE == "live" else "https://api-m.sandbox.paypal.com"
PAYPAL_DESCRIPTOR = "Daily98 Sports Analysis"

PAYPAL_EMAIL = "musaucynthia2025@gmail.com"
SKRILL = "daily98payments@gmail.com"
MPESA = "+254721786896 (Cynthia Musau)"
AIRTEL = "+254732065233"
USDT = "TSjpdAzgZEzqpP3BRmqtjDMZVxr2fq2SsF"
WU_NAME = "Fredrick Muthemba Makau"
WU_COUNTRY = "Kenya - Nairobi"
WU_CONTACT = "+254732065233"
ADMIN_USERNAME = "daily98admin"
ARCHIVES_LINK = "https://t.me/daily98viparchive"

CARD_LINKS = {
    ("gold", 0): "https://premiumpay.pro/o/gold_vip_3_days_ddcf87",
    ("gold", 1): "https://premiumpay.pro/o/gold_vip_1_week_546169",
    ("gold", 2): "https://premiumpay.pro/o/gold_vip_1_month_7bec25",
    ("single", 0): "https://premiumpay.pro/o/value_single_vip_1_week_35eur_d0f633",
    ("single", 1): "https://premiumpay.pro/o/value_single_vip_1_month_80eur_2d655b",
    ("classic", 0): "https://premiumpay.pro/o/classic_vip_1_week_82cf78",
    ("classic", 1): "https://premiumpay.pro/o/classic_vip_1_month_3b16be",
    ("all", 0): "https://premiumpay.pro/o/all_vip_1_week_3a1055",
    ("all", 1): "https://premiumpay.pro/o/all_vip_1_month_e029ef",
}

WELCOME = """👑 *WELCOME TO DAILY98 VIP* 👑

The home of Banker Tickets & High-Value Singles.

🥇 *GOLD VIP* - 2-5 Odds Daily
🥈 *VALUE SINGLE VIP* - 1 Match A Day
🥉 *CLASSIC VIP* - NBA, MLB & NHL
🔥 *ALL 3* - Best Value, Save up to €100

No free tips. No guesses. Only premium analysis.

👇 Choose your VIP Plan below to get started:"""

HELP_TEXT = """🆘 *NEED HELP?*

No worries, we're here to help you!

📩 For payment issues, joining VIP, or renewals:
- Tap Contact Support below to chat directly with Admin
- Or WhatsApp / Call: +254732065233

⏰ Support Hours: Daily 8am - 11pm

👇 Click /start to view menu"""

ARCHIVES_TEXT = """📚 *VIP ARCHIVES - PAST WINS*

Want proof before you pay? Smart.

Here you can see our past winning tickets, settled slips & results history.

🏆 Gold VIP Bankers
🎯 Value Singles
🇺🇸 Classic USA Sports

Full archives are inside VIP. But tap below to see our public proof channel.

👇 Click /start to view menu"""

REDEEM_TEXT = """🎟️ *REDEEM ACCESS CODE*

Paid outside the bot? No problem.

If Admin gave you a code, just send it here now.

Example: `D98-8K2P9X`

👇 Click /start to view menu"""

VIPS = {
    "gold": {"name": "🥇 GOLD VIP - BANKER TICKET", "desc": "2-5 Odds Daily.", "plans": ["3 Days - €20", "1 Week - €40", "1 Month - €100"], "bold": "*GOLD VIP*"},
    "single": {"name": "🥈 VALUE SINGLE VIP", "desc": "1 Match A Day.", "plans": ["1 Week - €35", "1 Month - €80"], "bold": "*VALUE SINGLE VIP*"},
    "classic": {"name": "🥉 CLASSIC VIP - USA SPORTS", "desc": "NBA, MLB & NHL - 2+ Odds Daily.", "plans": ["1 Week - €30", "1 Month - €70"], "bold": "*CLASSIC VIP*"},
    "all": {"name": "🔥 BEST VALUE - ALL 3 PLANS", "desc": "Gold + Single + Classic.", "plans": ["1 Week - €69 (Save €36)", "1 Month - €150 (Save €100)"], "bold": "*ALL 3 PLANS*"},
}

CODE_PRICE_MAP = {
    ("gold", 3): "3 Days - €20",
    ("gold", 7): "1 Week - €40",
    ("gold", 9): "9 Days - €45",
    ("gold", 30): "1 Month - €100",
    ("gold", 70): "70 Days - €180",
    ("single", 7): "1 Week - €35",
    ("single", 30): "1 Month - €80",
    ("classic", 7): "1 Week - €30",
    ("classic", 30): "1 Month - €70",
    ("all", 7): "1 Week - €69 (Save €36)",
    ("all", 30): "1 Month - €150 (Save €100)",
}

def get_code_plan(vip_key, days):
    if (vip_key, days) in CODE_PRICE_MAP:
        return CODE_PRICE_MAP[(vip_key, days)]
    for p in VIPS[vip_key]["plans"]:
        if "3 Days" in p and days == 3: return p
        if "1 Week" in p and days == 7: return p
        if "1 Month" in p and days == 30: return p
    return f"{days} Days - €0"

def get_price(plan):
    m = re.search(r"€(\d+)", plan or "")
    return int(m.group(1)) if m else 0

def get_usdt_price(plan):
    eur = get_price(plan)
    return eur, 1.0, eur

def eur_to_usd(eur):
    return float(eur)

def usdt_text(plan):
    usdt_price, rate, eur = get_usdt_price(plan)
    return f"💎 *CRYPTO USDT (TRC20)*\n\n💰 *SEND EXACTLY: {usdt_price} USDT*\nPlan: {plan}\nRate: 1 EUR = 1 USDT (Daily98 Parity - You Save ~17%)\nSo €{eur} = {usdt_price} USDT\n\n📷 *Scan QR above* or copy address below:\n`{USDT}`\nNetwork: TRC20 - NOT Binance Pay, send on-chain\n\n*AUTOMATIC:* Send BOTH here:\n1️⃣ Screenshot of payment\n2️⃣ Transaction Hash (TXID)\n\nBot will verify + approve you instantly.\n\n👇 Click /start to view menu"

PAYMENTS = {
    "skrill": f"💳 *SKRILL*\nSend to:\n`{SKRILL}`\n\nSend screenshot + Email\n\n👇 Click /start to view menu",
    "bank": "🏦 *BANK TRANSFER*\nContact Admin for Bank Details\n\nSend screenshot + Reference\n\n👇 Click /start to view menu",
    "mobile": f"📱 *MOBILE MONEY*\nM-Pesa: {MPESA}\nAirtel: {AIRTEL}\n\nSend Code + Screenshot\n\n👇 Click /start to view menu",
    "wu": f"🌍 *WESTERN UNION / MONEYGRAM*\nName: {WU_NAME}\nCountry: {WU_COUNTRY}\nContact: {WU_CONTACT}\n\nSend: MTCN + Sender Name + Country + Receipt Photo\n\n👇 Click /start to view menu",
}

def paypal_get_token_debug():
    cid = (PAYPAL_CLIENT_ID or "").strip()
    sec = (PAYPAL_SECRET or "").strip()
    if not cid or not sec:
        return None, f"MISSING ENV: CLIENT_ID set={bool(cid)} SECRET set={bool(sec)} MODE={PAYPAL_MODE} API={PAYPAL_API}"
    if len(cid) < 20:
        return None, f"CLIENT_ID TOO SHORT: len={len(cid)}"
    try:
        auth = base64.b64encode(f"{cid}:{sec}".encode()).decode()
        r = requests.post(f"{PAYPAL_API}/v1/oauth2/token", headers={"Authorization": f"Basic {auth}", "Content-Type": "application/x-www-form-urlencoded"}, data={"grant_type": "client_credentials"}, timeout=10)
        j = r.json()
        if r.status_code != 200:
            return None, f"PayPal rejected: HTTP {r.status_code} - {j.get('error')} - {j.get('error_description')} MODE={PAYPAL_MODE}"
        tok = j.get("access_token")
        if not tok:
            return None, f"No token: {str(j)[:300]}"
        return tok, "OK"
    except Exception as e:
        return None, f"Network error: {e}"

def paypal_get_token():
    tok, _ = paypal_get_token_debug()
    return tok

def paypal_create_invoice(chat_id, vip_key, plan_idx, payer_email=None, username=""):
    token, err = paypal_get_token_debug()
    if not token:
        print("PayPal token fail:", err)
        return {"error": err}
    plan = VIPS[vip_key]["plans"][plan_idx]
    eur = get_price(plan)
    usd = eur_to_usd(eur)
    order_ref = f"D98-{chat_id}-{int(time.time())}"
    pending = load_pending()
    pending[order_ref] = {"chat_id": chat_id, "vip": vip_key, "plan": plan, "eur": eur, "usd": usd, "created": datetime.datetime.now().isoformat(), "type": "order", "username": username}
    save_pending(pending)
    payload = {
        "intent": "CAPTURE",
        "purchase_units": [{"reference_id": order_ref, "description": f"{PAYPAL_DESCRIPTOR} - {plan}", "custom_id": order_ref, "invoice_id": order_ref, "amount": {"currency_code": "USD", "value": f"{usd:.2f}"}}],
        "application_context": {"brand_name": "Daily98 VIP", "landing_page": "BILLING", "user_action": "PAY_NOW", "shipping_preference": "NO_SHIPPING", "return_url": "https://t.me/daily98admin", "cancel_url": "https://t.me/daily98admin"}
    }
    r = requests.post(f"{PAYPAL_API}/v2/checkout/orders", headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"}, json=payload, timeout=15)
    try: j = r.json()
    except: j = {}
    if r.status_code not in (200, 201) or not isinstance(j, dict) or not j.get("id"):
        return {"error": str(j)[:500]}
    order_id = j.get("id")
    approve_url = None
    for link in j.get("links", []):
        if link.get("rel") == "approve":
            approve_url = link.get("href"); break
    if not approve_url:
        return {"error": "No approve link from PayPal: " + str(j)[:500]}
    pending[order_ref]["paypal_id"] = order_id
    save_pending(pending)
    return {"approve_url": approve_url, "paypal_id": order_id, "usd": usd, "eur": eur, "order_id": order_ref}

def load_pending():
    try:
        if REDIS_URL and REDIS_TOKEN:
            r = requests.get(f"{REDIS_URL}/get/pending_paypal", headers={"Authorization": f"Bearer {REDIS_TOKEN}"}, timeout=5).json()
            if r.get("result"): return json.loads(r["result"])
            return {}
        with open("pending_paypal.json") as f: return json.load(f)
    except: return {}

def save_pending(d):
    try:
        if REDIS_URL and REDIS_TOKEN:
            val = urllib.parse.quote(json.dumps(d))
            requests.post(f"{REDIS_URL}/set/pending_paypal/{val}", headers={"Authorization": f"Bearer {REDIS_TOKEN}"}, timeout=5); return
        with open("pending_paypal.json","w") as f: json.dump(d,f)
    except Exception as e: print("Save pending error", e)

def load_users():
    try:
        if REDIS_URL and REDIS_TOKEN:
            r = requests.get(f"{REDIS_URL}/get/bot_users", headers={"Authorization": f"Bearer {REDIS_TOKEN}"}, timeout=5).json()
            if r.get("result"): return json.loads(r["result"])
            return {}
        with open("bot_users.json") as f: return json.load(f)
    except: return {}

def save_users(d):
    try:
        if REDIS_URL and REDIS_TOKEN:
            val = urllib.parse.quote(json.dumps(d))
            requests.post(f"{REDIS_URL}/set/bot_users/{val}", headers={"Authorization": f"Bearer {REDIS_TOKEN}"}, timeout=5); return
        with open("bot_users.json","w") as f: json.dump(d,f)
    except Exception as e: print("Save users error", e)

def track_user(chat_id, username=""):
    try:
        users = load_users(); uid = str(chat_id); now = datetime.datetime.now().isoformat()
        if uid not in users: users[uid] = {"username": username, "first_seen": now, "last_seen": now, "starts": 1}
        else:
            users[uid]["last_seen"] = now; users[uid]["starts"] = users[uid].get("starts", 0) + 1
            if username: users[uid]["username"] = username
        save_users(users)
    except Exception as e: print("track_user error", e)

def api(method, data):
    try: return requests.post(f"{BASE}/{method}", json=data, timeout=10).json()
    except Exception as e: print("API error", e); return {}

def send(chat_id, text, keyboard=None):
    data = {"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}
    if keyboard: data["reply_markup"] = {"inline_keyboard": keyboard}
    r = api("sendMessage", data)
    if not r.get("ok"):
        data.pop("parse_mode", None); r = api("sendMessage", data)
    return r

def send_bottom_menu(chat_id):
    bottom = {"keyboard": [[{"text": "📋 Plans"}, {"text": "📊 Status"}], [{"text": "🎟️ Redeem Code"}, {"text": "📚 Archives"}], [{"text": "🆘 Support"}]], "resize_keyboard": True, "is_persistent": True}
    data = {"chat_id": chat_id, "text": "👇 Use the menu below anytime:", "reply_markup": bottom}
    api("sendMessage", data)

def send_with_bottom_menu(chat_id, text, keyboard=None):
    r = send(chat_id, text, keyboard)
    send_bottom_menu(chat_id)
    return r

def send_qr(chat_id, text, keyboard=None):
    qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=400x400&data={USDT}"
    data = {"chat_id": chat_id, "photo": qr_url, "caption": text, "parse_mode": "Markdown"}
    if keyboard: data["reply_markup"] = {"inline_keyboard": keyboard}
    r = api("sendPhoto", data)
    if not r.get("ok"):
        data.pop("parse_mode", None); r = api("sendPhoto", data)
    return r

def edit(chat_id, msg_id, text, keyboard=None):
    data = {"chat_id": chat_id, "message_id": msg_id, "text": text, "parse_mode": "Markdown"}
    if keyboard: data["reply_markup"] = {"inline_keyboard": keyboard}
    r = api("editMessageText", data)
    if not r.get("ok"):
        data.pop("parse_mode", None); r = api("editMessageText", data)
    return r

def edit_back_to_pay(chat_id, msg_id, text, keyboard=None):
    api("deleteMessage", {"chat_id": chat_id, "message_id": msg_id})
    return send(chat_id, text, keyboard)

def vip_keyboard():
    return [
        [{"text": f"🟡 {VIPS['gold']['name']}", "callback_data": "vip_gold"}],
        [{"text": f"🔵 {VIPS['single']['name']}", "callback_data": "vip_single"}],
        [{"text": f"🟢 {VIPS['classic']['name']}", "callback_data": "vip_classic"}],
        [{"text": f"🟤 {VIPS['all']['name']}", "callback_data": "vip_all"}],
        [{"text": "🎟️ I Have A Code - Redeem Access", "callback_data": "redeem"}],
        [{"text": "🆘 Contact Support - Chat Admin Directly", "url": f"https://t.me/{ADMIN_USERNAME}"}],
        [{"text": "📚 VIP Archives - Past Wins & Proof", "callback_data": "archives"}],
    ]

def plans_keyboard(vip_key):
    kb = [[{"text": p, "callback_data": f"plan_{vip_key}_{i}"}] for i, p in enumerate(VIPS[vip_key]["plans"])]
    kb.append([{"text": "⬅️ Back", "callback_data": "back_vips"}])
    return kb

def pay_keyboard(vip_key="gold", plan_idx=0):
    kb = []
    card_url = CARD_LINKS.get((vip_key, plan_idx))
    if card_url:
        plan = VIPS[vip_key]["plans"][plan_idx]
        kb.append([{"text": f"💳 Pay by Card - {plan} (Visa / Mastercard)", "url": card_url}])
    plan = VIPS[vip_key]["plans"][plan_idx]
    usdt_price, rate, eur = get_usdt_price(plan)
    usd = eur_to_usd(eur)
    kb += [
        [{"text": f"💎 Crypto USDT (Auto) - {usdt_price} USDT (€{eur})", "callback_data": "pay_usdt"}],
        [{"text": f"🅿️ PayPal (Auto) - ${usd:.2f} (€{eur})", "callback_data": "pay_paypal"}],
        [{"text": "💳 Skrill", "callback_data": "pay_skrill"}],
        [{"text": "🏦 Bank Transfer", "callback_data": "pay_bank"}],
        [{"text": "📱 Mobile Money", "callback_data": "pay_mobile"}],
        [{"text": "🌍 Western Union / MoneyGram", "callback_data": "pay_wu"}],
    ]
    kb.append([{"text": "⬅️ Back", "callback_data": f"back_plans_{vip_key}"}])
    return kb

def approve_keyboard(user_id):
    return [[{"text": "✅ Approve", "callback_data": f"approve_{user_id}"}, {"text": "❌ Decline", "callback_data": f"decline_{user_id}"}]]

def load_subs():
    try:
        if REDIS_URL and REDIS_TOKEN:
            r = requests.get(f"{REDIS_URL}/get/subs", headers={"Authorization": f"Bearer {REDIS_TOKEN}"}, timeout=5).json()
            if r.get("result"): return json.loads(r["result"])
            return {}
        with open("subs.json") as f: return json.load(f)
    except: return {}

def save_subs(d):
    try:
        if REDIS_URL and REDIS_TOKEN:
            val = urllib.parse.quote(json.dumps(d))
            requests.post(f"{REDIS_URL}/set/subs/{val}", headers={"Authorization": f"Bearer {REDIS_TOKEN}"}, timeout=5); return
        with open("subs.json","w") as f: json.dump(d,f)
    except Exception as e: print("Save error", e)

def load_churned():
    try:
        if REDIS_URL and REDIS_TOKEN:
            r = requests.get(f"{REDIS_URL}/get/churned", headers={"Authorization": f"Bearer {REDIS_TOKEN}"}, timeout=5).json()
            if r.get("result"): return json.loads(r["result"])
            return []
        with open("churned.json") as f: return json.load(f)
    except: return []

def save_churned(d):
    try:
        if REDIS_URL and REDIS_TOKEN:
            val = urllib.parse.quote(json.dumps(d))
            requests.post(f"{REDIS_URL}/set/churned/{val}", headers={"Authorization": f"Bearer {REDIS_TOKEN}"}, timeout=5); return
        with open("churned.json","w") as f: json.dump(d,f)
    except Exception as e: print("Save churned error", e)

def load_codes():
    try:
        if REDIS_URL and REDIS_TOKEN:
            r = requests.get(f"{REDIS_URL}/get/codes", headers={"Authorization": f"Bearer {REDIS_TOKEN}"}, timeout=5).json()
            if r.get("result"): return json.loads(r["result"])
            return {}
        with open("codes.json") as f: return json.load(f)
    except: return {}

def save_codes(d):
    try:
        if REDIS_URL and REDIS_TOKEN:
            val = urllib.parse.quote(json.dumps(d))
            requests.post(f"{REDIS_URL}/set/codes/{val}", headers={"Authorization": f"Bearer {REDIS_TOKEN}"}, timeout=5); return
        with open("codes.json","w") as f: json.dump(d,f)
    except Exception as e: print("Save code error", e)

def gen_code():
    return "D98-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=6))

def get_days(plan):
    if not plan: return 7
    m = re.search(r"(\d+)\s*Days", plan)
    if m: return int(m.group(1))
    if "1 Week" in plan: return 7
    if "1 Month" in plan: return 30
    return 7

def get_groups_for_vip(vip_key):
    g = {"gold": [os.environ.get("GOLD_CHANNEL_ID")], "single": [os.environ.get("SINGLE_CHANNEL_ID")], "classic": [os.environ.get("CLASSIC_CHANNEL_ID")], "all": [os.environ.get("GOLD_CHANNEL_ID"), os.environ.get("SINGLE_CHANNEL_ID"), os.environ.get("CLASSIC_CHANNEL_ID")]}
    return [x for x in g.get(vip_key,[]) if x]

def format_client(info, chat_id):
    username = info.get("username") if isinstance(info, dict) else None
    if username: return f"@{username} (`{chat_id}`)"
    return f"`{chat_id}`"

def verify_usdt(tx_hash, min_amount_usdt):
    tx_hash = (tx_hash or "").strip().lower()
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Accept": "application/json"}
    # 1) TRONGRID official
    try:
        r = requests.get(f"https://api.trongrid.io/v1/transactions/{tx_hash}/events", headers=headers, timeout=15)
        print("TronGrid status:", r.status_code, r.text[:500], flush=True)
        if r.status_code == 200:
            events = r.json().get("data", [])
            for e in events:
                if e.get("contract_address") != "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t": continue
                if e.get("event_name") != "Transfer": continue
                result = e.get("result", {})
                amount = int(result.get("value", 0)) / 1000000
                print(f"USDT event to={result.get('to')} amount={amount}", flush=True)
                if amount < min_amount_usdt - 1:
                    return False, f"Amount too low: got {amount} USDT, need {min_amount_usdt} USDT"
                # strict destination check via Tronscan
                try:
                    r2 = requests.get(f"https://apilist.tronscanapi.com/api/transaction-info?hash={tx_hash}", headers=headers, timeout=15)
                    print("Tronscan status:", r2.status_code, r2.text[:500], flush=True)
                    if r2.status_code == 200:
                        j = r2.json()
                        transfers = j.get("tokenTransferInfo", []) or j.get("trc20TransferInfo", [])
                        for t in transfers:
                            if t.get("to_address") == USDT:
                                amt2 = int(t.get("amount", 0)) / 1000000
                                if amt2 >= min_amount_usdt - 1:
                                    return True, f"Verified {amt2} USDT"
                        if transfers:
                            return False, "No USDT sent to our wallet in this TX"
                except Exception as ex:
                    print("Tronscan check error", ex, flush=True)
                return True, f"Verified {amount} USDT (TronGrid)"
            if events:
                return False, "No USDT transfer in this TX"
    except Exception as e:
        print("TronGrid verify error", e, flush=True)
    # 2) TRONSCAN fallback
    try:
        r = requests.get(f"https://apilist.tronscanapi.com/api/transaction-info?hash={tx_hash}", headers=headers, timeout=15)
        print("Tronscan fallback:", r.status_code, r.text[:500], flush=True)
        if r.status_code != 200:
            return False, f"Blockchain API error {r.status_code}, contact Admin @daily98admin"
        j = r.json()
        if j.get("contractRet") not in ("SUCCESS", None) and not j.get("confirmed"):
            return False, "Transaction not confirmed yet, wait 1 minute and resend hash"
        transfers = j.get("tokenTransferInfo", []) or j.get("trc20TransferInfo", [])
        for t in transfers:
            if t.get("to_address") == USDT and t.get("tokenAbbr", "USDT") == "USDT":
                amount = int(t.get("amount", 0)) / 1000000
                if amount >= min_amount_usdt - 1:
                    return True, f"Verified {amount} USDT"
                return False, f"Amount too low: got {amount} USDT, need {min_amount_usdt} USDT"
        return False, "No USDT sent to our wallet in this TX"
    except Exception as e:
        print("Verify error", e, flush=True)
        return False, f"Could not check blockchain: {e}"

def grant_vip(chat_id, vip_key, plan, days, source="CODE", username=""):
    expiry = datetime.datetime.now() + datetime.timedelta(days=days)
    subs = load_subs()
    existing_username = subs.get(str(chat_id), {}).get("username", "")
    final_username = username or existing_username or user_state.get(chat_id, {}).get("username", "")
    subs[str(chat_id)] = {"vip": vip_key, "plan": plan, "expiry": expiry.isoformat(), "reminded": False, "notified_30min": False, "username": final_username, "groups": get_groups_for_vip(vip_key), "paid_at": datetime.datetime.now().isoformat(), "source": source, "eur": get_price(plan)}
    save_subs(subs)
    links_text = ""
    for gid in get_groups_for_vip(vip_key):
        r = api("createChatInviteLink", {"chat_id": int(gid), "member_limit": 1, "expire_date": int(expiry.timestamp())})
        if r.get("result"): links_text += r["result"]["invite_link"] + "\n"
    if not links_text: links_text = "Contact admin for link - bot must be admin in channel"
    send(chat_id, f"✅ *Payment Approved!* Welcome 👑\n\nPlan: *{plan}*\nExpires: *{expiry.strftime('%d %b %Y')}* ({days} days)\n\n👉 *JOIN VIP CHANNEL HERE:*\n{links_text}\n\nYou'll get a reminder 1 day before expiry.\n\n👇 Click /start to view menu")
    return expiry

def notify_code_redeemed(code, chat_id, username, info, expiry):
    vip_name = VIPS.get(info.get("vip", ""), {}).get("name", info.get("vip", "VIP"))
    now_str = datetime.datetime.now().strftime('%d %b %Y - %H:%M')
    exp_str = expiry.strftime('%d %b %Y - %H:%M')
    user_str = f"@{username} (`{chat_id}`)" if username else f"`{chat_id}`"
    send(ADMIN_ID, f"🎟️ *CODE REDEEMED*\n\n📅 Date: {now_str}\n👤 Client: {user_str}\n🎫 VIP: {vip_name}\n⏳ Duration: {info.get('days')} Days\n📋 Plan: {info.get('plan')}\n💰 Value: €{get_price(info.get('plan',''))}\n🔑 Code: `{code}`\n📅 Expires: {exp_str}")

def auto_approve(chat_id, username=""):
    s = user_state.get(chat_id, {})
    vip_key = s.get("vip", "gold"); plan = s.get("plan", ""); days = get_days(plan)
    grant_vip(chat_id, vip_key, plan, days, "USDT", username=username or s.get("username", ""))
    send(ADMIN_ID, f"🤖 *AUTO-APPROVED USDT*\nUser: @{username} ({chat_id})\nPlan: {plan}\nTX: {s.get('usdt_tx','')}\nScreenshot was sent")

def show_status(chat_id):
    subs = load_subs(); info = subs.get(str(chat_id))
    if not info:
        send(chat_id, "📊 *YOUR STATUS*\n\n❌ You are not in VIP yet.\n\nTap 📋 Plans to join.\n\n👇 Click /start to view menu"); return
    exp = datetime.datetime.fromisoformat(info["expiry"]); left = (exp - datetime.datetime.now()).days
    send(chat_id, f"📊 *YOUR STATUS*\n\n✅ Active VIP\nPlan: *{info['plan']}*\nExpires: *{exp.strftime('%d %b %Y')}*\nDays Left: *{left} days*\n\nTap 📋 Plans to renew.\n\n👇 Click /start to view menu")

user_state = {}

def handle_update(upd):
    if "message" in upd:
        msg = upd["message"]; chat_id = msg["chat"]["id"]
        text = (msg.get("text", "") or "").strip()
        if not text and msg.get("caption"): text = msg.get("caption", "").strip()
        username = msg["from"].get("username", "")
        if chat_id not in user_state: user_state[chat_id] = {}
        if username: user_state[chat_id]["username"] = username
        track_user(chat_id, username)
        has_photo = "photo" in msg; has_doc = "document" in msg
        is_admin = str(chat_id) == str(ADMIN_ID)
        if text in ["📋 Plans", "Plans"]:
            user_state[chat_id] = {"username": username} if username else {}
            send_with_bottom_menu(chat_id, WELCOME, vip_keyboard()); return
        if text in ["📊 Status", "Status"]:
            show_status(chat_id); return
        if text in ["🎟️ Redeem Code", "Redeem Code"]:
            user_state[chat_id] = {"awaiting_code": True, "username": username}
            send(chat_id, REDEEM_TEXT, [[{"text": "⬅️ Back to Menu", "callback_data": "back_vips"}]]); return
        if text in ["📚 Archives", "Archives"]:
            send(chat_id, ARCHIVES_TEXT, [[{"text": "📚 Open VIP Archives", "url": ARCHIVES_LINK}], [{"text": "👑 Join VIP Now", "callback_data": "back_vips"}]]); return
        if text in ["🆘 Support", "Support"]:
            send(chat_id, HELP_TEXT, [[{"text": "💬 Chat Admin Directly", "url": f"https://t.me/{ADMIN_USERNAME}"}]]); return
        if text == "/paypal_test" and is_admin:
            tok, err = paypal_get_token_debug()
            if tok: send(chat_id, f"✅ *PayPal CONNECTED!*\nMODE={PAYPAL_MODE}\nAPI={PAYPAL_API}\nToken starts: {tok[:10]}...")
            else: send(chat_id, f"❌ *PayPal FAILED:*\n{err}"); return
        if text == "/fix_old_codes" and is_admin:
            subs = load_subs(); codes = load_codes()
            fixed_subs = 0; fixed_codes = 0; details = ""
            for uid, info in list(subs.items()):
                old_eur = info.get("eur", 0) or 0
                old_plan = info.get("plan", "")
                is_code_like = info.get("source") == "CODE" or "(CODE)" in old_plan
                if is_code_like and (old_eur == 0 or "€" not in old_plan or "(CODE)" in old_plan):
                    vip_key = info.get("vip", "gold")
                    days = get_days(old_plan)
                    if days == 7 and "7 Days" not in old_plan and "1 Week" not in old_plan:
                        for c, ci in codes.items():
                            if str(ci.get("used_by")) == str(uid):
                                days = ci.get("days", days)
                                break
                    new_plan = get_code_plan(vip_key, days)
                    new_eur = get_price(new_plan)
                    if new_eur > 0:
                        info["plan"] = new_plan
                        info["eur"] = new_eur
                        info["source"] = "CODE"
                        subs[uid] = info
                        fixed_subs += 1
                        details += f"SUB @{info.get('username','')} - {vip_key} {days}d -> {new_plan}\n"
            for c, ci in list(codes.items()):
                old_plan = ci.get("plan", "")
                if get_price(old_plan) == 0 or "€" not in old_plan:
                    vip_key = ci.get("vip", "gold")
                    days = ci.get("days", get_days(old_plan))
                    new_plan = get_code_plan(vip_key, days)
                    if get_price(new_plan) > 0:
                        ci["plan"] = new_plan
                        codes[c] = ci
                        fixed_codes += 1
                        details += f"CODE {c} - {vip_key} {days}d -> {new_plan}\n"
            if fixed_subs > 0: save_subs(subs)
            if fixed_codes > 0: save_codes(codes)
            send(chat_id, f"✅ *BACKFILL v2 DONE - ALL VIPs*\n\nFixed Subs: {fixed_subs}\nFixed Codes: {fixed_codes}\n\n{details if details else 'No €0 CODE subs/codes found.'}\n\nRefresh dashboard to see new values.")
            return
        if text.startswith("/gencode") and is_admin:
            parts = text.split()
            if len(parts) < 3: send(chat_id, "Usage:\n`/gencode gold 3`\n`/gencode gold 7`\n`/gencode all 30`"); return
            vip_key = parts[1].lower()
            try: days = int(parts[2])
            except: days = 7
            if vip_key not in VIPS: send(chat_id, "❌ VIP must be: gold / single / classic / all"); return
            code = gen_code(); codes = load_codes()
            real_plan = get_code_plan(vip_key, days)
            codes[code] = {"vip": vip_key, "days": days, "plan": real_plan, "used": False, "used_by": None, "created": datetime.datetime.now().isoformat()}
            save_codes(codes)
            send(chat_id, f"✅ *CODE GENERATED*\n\nCode: `{code}`\nVIP: {VIPS[vip_key]['name']}\nPlan: {real_plan}\nValue: €{get_price(real_plan)}\nDuration: {days} days\n\n📩 *SEND THIS TO MEMBER:*\n\n👑 *Your Daily98 VIP Code is Ready!*\n\n🎟️ Code: `{code}`\n🎫 VIP: {VIPS[vip_key]['name']}\n⏳ Duration: {days} days\n\n*How to Redeem:*\n1️⃣ Open @daily98\\_payments\\_bot\n2️⃣ Tap /start\n3️⃣ Tap 🎟️ *Redeem Code*\n4️⃣ Paste your code and send\n\n✅ You will get your VIP link instantly!"); return
        if text.startswith("/codes") and is_admin:
            codes = load_codes()
            if not codes: send(chat_id, "No codes yet. Use /gencode"); return
            txt = "🎟️ *ALL CODES:*\n\n"
            for c, info in codes.items():
                status = "✅ USED" if info.get("used") else "🟢 ACTIVE"
                txt += f"`{c}` - {info['vip']} {info['days']}d - {info.get('plan','')} - €{get_price(info.get('plan',''))} - {status}\n"
            send(chat_id, txt); return
        if text == "/start":
            user_state[chat_id] = {"username": username} if username else {}
            send_with_bottom_menu(chat_id, WELCOME, vip_keyboard())
        elif text == "/help":
            send(chat_id, HELP_TEXT, [[{"text": "💬 Chat Admin Directly", "url": f"https://t.me/{ADMIN_USERNAME}"}, {"text": "⬅️ Back to Menu", "callback_data": "back_vips"}]])
        elif text == "/status": show_status(chat_id)
        elif text.startswith("/redeem"):
            parts = text.split()
            if len(parts) >= 2:
                code = parts[1].upper().strip(); codes = load_codes(); info = codes.get(code)
                if not info: send(chat_id, "❌ Invalid code.\n\n👇 Click /start to view menu"); return
                if info.get("used"): send(chat_id, "❌ This code was already used.\n\n👇 Click /start to view menu"); return
                info["used"] = True; info["used_by"] = chat_id; save_codes(codes)
                expiry = grant_vip(chat_id, info["vip"], info["plan"], info["days"], "CODE", username=username)
                notify_code_redeemed(code, chat_id, username, info, expiry); return
            else:
                user_state[chat_id] = {"awaiting_code": True, "username": username}
                send(chat_id, REDEEM_TEXT, [[{"text": "⬅️ Back to Menu", "callback_data": "back_vips"}]])
        elif text.startswith("/"): pass
        elif user_state.get(chat_id, {}).get("awaiting_code"):
            code = text.upper().strip().split()[0]; codes = load_codes(); info = codes.get(code)
            if not info: send(chat_id, "❌ Invalid code. Try again or contact Admin @daily98admin\n\n👇 Click /start to view menu"); return
            if info.get("used"): send(chat_id, "❌ This code was already used."); user_state[chat_id] = {"username": username}; return
            info["used"] = True; info["used_by"] = chat_id; save_codes(codes)
            user_state[chat_id] = {"username": username}
            expiry = grant_vip(chat_id, info["vip"], info["plan"], info["days"], "CODE", username=username)
            notify_code_redeemed(code, chat_id, username, info, expiry)
        elif user_state.get(chat_id, {}).get("awaiting_hash"):
            s = user_state.get(chat_id, {})
            if has_photo:
                api("forwardMessage", {"chat_id": ADMIN_ID, "from_chat_id": chat_id, "message_id": msg["message_id"]})
                s["usdt_screenshot"] = True
                send(ADMIN_ID, f"📸 USDT Screenshot from @{username} ({chat_id}) Plan: {s.get('plan')}")
                if s.get("usdt_tx"):
                    send(chat_id, "✅ Screenshot received! Checking your TX Hash now...")
                    need, _, _ = get_usdt_price(s.get("plan", "")); ok, detail = verify_usdt(s["usdt_tx"], need)
                    if ok: s["awaiting_hash"] = False; auto_approve(chat_id, username)
                    else: send(chat_id, f"❌ *Not Verified:* {detail}\n\n👇 Click /start to view menu")
                else: send(chat_id, "✅ Screenshot received! 📸\n\nNow send your *Transaction Hash (TXID)*")
                return
            tx = text.split()[0] if text else ""
            if len(tx) != 64: send(chat_id, "❌ That doesn't look like a TX Hash. It should be 64 characters long.\n\n👇 Click /start to view menu"); return
            s["usdt_tx"] = tx
            if not s.get("usdt_screenshot"): send(chat_id, "✅ TX Hash received! 🔍\n\nNow send your *Screenshot*"); return
            send(chat_id, "🔍 Both received! Checking blockchain...")
            need, _, _ = get_usdt_price(s.get("plan", "")); ok, detail = verify_usdt(tx, need)
            if ok: s["awaiting_hash"] = False; auto_approve(chat_id, username)
            else: send(chat_id, f"❌ *Not Verified:* {detail}\n\nNeed {need} USDT\n\n👇 Click /start to view menu")
        else:
            s = user_state.get(chat_id, {})
            if not s.get("vip") or not s.get("plan") or not s.get("payment"):
                if text.lower() in ["hi", "hello", "hey", "how you doing", "how are you"] or len(text) < 20:
                    send_with_bottom_menu(chat_id, "👋 Hi! Welcome to Daily98 👑\n\n👇 Click /start to view menu\n\nThen tap 📋 Plans to choose your VIP plan to get started.\n\nContact Admin for Help @daily98admin")
                else:
                    send_with_bottom_menu(chat_id, "👋 Hi! To join VIP, click /start first.\n\n👇 Click /start to view menu\n\nThen tap 📋 Plans, choose plan, then pay.\n\nIf you already paid, please send your payment SCREENSHOT here after choosing your plan.\n\nContact Admin for Help @daily98admin")
                return
            pay_method = s.get("payment", ""); caption = msg.get("caption", "") or ""
            if pay_method in ["skrill", "bank"] and not has_photo and not has_doc:
                send(chat_id, "📸 Please send a *SCREENSHOT / PHOTO* of your payment, not just text.\n\nText alone can't be verified.\n\nSend your screenshot here 👇\n\n👇 Click /start to view menu"); return
            if pay_method in ["mobile", "wu"] and not has_photo and not has_doc:
                if len(text) < 5 or text.lower() in ["hi", "hello", "hey", "how you doing", "done", "paid", "i have paid", "i paid", "i've paid"]:
                    send(chat_id, "📱 For Mobile Money / WU, please send:\n\n• Your *M-Pesa Code* or *MTCN*\n• OR a *Screenshot* of payment\n\nExample: `QJ7X...` or MTCN number\n\n👇 Click /start to view menu"); return
            vip = VIPS.get(s.get("vip", ""), {})
            api("forwardMessage", {"chat_id": ADMIN_ID, "from_chat_id": chat_id, "message_id": msg["message_id"]})
            send(ADMIN_ID, f"💰 *NEW PAYMENT*\nUser: @{username} ({chat_id})\nVIP: {vip.get('name','Unknown')}\nPlan: {s.get('plan')}\nMethod: {s.get('payment')}\nProof: {caption or text}", approve_keyboard(chat_id))
            send(chat_id, "📩 Proof received! Admin will approve you shortly.\n\n👇 Click /start to view menu")
    if "callback_query" in upd:
        cb = upd["callback_query"]; chat_id = cb["message"]["chat"]["id"]; msg_id = cb["message"]["message_id"]; data = cb["data"]; username_cb = cb["from"].get("username", "")
        if chat_id not in user_state: user_state[chat_id] = {}
        if username_cb: user_state[chat_id]["username"] = username_cb
        api("answerCallbackQuery", {"callback_query_id": cb["id"]})
        if data == "redeem":
            user_state[chat_id] = {"awaiting_code": True, "username": username_cb or user_state[chat_id].get("username", "")}
            edit(chat_id, msg_id, REDEEM_TEXT, [[{"text": "⬅️ Back to Menu", "callback_data": "back_vips"}]])
        elif data == "archives":
            edit(chat_id, msg_id, ARCHIVES_TEXT, [[{"text": "📚 Open VIP Archives", "url": ARCHIVES_LINK}], [{"text": "👑 Join VIP Now", "callback_data": "back_vips"}], [{"text": "⬅️ Back to Menu", "callback_data": "back_vips"}]])
        elif data == "help":
            edit(chat_id, msg_id, HELP_TEXT, [[{"text": "💬 Chat Admin Directly", "url": f"https://t.me/{ADMIN_USERNAME}"}, {"text": "⬅️ Back to Menu", "callback_data": "back_vips"}]])
        elif data == "back_vips":
            user_state[chat_id] = {"username": username_cb or user_state[chat_id].get("username", "")}
            edit(chat_id, msg_id, WELCOME, vip_keyboard())
        elif data.startswith("back_plans_"):
            vip_key = data.split("_")[2]; vip = VIPS[vip_key]
            txt = f"{vip.get('bold', vip['name'])}\n{vip['desc']}\n\n💰 *PRICE LIST:*\n"
            for p in vip["plans"]: txt += f"• {p}\n"
            txt += "\nChoose duration:\n\n👇 Click /start to view menu"; edit(chat_id, msg_id, txt, plans_keyboard(vip_key))
        elif data.startswith("vip_"):
            vip_key = data.split("_")[1]; prev_username = user_state.get(chat_id, {}).get("username", username_cb)
            user_state[chat_id] = {"vip": vip_key, "username": prev_username}; vip = VIPS[vip_key]
            txt = f"{vip.get('bold', vip['name'])}\n{vip['desc']}\n\n💰 *PRICE LIST:*\n"
            for p in vip["plans"]: txt += f"• {p}\n"
            txt += "\nChoose duration:\n\n👇 Click /start to view menu"; edit(chat_id, msg_id, txt, plans_keyboard(vip_key))
        elif data.startswith("plan_"):
            _, vip_key, idx = data.split("_"); idx = int(idx); plan = VIPS[vip_key]["plans"][idx]
            prev_username = user_state.get(chat_id, {}).get("username", username_cb)
            user_state[chat_id] = {"vip": vip_key, "plan": plan, "plan_idx": idx, "username": prev_username}
            edit(chat_id, msg_id, f"✅ You selected:\n{VIPS[vip_key].get('bold', VIPS[vip_key]['name'])}\n*{plan}*\n\nChoose Payment Method:\n\n👇 Click /start to view menu", pay_keyboard(vip_key, idx))
        elif data.startswith("pay_"):
            pay_key = data.split("_")[1]
            if chat_id in user_state:
                user_state[chat_id]["payment"] = pay_key; user_state[chat_id]["awaiting_hash"] = (pay_key == "usdt"); user_state[chat_id]["usdt_screenshot"] = False; user_state[chat_id]["usdt_tx"] = ""
            vip_key = user_state.get(chat_id, {}).get("vip", "gold"); plan_idx = user_state.get(chat_id, {}).get("plan_idx", 0); plan = user_state.get(chat_id, {}).get("plan", "")
            if pay_key == "usdt":
                send_qr(chat_id, f"{usdt_text(plan)}\n\n👇 *Now send BOTH: Screenshot + TXID*", [[{"text": "⬅️ Back to Payment Methods", "callback_data": f"back_to_pay_{vip_key}_{plan_idx}"}]])
            elif pay_key == "paypal":
                res = paypal_create_invoice(chat_id, vip_key, plan_idx, username=user_state.get(chat_id, {}).get("username", username_cb))
                if not res or not res.get("approve_url"):
                    err = res.get("error", "Unknown") if isinstance(res, dict) else "Unknown"
                    edit(chat_id, msg_id, f"❌ PayPal invoice failed.\n\nDebug: {err}\n\nContact Admin @daily98admin.\n\nOr use USDT / Card.\n\n👇 Click /start to view menu", [[{"text": "⬅️ Back to Payment Methods", "callback_data": f"back_to_pay_{vip_key}_{plan_idx}"}]])
                else:
                    edit(chat_id, msg_id, f"🅿️ *PAYPAL - AUTO*\n\nPlan: *{plan}*\nAmount: *${res['usd']:.2f} USD* (€{res['eur']})\n\n👇 *Tap below to pay:*\nHave PayPal? Use PayPal button.\nNo PayPal? Use 💳 Pay by Card button above instead - that's true card, no account.\n\nAfter payment, bot will auto-approve you in seconds.\n\n👇 Click /start to view menu", [[{"text": f"🅿️ Pay ${res['usd']:.2f} on PayPal - Card or PayPal", "url": res["approve_url"]}], [{"text": "⬅️ Back to Payment Methods", "callback_data": f"back_to_pay_{vip_key}_{plan_idx}"}]])
            else:
                edit(chat_id, msg_id, f"{PAYMENTS[pay_key]}\n\nAfter paying, send your proof here.\n\n👇 Click /start to view menu", [[{"text": "⬅️ Back to Payment Methods", "callback_data": f"back_to_pay_{vip_key}_{plan_idx}"}]])
        elif data.startswith("back_to_pay_"):
            parts = data.split("_"); vip_key = parts[3]; plan_idx = int(parts[4]) if len(parts) > 4 else 0
            s = user_state.get(chat_id, {}); plan = s.get("plan", "")
            edit_back_to_pay(chat_id, msg_id, f"✅ You selected:\n{VIPS[vip_key].get('bold', VIPS[vip_key]['name'])}\n*{plan}*\n\nChoose Payment Method:\n\n👇 Click /start to view menu", pay_keyboard(vip_key, plan_idx))
        elif data.startswith("approve_"):
            tid = int(data.split("_")[1]); s = user_state.get(tid, {}); vip_key = s.get("vip","gold"); plan = s.get("plan",""); days = get_days(plan)
            subs_tmp = load_subs(); uname = s.get("username", "") or subs_tmp.get(str(tid), {}).get("username", "")
            grant_vip(tid, vip_key, plan, days, "MANUAL", username=uname)
            edit(chat_id, msg_id, f"✅ Approved! Expires {(datetime.datetime.now()+datetime.timedelta(days=days)).strftime('%d %b %Y')}")
        elif data.startswith("decline_"):
            tid = int(data.split("_")[1]); send(tid, "❌ Payment not confirmed. Please contact admin.\n\n👇 Click /start to view menu"); edit(chat_id, msg_id, "❌ Declined!")

def poll():
    offset = 0; print("Bot polling started...", flush=True)
    while True:
        try:
            r = requests.get(f"{BASE}/getUpdates", params={"offset": offset, "timeout": 30}, timeout=35).json()
            for upd in r.get("result", []):
                offset = upd["update_id"] + 1; handle_update(upd)
        except Exception as e: print("Poll error", e, flush=True); time.sleep(3)

def checker():
    while True:
        try:
            subs = load_subs(); now = datetime.datetime.now(); changed = False
            for uid, info in list(subs.items()):
                exp = datetime.datetime.fromisoformat(info["expiry"]); seconds_left = (exp - now).total_seconds()
                vip_name = VIPS.get(info.get("vip", ""), {}).get("name", info.get("vip", "VIP")); client_str = format_client(info, uid)
                if not info.get("notified_30min") and 0 < seconds_left <= 1800:
                    send(ADMIN_ID, f"⚠️ *VIP EXPIRING IN 30 MIN*\n\n👤 Client: {client_str}\n🎫 VIP: {vip_name}\n📋 Plan: {info.get('plan')}\n⏰ Expires: {exp.strftime('%d %b %Y %H:%M')}")
                    info["notified_30min"] = True; changed = True
                if not info.get("reminded") and seconds_left < 86400 and seconds_left > 0:
                    send(int(uid), f"⏰ *Reminder:* Your VIP expires *TOMORROW* ({exp.strftime('%d %b %Y')}). Renew now to stay in VIP!\n\n👇 Click /start to view menu"); info["reminded"] = True; changed = True
                if now > exp:
                    for gid in info.get("groups",[]):
                        api("banChatMember", {"chat_id": int(gid), "user_id": int(uid)}); api("unbanChatMember", {"chat_id": int(gid), "user_id": int(uid)})
                    churned = load_churned()
                    churned.append({"chat_id": uid, "username": info.get("username",""), "vip": info.get("vip",""), "plan": info.get("plan",""), "eur": info.get("eur") or get_price(info.get("plan","")), "paid_at": info.get("paid_at",""), "expiry": info.get("expiry",""), "churned_at": now.isoformat(), "month": now.strftime("%Y-%m"), "source": info.get("source","")})
                    save_churned(churned)
                    send(int(uid), "❌ Your VIP has expired and you've been removed. Message admin to renew.\n\n👇 Click /start to view menu")
                    send(ADMIN_ID, f"❌ *VIP REMOVED*\n👤 Client: {client_str}\n🎫 VIP: {vip_name}\n📋 Plan: {info.get('plan')}\nExpired and removed from VIP.")
                    del subs[uid]; changed = True
            if changed: save_subs(subs)
        except Exception as e: print("Checker error", e, flush=True)
        time.sleep(300)

app = Flask(__name__)
@app.route("/")
def home(): return "Bot is running!"

@app.route("/admin")
def admin_dashboard():
    if request.args.get("key") != DASH_KEY:
        return "❌ Unauthorized - wrong key", 403
    subs = load_subs(); users = load_users(); codes = load_codes(); churned = load_churned()
    now = datetime.datetime.now()
    total_users = len(users)
    paid_ids = set(str(uid) for uid in subs.keys()) | set(str(c.get("chat_id")) for c in churned if c.get("chat_id"))
    total_paid = len(paid_ids)
    active = 0; expired_soon = 0; revenue = 0; revenue_cash = 0; revenue_code_value = 0; today_paid = 0
    by_vip = {"gold": 0, "single": 0, "classic": 0, "all": 0}
    by_vip_rev = {"gold": 0, "single": 0, "classic": 0, "all": 0}
    rows = ""
    for uid, info in sorted(subs.items(), key=lambda x: x[1].get("paid_at",""), reverse=True):
        try: exp = datetime.datetime.fromisoformat(info["expiry"])
        except: exp = now
        is_active = exp > now
        if is_active: active += 1
        if (exp - now).total_seconds() < 86400 and is_active: expired_soon += 1
        eur = info.get("eur") or get_price(info.get("plan",""))
        revenue += eur
        if info.get("source") == "CODE":
            revenue_code_value += eur
        else:
            revenue_cash += eur
        by_vip[info.get("vip","")] = by_vip.get(info.get("vip",""),0)+1; by_vip_rev[info.get("vip","")] = by_vip_rev.get(info.get("vip",""),0)+eur
        paid_at = info.get("paid_at","")[:10]
        if paid_at == now.strftime("%Y-%m-%d"): today_paid += 1
        uname = info.get("username","")
        status = "🟢 ACTIVE" if is_active else "🔴 EXPIRED"
        rows += f"<tr><td>@{uname}</td><td>{uid}</td><td>{info.get('vip','')}</td><td>{info.get('plan','')}</td><td>€{eur}</td><td>{paid_at}</td><td>{exp.strftime('%d %b %Y')}</td><td>{status}</td><td>{info.get('source','')}</td></tr>"
    for c in churned:
        eur = c.get("eur") or get_price(c.get("plan",""))
        revenue += eur
        if c.get("source") == "CODE":
            revenue_code_value += eur
        else:
            revenue_cash += eur
        by_vip[c.get("vip","")] = by_vip.get(c.get("vip",""),0)+1; by_vip_rev[c.get("vip","")] = by_vip_rev.get(c.get("vip",""),0)+eur
        if str(c.get("paid_at",""))[:10] == now.strftime("%Y-%m-%d"): today_paid += 1
    never_paid = max(total_users - total_paid, 0)
    conv = round((total_paid/total_users*100) if total_users else 0, 1)
    this_month = now.strftime("%Y-%m")
    last_month = (now.replace(day=1) - datetime.timedelta(days=1)).strftime("%Y-%m")
    churn_this = [c for c in churned if c.get("month") == this_month]
    churn_last = [c for c in churned if c.get("month") == last_month]
    churn_value_this = sum(c.get("eur",0) or 0 for c in churn_this)
    churn_rate = round((len(churn_this) / (active + len(churn_this)) * 100) if (active + len(churn_this)) else 0, 1)
    churn_rows = ""
    for c in sorted(churned, key=lambda x: x.get("churned_at",""), reverse=True):
        churn_rows += f"<tr><td>@{c.get('username','')}</td><td>{c.get('chat_id','')}</td><td>{c.get('vip','')}</td><td>{c.get('plan','')}</td><td>€{c.get('eur',0)}</td><td>{c.get('month','')}</td><td>{str(c.get('churned_at',''))[:10]}</td></tr>"
    html = f"""
    <html><head><title>Daily98 Admin Dashboard</title><meta name='viewport' content='width=device-width, initial-scale=1'>
    <style>body{{font-family:Arial;background:#111;color:#fff;padding:20px}}h1{{color:#FFD700}}.cards{{display:flex;gap:12px;flex-wrap:wrap}}.card{{background:#222;padding:16px;border-radius:12px;min-width:160px}} .card b{{font-size:28px;color:#FFD700}} table{{width:100%;border-collapse:collapse;margin-top:20px;background:#222}} th,td{{padding:10px;border-bottom:1px solid #444;text-align:left;font-size:13px}} th{{color:#FFD700}} input{{padding:8px;width:300px;border-radius:8px;border:0}} </style></head>
    <body><h1>👑 Daily98 - Admin Dashboard</h1><p>Updated: {now.strftime('%d %b %Y %H:%M')} | <a href='/admin?key={DASH_KEY}' style='color:#FFD700'>Refresh</a></p>
    <div class='cards'>
    <div class='card'>Total Started Bot<br><b>{total_users}</b></div>
    <div class='card'>Total Paid (All Time)<br><b>{total_paid}</b><br>{active} active + {len(churned)} churned</div>
    <div class='card'>Active VIP Now<br><b>{active}</b></div>
    <div class='card'>Expiring in 24h<br><b>{expired_soon}</b></div>
    <div class='card'>Never Paid<br><b>{never_paid}</b></div>
    <div class='card'>Conversion<br><b>{conv}%</b></div>
    <div class='card'>Total Cash Revenue (All Time)<br><b>€{revenue_cash}</b></div>
    <div class='card'>Code Value Issued (All Time)<br><b>€{revenue_code_value}</b></div>
    <div class='card'>Total Value (Cash + Codes)<br><b>€{revenue}</b></div>
    <div class='card'>Paid Today<br><b>{today_paid}</b></div>
    <div class='card'>🔴 Churned This Month ({this_month})<br><b>{len(churn_this)}</b><br>€{churn_value_this} lost</div>
    <div class='card'>Churned Last Month ({last_month})<br><b>{len(churn_last)}</b></div>
    <div class='card'>Total Churned<br><b>{len(churned)}</b></div>
    <div class='card'>Churn Rate This Month<br><b>{churn_rate}%</b></div>
    </div>
    <h2>💰 Revenue by Plan (All Time)</h2>
    <div class='cards'>
    <div class='card'>🥇 GOLD<br><b>{by_vip.get('gold',0)} clients</b><br>€{by_vip_rev.get('gold',0)}</div>
    <div class='card'>🥈 SINGLE<br><b>{by_vip.get('single',0)} clients</b><br>€{by_vip_rev.get('single',0)}</div>
    <div class='card'>🥉 CLASSIC<br><b>{by_vip.get('classic',0)} clients</b><br>€{by_vip_rev.get('classic',0)}</div>
    <div class='card'>🔥 ALL 3<br><b>{by_vip.get('all',0)} clients</b><br>€{by_vip_rev.get('all',0)}</div>
    </div>
    <h2>📋 Active Paid Clients</h2>
    <input id='s' placeholder='Search username / ID / plan...' onkeyup="let q=this.value.toLowerCase();document.querySelectorAll('tbody tr').forEach(r=>r.style.display=r.innerText.toLowerCase().includes(q)?'':'none')">
    <table><thead><tr><th>Username</th><th>Chat ID</th><th>VIP</th><th>Plan</th><th>Paid €</th><th>Paid Date</th><th>Expiry</th><th>Status</th><th>Source</th></tr></thead><tbody>{rows}</tbody></table>
    <h2>🔴 Churned Members (Auto Monthly)</h2>
    <table><thead><tr><th>Username</th><th>Chat ID</th><th>VIP</th><th>Plan</th><th>Value €</th><th>Month</th><th>Churned Date</th></tr></thead><tbody>{churn_rows}</tbody></table>
    </body></html>
    """
    return html

@app.route("/paypal-webhook", methods=["POST"])
def paypal_webhook():
    try:
        data = request.get_json(force=True) or {}
        event = data.get("event_type", ""); resource = data.get("resource", {}); pending = load_pending()
        if event in ["CHECKOUT.ORDER.APPROVED", "PAYMENT.CAPTURE.COMPLETED", "CHECKOUT.ORDER.COMPLETED"]:
            ref = ""; paypal_order_id = resource.get("id", "")
            if "purchase_units" in resource:
                for pu in resource["purchase_units"]: ref = pu.get("reference_id", "")
            if not ref: ref = resource.get("invoice_id", "") or resource.get("custom_id", "")
            target = None; target_key = None
            for k, v in pending.items():
                if k == ref or v.get("paypal_id") == paypal_order_id: target = v; target_key = k; break
            if not target: return "OK", 200
            if event == "CHECKOUT.ORDER.APPROVED":
                token = paypal_get_token()
                if token and target.get("paypal_id"):
                    cap = requests.post(f"{PAYPAL_API}/v2/checkout/orders/{target['paypal_id']}/capture", headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"}, json={}, timeout=10).json()
                    if cap.get("status") != "COMPLETED": return "OK", 200
            chat_id = target["chat_id"]; vip_key = target["vip"]; plan = target["plan"]; days = get_days(plan)
            grant_vip(chat_id, vip_key, plan, days, "PAYPAL-AUTO", username=target.get("username", ""))
            send(ADMIN_ID, f"🤖 *PAYPAL AUTO-APPROVED*\nUser: @{target.get('username','')} ({chat_id})\nPlan: {plan}\nAmount: ${target.get('usd')} / €{target.get('eur')}\nEvent: {event}")
            if target_key: del pending[target_key]; save_pending(pending)
        return "OK", 200
    except Exception as e: print("PayPal webhook error", e, flush=True); return "OK", 200

if __name__ == "__main__":
    threading.Thread(target=poll, daemon=True).start()
    threading.Thread(target=checker, daemon=True).start()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
