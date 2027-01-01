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
NGN_RATE = 1388
NGN_BANK = "9 Payment Service bank (9PSB)"
NGN_ACCOUNT = "6515602300"
NGN_NAME = "Duru Anthony FLW"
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
    ("all", 0): "https://premiumpay.pro/o/new_year_offer_1_month_all_99_8276fc",
    ("all", 1): "https://premiumpay.pro/o/all_vip_1_week_3a1055",
    ("all", 2): "https://premiumpay.pro/o/all_vip_1_month_e029ef",
}

WELCOME = """👑 *WELCOME TO DAILY98 VIP* 👑

The home of Banker Tickets & High-Value Singles.

🎆 *NEW YEAR OFFER 2027* 🎆
🔥 *ALL 3 VIPs 1 MONTH - $99* (was $150)
⏰ Offer ends 03.01.2027
📅 7 DAYS PLAN for each VIP starts 02.01.2027

🥇 *GOLD VIP* - 2-5 Odds Daily
🥈 *VALUE SINGLE VIP* - 1 Match A Day
🥉 *CLASSIC VIP* - NBA, MLB & NHL
🔥 *ALL 3* - Best Value, Save up to $100

*What VIPs Get:*
✅ Full H2H Analysis
✅ Injury & Lineup Updates
✅ Team Form & Stats Breakdown
✅ Odds Movement Tracking
✅ Banker Ticket With Reasoning
✅ Value Single Of The Day
✅ USA Sports - NBA, NFL, MLB & NHL
✅ Early Access Before Odds Drop
✅ Daily Results & Bankroll Management
✅ VIP Support & Renewal Reminders

No free tips. No guesses. Only premium analysis.

👇 Choose your VIP Plan below to get started:"""

HELP_TEXT = """🆘 *NEED HELP?*

📩 For payment issues, joining VIP, or renewals:
- Tap Contact Support below to chat directly with Admin
- Or WhatsApp / Call: +254732065233

⏰ Support Hours: Daily 8am - 11pm

👇 Click /start to view menu"""

ARCHIVES_TEXT = """📚 *VIP ARCHIVES - PAST WINS*

Want proof before you pay? Smart.

🏆 Gold VIP Bankers
🎯 Value Singles
🇺🇸 Classic USA Sports

👇 Click /start to view menu"""

REDEEM_TEXT = """🎟️ *REDEEM ACCESS CODE*

Paid outside the bot? No problem.
If Admin gave you a code, just send it here now.
Example: `D98-8K2P9X`

👇 Click /start to view menu"""

VIPS = {
    "gold": {"name": "🥇 GOLD VIP - BANKER TICKET", "desc": "2-5 Odds Daily.", "plans": ["3 Days - $20", "1 Week - $40", "1 Month - $100"], "bold": "*GOLD VIP*"},
    "single": {"name": "🥈 VALUE SINGLE VIP", "desc": "1 Match A Day.", "plans": ["1 Week - $35", "1 Month - $80"], "bold": "*VALUE SINGLE VIP*"},
    "classic": {"name": "🥉 CLASSIC VIP - USA SPORTS", "desc": "NBA, MLB & NHL - 2+ Odds Daily.", "plans": ["1 Week - $30", "1 Month - $70"], "bold": "*CLASSIC VIP*"},
    "all": {"name": "🎆 NEW YEAR OFFER - ALL 3 VIPs $99", "desc": "Gold + Value Single + Classic. 7 Days Plan starts 02.01.2027. Offer ends 03.01.2027, then back to $150.", "plans": ["🎆 New Year Offer 1 Month - $99 (was $150)", "1 Week - $69 (Save $36)", "1 Month - $150 (Save $100)"], "bold": "*🎆 NEW YEAR OFFER - ALL 3 VIPs*"},
}

CODE_PRICE_MAP = {
    ("gold", 3): "3 Days - $20", ("gold", 7): "1 Week - $40", ("gold", 9): "9 Days - $45",
    ("gold", 30): "1 Month - $100", ("gold", 70): "70 Days - $180",
    ("single", 7): "1 Week - $35", ("single", 30): "1 Month - $80",
    ("classic", 7): "1 Week - $30", ("classic", 30): "1 Month - $70",
    ("all", 7): "1 Week - $69 (Save $36)", ("all", 30): "🎆 New Year Offer 1 Month - $99 (was $150)",
}

def get_code_plan(vip_key, days):
    if (vip_key, days) in CODE_PRICE_MAP: return CODE_PRICE_MAP[(vip_key, days)]
    for p in VIPS[vip_key]["plans"]:
        if "3 Days" in p and days == 3: return p
        if "1 Week" in p and days == 7: return p
        if "1 Month" in p and days == 30: return p
    return f"{days} Days - $0"

def get_price(plan):
    m = re.search(r"[$€](\d+)", plan or "")
    return int(m.group(1)) if m else 0

def usd_to_ngn(usd):
    return round(usd * NGN_RATE / 1000) * 1000

def ngn_text(plan):
    usd = get_price(plan)
    return f"🇳🇬 *NIGERIA BANK TRANSFER*\n\n💰 *SEND EXACTLY: ₦{usd_to_ngn(usd):,}*\nPlan: {plan}\nRate: $1 = ₦{NGN_RATE:,}\nSo ${usd} = ₦{usd_to_ngn(usd):,}\n\n🏦 Bank: {NGN_BANK}\n🔢 Account: `{NGN_ACCOUNT}`\n👤 Name: {NGN_NAME}\n\n✅ Make payment from any Bank or Mobile Money\n📸 After paying, send screenshot here.\n\n👇 Click /start to view menu"

def get_usdt_price(plan):
    usd = get_price(plan)
    return usd, 1.0, usd

def usdt_text(plan):
    usdt_price, rate, usd = get_usdt_price(plan)
    return f"💎 *CRYPTO USDT (TRC20)*\n\n💰 *SEND EXACTLY: {usdt_price} USDT*\nPlan: {plan}\nRate: 1 USD = 1 USDT\nSo ${usd} = {usdt_price} USDT\n\n📷 *Scan QR above* or copy address below:\n`{USDT}`\nNetwork: TRC20 - NOT Binance Pay, send on-chain\n\n*AUTOMATIC:* Send BOTH here:\n1️⃣ Screenshot of payment\n2️⃣ Transaction Hash (TXID)\n\nBot will verify + approve you instantly.\n\n👇 Click /start to view menu"

PAYMENTS = {
    "skrill": f"💳 *SKRILL*\nSend to:\n`{SKRILL}`\n\nSend screenshot + Email\n\n👇 Click /start to view menu",
    "bank": "🏦 *BANK TRANSFER*\nContact Admin for Bank Details\n\nSend screenshot + Reference\n\n👇 Click /start to view menu",
    "mobile": f"📱 *MOBILE MONEY*\nM-Pesa: {MPESA}\nAirtel: {AIRTEL}\n\nSend Code + Screenshot\n\n👇 Click /start to view menu",
    "wu": f"🌍 *WESTERN UNION / MONEYGRAM*\nName: {WU_NAME}\nCountry: {WU_COUNTRY}\nContact: {WU_CONTACT}\n\nSend: MTCN + Sender Name + Country + Receipt Photo\n\n👇 Click /start to view menu",
}

def paypal_get_token_debug():
    cid = (PAYPAL_CLIENT_ID or "").strip(); sec = (PAYPAL_SECRET or "").strip()
    if not cid or not sec: return None, f"MISSING ENV: CLIENT_ID set={bool(cid)} SECRET set={bool(sec)} MODE={PAYPAL_MODE}"
    try:
        auth = base64.b64encode(f"{cid}:{sec}".encode()).decode()
        r = requests.post(f"{PAYPAL_API}/v1/oauth2/token", headers={"Authorization": f"Basic {auth}", "Content-Type": "application/x-www-form-urlencoded"}, data={"grant_type": "client_credentials"}, timeout=10)
        j = r.json()
        if r.status_code != 200: return None, f"PayPal rejected: HTTP {r.status_code} - {j.get('error')} - {j.get('error_description')}"
        return j.get("access_token"), "OK"
    except Exception as e: return None, f"Network error: {e}"

def paypal_get_token():
    tok, _ = paypal_get_token_debug(); return tok

def redis_get(key, default):
    try:
        if REDIS_URL and REDIS_TOKEN:
            r = requests.get(f"{REDIS_URL}/get/{key}", headers={"Authorization": f"Bearer {REDIS_TOKEN}"}, timeout=5).json()
            return json.loads(r["result"]) if r.get("result") else default
        with open(f"{key}.json") as f: return json.load(f)
    except: return default

def redis_set(key, d):
    try:
        if REDIS_URL and REDIS_TOKEN:
            val = urllib.parse.quote(json.dumps(d))
            requests.post(f"{REDIS_URL}/set/{key}/{val}", headers={"Authorization": f"Bearer {REDIS_TOKEN}"}, timeout=5); return
        with open(f"{key}.json","w") as f: json.dump(d,f)
    except Exception as e: print("Save error", key, e)

def load_pending(): return redis_get("pending_paypal", {})
def save_pending(d): redis_set("pending_paypal", d)
def load_users(): return redis_get("bot_users", {})
def save_users(d): redis_set("bot_users", d)
def load_subs(): return redis_get("subs", {})
def save_subs(d): redis_set("subs", d)
def load_churned(): return redis_get("churned", [])
def save_churned(d): redis_set("churned", d)
def load_codes(): return redis_get("codes", {})
def save_codes(d): redis_set("codes", d)

def paypal_create_invoice(chat_id, vip_key, plan_idx, payer_email=None, username=""):
    token, err = paypal_get_token_debug()
    if not token: return {"error": err}
    plan = VIPS[vip_key]["plans"][plan_idx]; usd = get_price(plan)
    order_ref = f"D98-{chat_id}-{int(time.time())}"
    pending = load_pending()
    pending[order_ref] = {"chat_id": chat_id, "vip": vip_key, "plan": plan, "usd": usd, "created": datetime.datetime.now().isoformat(), "type": "order", "username": username}
    save_pending(pending)
    payload = {"intent": "CAPTURE", "purchase_units": [{"reference_id": order_ref, "description": f"{PAYPAL_DESCRIPTOR} - {plan}", "custom_id": order_ref, "invoice_id": order_ref, "amount": {"currency_code": "USD", "value": f"{float(usd):.2f}"}}], "application_context": {"brand_name": "Daily98 VIP", "landing_page": "BILLING", "user_action": "PAY_NOW", "shipping_preference": "NO_SHIPPING", "return_url": "https://t.me/daily98admin", "cancel_url": "https://t.me/daily98admin"}}
    r = requests.post(f"{PAYPAL_API}/v2/checkout/orders", headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"}, json=payload, timeout=15)
    try: j = r.json()
    except: j = {}
    if r.status_code not in (200, 201) or not j.get("id"): return {"error": str(j)[:500]}
    approve_url = next((l.get("href") for l in j.get("links", []) if l.get("rel") == "approve"), None)
    if not approve_url: return {"error": "No approve link: " + str(j)[:500]}
    pending[order_ref]["paypal_id"] = j.get("id"); save_pending(pending)
    return {"approve_url": approve_url, "paypal_id": j.get("id"), "usd": float(usd), "order_id": order_ref}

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
    if not r.get("ok"): data.pop("parse_mode", None); r = api("sendMessage", data)
    return r

def send_bottom_menu(chat_id):
    bottom = {"keyboard": [[{"text": "🎆 New Year Offer $99"}], [{"text": "📋 Plans"}, {"text": "📊 Status"}], [{"text": "🎟️ Redeem Code"}, {"text": "📚 Archives"}], [{"text": "🆘 Support"}]], "resize_keyboard": True, "is_persistent": True}
    api("sendMessage", {"chat_id": chat_id, "text": "👇 Use the menu below anytime:", "reply_markup": bottom})

def send_with_bottom_menu(chat_id, text, keyboard=None):
    r = send(chat_id, text, keyboard); send_bottom_menu(chat_id); return r

def send_qr(chat_id, text, keyboard=None):
    qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=400x400&data={USDT}"
    data = {"chat_id": chat_id, "photo": qr_url, "caption": text, "parse_mode": "Markdown"}
    if keyboard: data["reply_markup"] = {"inline_keyboard": keyboard}
    r = api("sendPhoto", data)
    if not r.get("ok"): data.pop("parse_mode", None); r = api("sendPhoto", data)
    return r

def edit(chat_id, msg_id, text, keyboard=None):
    data = {"chat_id": chat_id, "message_id": msg_id, "text": text, "parse_mode": "Markdown"}
    if keyboard: data["reply_markup"] = {"inline_keyboard": keyboard}
    r = api("editMessageText", data)
    if not r.get("ok"): data.pop("parse_mode", None); r = api("editMessageText", data)
    return r

def vip_keyboard():
    return [
        [{"text": f"🎆 {VIPS['all']['name']}", "callback_data": "vip_all"}],
        [{"text": f"🟡 {VIPS['gold']['name']}", "callback_data": "vip_gold"}],
        [{"text": f"🔵 {VIPS['single']['name']}", "callback_data": "vip_single"}],
        [{"text": f"🟢 {VIPS['classic']['name']}", "callback_data": "vip_classic"}],
        [{"text": "📚 VIP Archives - Past Wins & Proof", "callback_data": "archives"}],
    ]

def plans_keyboard(vip_key):
    kb = [[{"text": p, "callback_data": f"plan_{vip_key}_{i}"}] for i, p in enumerate(VIPS[vip_key]["plans"])]
    kb.append([{"text": "⬅️ Back", "callback_data": "back_vips"}]); return kb

def pay_keyboard(vip_key="gold", plan_idx=0):
    kb = []; card_url = CARD_LINKS.get((vip_key, plan_idx)); plan = VIPS[vip_key]["plans"][plan_idx]
    if card_url: kb.append([{"text": f"💳 Pay by Card - {plan} (Visa / Mastercard)", "url": card_url}])
    usdt_price, rate, usd = get_usdt_price(plan)
    kb += [
        [{"text": f"💎 Crypto USDT (Auto) - {usdt_price} USDT (${usd})", "callback_data": "pay_usdt"}],
        [{"text": f"🅿️ PayPal (Auto) - ${float(usd):.2f} USD", "callback_data": "pay_paypal"}],
        [{"text": "💳 Skrill", "callback_data": "pay_skrill"}],
        [{"text": "🏦 Bank Transfer", "callback_data": "pay_bank"}],
        [{"text": "📱 Mobile Money", "callback_data": "pay_mobile"}],
        [{"text": f"🇳🇬 Nigeria Bank Transfer - ₦{usd_to_ngn(usd):,}", "callback_data": "pay_ngn"}],
        [{"text": "🌍 Western Union / MoneyGram", "callback_data": "pay_wu"}],
        [{"text": "⬅️ Back", "callback_data": f"back_plans_{vip_key}"}],
    ]; return kb

def approve_keyboard(user_id):
    return [[{"text": "✅ Approve", "callback_data": f"approve_{user_id}"}, {"text": "❌ Decline", "callback_data": f"decline_{user_id}"}]]

def gen_code(): return "D98-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=6))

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
    return f"@{username} (`{chat_id}`)" if username else f"`{chat_id}`"

def verify_usdt(tx_hash, min_amount_usdt):
    try:
        r = requests.get(f"https://apilist.tronscanapi.com/api/transaction-info?hash={tx_hash}", timeout=10).json()
        if r.get("contractRet") != "SUCCESS": return False, "Transaction not confirmed yet"
        for t in r.get("tokenTransferInfo", []):
            if t.get("to_address") == USDT and t.get("tokenAbbr") == "USDT":
                amount = int(t.get("amount", 0)) / 1000000
                if amount >= min_amount_usdt - 1: return True, f"Verified {amount} USDT"
                return False, f"Amount too low: got {amount} USDT, need {min_amount_usdt} USDT"
        return False, "No USDT sent to our wallet in this TX"
    except Exception as e: return False, "Could not check blockchain, try again"

user_state = {}

def grant_vip(chat_id, vip_key, plan, days, source="CODE", username="", paid_usd=None):
    expiry = datetime.datetime.now() + datetime.timedelta(days=days)
    subs = load_subs()
    old = subs.get(f"{chat_id}_{vip_key}", {}) or subs.get(str(chat_id), {})
    final_username = username or old.get("username", "") or user_state.get(chat_id, {}).get("username", "")
    amount_usd = paid_usd if paid_usd is not None else get_price(plan)
    subs[f"{chat_id}_{vip_key}"] = {"chat_id": str(chat_id), "vip": vip_key, "plan": plan, "expiry": expiry.isoformat(), "reminded": False, "notified_30min": False, "username": final_username, "groups": get_groups_for_vip(vip_key), "paid_at": datetime.datetime.now().isoformat(), "source": source, "eur": amount_usd, "usd": amount_usd}
    save_subs(subs)
    links_text = ""
    for gid in get_groups_for_vip(vip_key):
        r = api("createChatInviteLink", {"chat_id": int(gid), "member_limit": 1, "expire_date": int(expiry.timestamp())})
        if r.get("result"): links_text += r["result"]["invite_link"] + "\n"
    if not links_text: links_text = "Contact admin for link - bot must be admin in channel"
    send(chat_id, f"✅ *Payment Approved!* Welcome 👑\n\nPlan: *{plan}*\nExpires: *{expiry.strftime('%d %b %Y')}* ({days} days)\n\n👉 *JOIN VIP CHANNEL HERE:*\n{links_text}\n\nYou'll get a reminder 1 day before expiry.\n\n👇 Click /start to view menu")
    return expiry

def remove_vip(chat_id, vip_key):
    subs = load_subs(); removed = []
    keys = [k for k in list(subs.keys()) if k == str(chat_id) or k.startswith(f"{chat_id}_")]
    if vip_key != "all":
        keys = [k for k in keys if k == f"{chat_id}_{vip_key}" or subs.get(k, {}).get("vip") == vip_key]
    groups = set()
    for k in keys:
        info = subs.get(k, {})
        for gid in info.get("groups", []): groups.add(str(gid))
        removed.append(f"{info.get('vip','')} - {info.get('plan','')}")
        del subs[k]
    if not groups:
        groups = set(str(x) for x in get_groups_for_vip(vip_key if vip_key != "all" else "all"))
    # keep groups still needed by other active subs of same user
    keep = set()
    for k, v in subs.items():
        if str(v.get("chat_id") or k.split("_")[0]) == str(chat_id):
            for gid in v.get("groups", []): keep.add(str(gid))
    for gid in groups:
        if gid in keep: continue
        api("banChatMember", {"chat_id": int(gid), "user_id": int(chat_id)})
        api("unbanChatMember", {"chat_id": int(gid), "user_id": int(chat_id)})
    save_subs(subs)
    return removed

def notify_code_redeemed(code, chat_id, username, info, expiry):
    vip_name = VIPS.get(info.get("vip", ""), {}).get("name", info.get("vip", "VIP"))
    paid = info.get("paid_usd", get_price(info.get("plan","")))
    user_str = f"@{username} (`{chat_id}`)" if username else f"`{chat_id}`"
    send(ADMIN_ID, f"🎟️ *CODE REDEEMED*\n\n📅 Date: {datetime.datetime.now().strftime('%d %b %Y - %H:%M')}\n👤 Client: {user_str}\n🎫 VIP: {vip_name}\n⏳ Duration: {info.get('days')} Days\n📋 Plan: {info.get('plan')}\n💵 Cash Paid: ${paid} USD\n🔑 Code: `{code}`\n📅 Expires: {expiry.strftime('%d %b %Y - %H:%M')}")

def auto_approve(chat_id, username=""):
    s = user_state.get(chat_id, {}); vip_key = s.get("vip", "gold"); plan = s.get("plan", ""); days = get_days(plan)
    grant_vip(chat_id, vip_key, plan, days, "USDT", username=username or s.get("username", ""), paid_usd=get_price(plan))
    send(ADMIN_ID, f"🤖 *AUTO-APPROVED USDT*\nUser: @{username} ({chat_id})\nPlan: {plan}\n💵 ${get_price(plan)} USD\nTX: {s.get('usdt_tx','')}")

def show_status(chat_id):
    subs = load_subs()
    mine = [v for k, v in subs.items() if k == str(chat_id) or k.startswith(f"{chat_id}_")]
    if not mine:
        send(chat_id, "📊 *YOUR STATUS*\n\n❌ You are not in VIP yet.\n\nTap 📋 Plans to join.\n\n👇 Click /start to view menu"); return
    txt = "📊 *YOUR STATUS*\n"
    for info in mine:
        exp = datetime.datetime.fromisoformat(info["expiry"]); left = (exp - datetime.datetime.now()).days
        txt += f"\n✅ {VIPS.get(info.get('vip',''),{}).get('name', info.get('vip'))}\nPlan: *{info['plan']}*\nExpires: *{exp.strftime('%d %b %Y')}* ({left} days left)\n"
    txt += "\nTap 📋 Plans to renew.\n\n👇 Click /start to view menu"
    send(chat_id, txt)

def redeem_code(chat_id, code, username):
    codes = load_codes(); info = codes.get(code)
    if not info: send(chat_id, "❌ Invalid code. Try again or contact Admin @daily98admin\n\n👇 Click /start to view menu"); return False
    if info.get("used"): send(chat_id, "❌ This code was already used."); return False
    info["used"] = True; info["used_by"] = chat_id; save_codes(codes)
    expiry = grant_vip(chat_id, info["vip"], info["plan"], info["days"], "CODE", username=username, paid_usd=info.get("paid_usd", get_price(info["plan"])))
    notify_code_redeemed(code, chat_id, username, info, expiry); return True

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
        if text in ["🎆 New Year Offer $99", "New Year Offer"]:
            user_state[chat_id] = {"vip": "all", "username": username}
            vip = VIPS["all"]
            txt = f"{vip['bold']}\n{vip['desc']}\n\n💰 *PRICE LIST USD:*\n" + "".join(f"• {p}\n" for p in vip["plans"]) + "\nChoose duration:"
            send(chat_id, txt, plans_keyboard("all")); return
        if text in ["📋 Plans", "Plans"]:
            user_state[chat_id] = {"username": username} if username else {}
            send_with_bottom_menu(chat_id, WELCOME, vip_keyboard()); return
        if text in ["📊 Status", "Status"]: show_status(chat_id); return
        if text in ["🎟️ Redeem Code", "Redeem Code"]:
            user_state[chat_id] = {"awaiting_code": True, "username": username}
            send(chat_id, REDEEM_TEXT, [[{"text": "⬅️ Back to Menu", "callback_data": "back_vips"}]]); return
        if text in ["📚 Archives", "Archives"]:
            send(chat_id, ARCHIVES_TEXT, [[{"text": "📚 Open VIP Archives", "url": ARCHIVES_LINK}], [{"text": "👑 Join VIP Now", "callback_data": "back_vips"}]]); return
        if text in ["🆘 Support", "Support"]:
            send(chat_id, HELP_TEXT, [[{"text": "💬 Chat Admin Directly", "url": f"https://t.me/{ADMIN_USERNAME}"}]]); return
        if text == "/paypal_test" and is_admin:
            tok, err = paypal_get_token_debug()
            send(chat_id, f"✅ *PayPal CONNECTED!*\nMODE={PAYPAL_MODE}" if tok else f"❌ *PayPal FAILED:*\n{err}"); return
        if text.startswith("/add") and is_admin:
            p = text.split()
            if len(p) < 5: send(chat_id, "Usage: `/add 6050334987 all 30 99`\nchat_id vip days cash_paid\nvip = gold / single / classic / all"); return
            try: tid, vip_key, days, paid = int(p[1]), p[2].lower(), int(p[3]), int(p[4])
            except: send(chat_id, "❌ Example: `/add 6050334987 all 30 99`"); return
            if vip_key not in VIPS: send(chat_id, "❌ VIP must be: gold / single / classic / all"); return
            plan = get_code_plan(vip_key, days)
            expiry = grant_vip(tid, vip_key, plan, days, "MANUAL-ADD", paid_usd=paid)
            send(chat_id, f"✅ *MANUALLY ADDED*\n👤 `{tid}`\n🎫 {VIPS[vip_key]['name']}\n📋 {plan}\n💵 ${paid} USD\n📅 Expires: {expiry.strftime('%d %b %Y')}"); return
        if text.startswith("/remove") and is_admin:
            p = text.split()
            if len(p) < 3: send(chat_id, "Usage: `/remove 6050334987 all`\nchat_id vip\nvip = gold / single / classic / all"); return
            try: tid, vip_key = int(p[1]), p[2].lower()
            except: send(chat_id, "❌ Example: `/remove 6050334987 all`"); return
            if vip_key not in VIPS: send(chat_id, "❌ VIP must be: gold / single / classic / all"); return
            removed = remove_vip(tid, vip_key)
            send(tid, "❌ Your VIP access has been removed by Admin. Contact @daily98admin if this is a mistake.\n\n👇 Click /start to view menu")
            send(chat_id, f"✅ *REMOVED*\n👤 `{tid}`\n🎫 {vip_key}\nRemoved records: {', '.join(removed) if removed else 'none found, kicked from channels anyway'}"); return
        if text.startswith("/restore") and is_admin:
            p = text.split()
            if len(p) < 5: send(chat_id, "Usage: `/restore 6050334987 gold 2 20`\nchat_id vip days_left cash_paid"); return
            tid, vip_key, days, paid = int(p[1]), p[2].lower(), int(p[3]), int(p[4])
            if vip_key not in VIPS: send(chat_id, "❌ VIP must be: gold / single / classic / all"); return
            plan = get_code_plan(vip_key, 3 if vip_key == "gold" else days)
            grant_vip(tid, vip_key, plan, days, "RESTORE", paid_usd=paid)
            send(chat_id, f"✅ Restored {tid} - {vip_key} - {days} days left - ${paid}"); return
        if text.startswith("/gencode") and is_admin:
            parts = text.split()
            if len(parts) < 3: send(chat_id, "Usage:\n`/gencode gold 7 40`\n`/gencode all 30 99`\nLast number = USD cash paid. Use 0 if free."); return
            vip_key = parts[1].lower()
            if vip_key not in VIPS: send(chat_id, "❌ VIP must be: gold / single / classic / all"); return
            try: days = int(parts[2])
            except: days = 7
            real_plan = get_code_plan(vip_key, days)
            try: paid_usd = int(parts[3]) if len(parts) >= 4 else get_price(real_plan)
            except: paid_usd = 0
            code = gen_code(); codes = load_codes()
            codes[code] = {"vip": vip_key, "days": days, "plan": real_plan, "paid_usd": paid_usd, "used": False, "used_by": None, "created": datetime.datetime.now().isoformat()}
            save_codes(codes)
            send(chat_id, f"✅ *CODE GENERATED*\n\nCode: `{code}`\nVIP: {VIPS[vip_key]['name']}\nPlan: {real_plan}\n💵 Cash Paid: ${paid_usd} USD\nDuration: {days} days\n\n📩 *SEND THIS TO MEMBER:*\n\n👑 *Your Daily98 VIP Code is Ready!*\n\n🎟️ Code: `{code}`\n🎫 VIP: {VIPS[vip_key]['name']}\n⏳ Duration: {days} days\n\n*How to Redeem:*\n1️⃣ Open @daily98\\_payments\\_bot\n2️⃣ Tap /start\n3️⃣ Tap 🎟️ *Redeem Code*\n4️⃣ Paste your code and send\n\n✅ You will get your VIP link instantly!"); return
        if text.startswith("/codes") and is_admin:
            codes = load_codes()
            if not codes: send(chat_id, "No codes yet. Use /gencode"); return
            txt = "🎟️ *ALL CODES:*\n\n"
            for c, info in codes.items():
                txt += f"`{c}` - {info['vip']} {info['days']}d - ${info.get('paid_usd', get_price(info.get('plan','')))} USD - {'✅ USED' if info.get('used') else '🟢 ACTIVE'}\n"
            send(chat_id, txt); return
        if text == "/start":
            user_state[chat_id] = {"username": username} if username else {}
            send_with_bottom_menu(chat_id, WELCOME, vip_keyboard())
        elif text == "/help":
            send(chat_id, HELP_TEXT, [[{"text": "💬 Chat Admin Directly", "url": f"https://t.me/{ADMIN_USERNAME}"}]])
        elif text == "/status": show_status(chat_id)
        elif text.startswith("/redeem"):
            parts = text.split()
            if len(parts) >= 2: redeem_code(chat_id, parts[1].upper().strip(), username)
            else:
                user_state[chat_id] = {"awaiting_code": True, "username": username}
                send(chat_id, REDEEM_TEXT, [[{"text": "⬅️ Back to Menu", "callback_data": "back_vips"}]])
        elif text.startswith("/"): pass
        elif user_state.get(chat_id, {}).get("awaiting_code"):
            code = text.upper().strip().split()[0]
            if redeem_code(chat_id, code, username): user_state[chat_id] = {"username": username}
        elif user_state.get(chat_id, {}).get("awaiting_hash"):
            s = user_state.get(chat_id, {})
            if has_photo:
                api("forwardMessage", {"chat_id": ADMIN_ID, "from_chat_id": chat_id, "message_id": msg["message_id"]})
                s["usdt_screenshot"] = True
                send(ADMIN_ID, f"📸 USDT Screenshot from @{username} ({chat_id}) Plan: {s.get('plan')}")
                if s.get("usdt_tx"):
                    need, _, _ = get_usdt_price(s.get("plan", "")); ok, detail = verify_usdt(s["usdt_tx"], need)
                    if ok: s["awaiting_hash"] = False; auto_approve(chat_id, username)
                    else: send(chat_id, f"❌ *Not Verified:* {detail}")
                else: send(chat_id, "✅ Screenshot received! 📸\n\nNow send your *Transaction Hash (TXID)*")
                return
            tx = text.split()[0] if text else ""
            if len(tx) != 64: send(chat_id, "❌ That doesn't look like a TX Hash. It should be 64 characters."); return
            s["usdt_tx"] = tx
            if not s.get("usdt_screenshot"): send(chat_id, "✅ TX Hash received! 🔍\n\nNow send your *Screenshot*"); return
            need, _, _ = get_usdt_price(s.get("plan", "")); ok, detail = verify_usdt(tx, need)
            if ok: s["awaiting_hash"] = False; auto_approve(chat_id, username)
            else: send(chat_id, f"❌ *Not Verified:* {detail}\n\nNeed {need} USDT")
        else:
            s = user_state.get(chat_id, {})
            if not s.get("vip") or not s.get("plan") or not s.get("payment"):
                send_with_bottom_menu(chat_id, "👋 Hi! Welcome to Daily98 👑\n\n👇 Click /start to view menu\n\nThen tap 📋 Plans to choose your VIP plan.\n\nContact Admin @daily98admin"); return
            pay_method = s.get("payment", ""); caption = msg.get("caption", "") or ""
            if pay_method in ["skrill", "bank", "mobile", "wu", "ngn"] and not has_photo and not has_doc and len(text) < 5:
                send(chat_id, "📸 Please send screenshot / payment code here 👇"); return
            vip = VIPS.get(s.get("vip", ""), {})
            api("forwardMessage", {"chat_id": ADMIN_ID, "from_chat_id": chat_id, "message_id": msg["message_id"]})
            extra = f"\n🇳🇬 ₦{usd_to_ngn(get_price(s.get('plan',''))):,}" if pay_method == "ngn" else ""
            send(ADMIN_ID, f"💰 *NEW PAYMENT*\nUser: @{username} ({chat_id})\nVIP: {vip.get('name','Unknown')}\nPlan: {s.get('plan')}\n💵 ${get_price(s.get('plan',''))} USD{extra}\nMethod: {s.get('payment')}\nProof: {caption or text}", approve_keyboard(chat_id))
            send(chat_id, "📩 Proof received! Admin will approve you shortly.\n\n👇 Click /start to view menu")
    if "callback_query" in upd:
        cb = upd["callback_query"]; chat_id = cb["message"]["chat"]["id"]; msg_id = cb["message"]["message_id"]; data = cb["data"]; username_cb = cb["from"].get("username", "")
        if chat_id not in user_state: user_state[chat_id] = {}
        if username_cb: user_state[chat_id]["username"] = username_cb
        api("answerCallbackQuery", {"callback_query_id": cb["id"]})
        if data == "redeem":
            user_state[chat_id] = {"awaiting_code": True, "username": username_cb}
            edit(chat_id, msg_id, REDEEM_TEXT, [[{"text": "⬅️ Back to Menu", "callback_data": "back_vips"}]])
        elif data == "archives":
            edit(chat_id, msg_id, ARCHIVES_TEXT, [[{"text": "📚 Open VIP Archives", "url": ARCHIVES_LINK}], [{"text": "👑 Join VIP Now", "callback_data": "back_vips"}]])
        elif data == "back_vips":
            user_state[chat_id] = {"username": username_cb}
            edit(chat_id, msg_id, WELCOME, vip_keyboard())
        elif data.startswith("back_plans_"):
            vip_key = data.split("_")[2]; vip = VIPS[vip_key]
            txt = f"{vip['bold']}\n{vip['desc']}\n\n💰 *PRICE LIST USD:*\n" + "".join(f"• {p}\n" for p in vip["plans"]) + "\nChoose duration:"
            edit(chat_id, msg_id, txt, plans_keyboard(vip_key))
        elif data.startswith("vip_"):
            vip_key = data.split("_")[1]
            user_state[chat_id] = {"vip": vip_key, "username": username_cb}; vip = VIPS[vip_key]
            txt = f"{vip['bold']}\n{vip['desc']}\n\n💰 *PRICE LIST USD:*\n" + "".join(f"• {p}\n" for p in vip["plans"]) + "\nChoose duration:"
            edit(chat_id, msg_id, txt, plans_keyboard(vip_key))
        elif data.startswith("plan_"):
            _, vip_key, idx = data.split("_"); idx = int(idx); plan = VIPS[vip_key]["plans"][idx]
            user_state[chat_id] = {"vip": vip_key, "plan": plan, "plan_idx": idx, "username": username_cb}
            edit(chat_id, msg_id, f"✅ You selected:\n{VIPS[vip_key]['bold']}\n*{plan}*\n\nChoose Payment Method:", pay_keyboard(vip_key, idx))
        elif data.startswith("pay_"):
            pay_key = data.split("_")[1]
            user_state[chat_id]["payment"] = pay_key; user_state[chat_id]["awaiting_hash"] = (pay_key == "usdt"); user_state[chat_id]["usdt_screenshot"] = False; user_state[chat_id]["usdt_tx"] = ""
            vip_key = user_state.get(chat_id, {}).get("vip", "gold"); plan_idx = user_state.get(chat_id, {}).get("plan_idx", 0); plan = user_state.get(chat_id, {}).get("plan", "")
            if pay_key == "usdt":
                send_qr(chat_id, f"{usdt_text(plan)}\n\n👇 *Now send BOTH: Screenshot + TXID*", [[{"text": "⬅️ Back to Payment Methods", "callback_data": f"back_to_pay_{vip_key}_{plan_idx}"}]])
            elif pay_key == "ngn":
                edit(chat_id, msg_id, ngn_text(plan), [[{"text": "⬅️ Back to Payment Methods", "callback_data": f"back_to_pay_{vip_key}_{plan_idx}"}]])
            elif pay_key == "paypal":
                res = paypal_create_invoice(chat_id, vip_key, plan_idx, username=username_cb)
                if not res.get("approve_url"):
                    edit(chat_id, msg_id, f"❌ PayPal failed.\nDebug: {res.get('error')}\nContact Admin @daily98admin", [[{"text": "⬅️ Back", "callback_data": f"back_to_pay_{vip_key}_{plan_idx}"}]])
                else:
                    edit(chat_id, msg_id, f"🅿️ *PAYPAL - AUTO*\n\nPlan: *{plan}*\nAmount: *${res['usd']:.2f} USD*\n\n👇 Tap below to pay. After payment bot auto-approves.", [[{"text": f"🅿️ Pay ${res['usd']:.2f} USD on PayPal", "url": res["approve_url"]}], [{"text": "⬅️ Back", "callback_data": f"back_to_pay_{vip_key}_{plan_idx}"}]])
            else:
                edit(chat_id, msg_id, f"{PAYMENTS[pay_key]}\n\nAfter paying, send your proof here.", [[{"text": "⬅️ Back to Payment Methods", "callback_data": f"back_to_pay_{vip_key}_{plan_idx}"}]])
        elif data.startswith("back_to_pay_"):
            parts = data.split("_"); vip_key = parts[3]; plan_idx = int(parts[4]) if len(parts) > 4 else 0
            plan = user_state.get(chat_id, {}).get("plan", "")
            api("deleteMessage", {"chat_id": chat_id, "message_id": msg_id})
            send(chat_id, f"✅ You selected:\n{VIPS[vip_key]['bold']}\n*{plan}*\n\nChoose Payment Method:", pay_keyboard(vip_key, plan_idx))
        elif data.startswith("approve_"):
            tid = int(data.split("_")[1]); s = user_state.get(tid, {}); vip_key = s.get("vip","gold"); plan = s.get("plan",""); days = get_days(plan)
            grant_vip(tid, vip_key, plan, days, "MANUAL", username=s.get("username",""), paid_usd=get_price(plan))
            edit(chat_id, msg_id, f"✅ Approved! ${get_price(plan)} USD. Expires {(datetime.datetime.now()+datetime.timedelta(days=days)).strftime('%d %b %Y')}")
        elif data.startswith("decline_"):
            tid = int(data.split("_")[1]); send(tid, "❌ Payment not confirmed. Please contact admin."); edit(chat_id, msg_id, "❌ Declined!")

def poll():
    offset = 0; print("Bot polling started...")
    while True:
        try:
            r = requests.get(f"{BASE}/getUpdates", params={"offset": offset, "timeout": 30}, timeout=35).json()
            for upd in r.get("result", []):
                offset = upd["update_id"] + 1; handle_update(upd)
        except Exception as e: print("Poll error", e); time.sleep(3)

def checker():
    while True:
        try:
            subs = load_subs(); now = datetime.datetime.now(); changed = False
            for uid, info in list(subs.items()):
                real_id = str(info.get("chat_id") or uid.split("_")[0])
                exp = datetime.datetime.fromisoformat(info["expiry"]); seconds_left = (exp - now).total_seconds()
                vip_name = VIPS.get(info.get("vip", ""), {}).get("name", info.get("vip", "VIP")); client_str = format_client(info, real_id)
                if not info.get("notified_30min") and 0 < seconds_left <= 1800:
                    send(ADMIN_ID, f"⚠️ *VIP EXPIRING IN 30 MIN*\n👤 {client_str}\n🎫 {vip_name}\n📋 {info.get('plan')}\n💵 ${info.get('usd', info.get('eur',0))} USD")
                    info["notified_30min"] = True; changed = True
                if not info.get("reminded") and 0 < seconds_left < 86400:
                    send(int(real_id), f"⏰ *Reminder:* Your {vip_name} expires *TOMORROW* ({exp.strftime('%d %b %Y')}). Renew now!\n\n👇 Click /start"); info["reminded"] = True; changed = True
                if now > exp:
                    other_groups = set()
                    for k2, v2 in subs.items():
                        if k2 != uid and str(v2.get("chat_id") or k2.split("_")[0]) == real_id:
                            try:
                                if datetime.datetime.fromisoformat(v2["expiry"]) > now: other_groups.update(str(x) for x in v2.get("groups", []))
                            except: pass
                    for gid in info.get("groups",[]):
                        if str(gid) in other_groups: continue
                        api("banChatMember", {"chat_id": int(gid), "user_id": int(real_id)}); api("unbanChatMember", {"chat_id": int(gid), "user_id": int(real_id)})
                    churned = load_churned()
                    amount = info.get("usd", info.get("eur") or get_price(info.get("plan","")))
                    churned.append({"chat_id": real_id, "username": info.get("username",""), "vip": info.get("vip",""), "plan": info.get("plan",""), "eur": amount, "usd": amount, "paid_at": info.get("paid_at",""), "expiry": info.get("expiry",""), "churned_at": now.isoformat(), "month": now.strftime("%Y-%m"), "source": info.get("source","")})
                    save_churned(churned)
                    send(int(real_id), f"❌ Your {vip_name} has expired. Message admin to renew.\n\n👇 Click /start")
                    send(ADMIN_ID, f"❌ *VIP REMOVED*\n👤 {client_str}\n🎫 {vip_name}\n📋 {info.get('plan')}\n💵 ${amount} USD")
                    del subs[uid]; changed = True
            if changed: save_subs(subs)
        except Exception as e: print("Checker error", e)
        time.sleep(300)

app = Flask(__name__)
@app.route("/")
def home(): return "Bot is running!"

@app.route("/admin")
def admin_dashboard():
    if request.args.get("key") != DASH_KEY: return "❌ Unauthorized", 403
    YEAR = request.args.get("year", "2027")
    if YEAR not in ["2026", "2027"]: YEAR = "2027"
    subs = load_subs(); users = load_users(); churned = load_churned(); now = datetime.datetime.now()
    def in_year(d): return str(d or "").startswith(YEAR)
    subs_y = {k:v for k,v in subs.items() if in_year(v.get("paid_at"))}
    churned_y = [c for c in churned if in_year(c.get("paid_at")) or in_year(c.get("churned_at"))]
    users_y = {k:v for k,v in users.items() if in_year(v.get("first_seen"))}
    total_users = len(users_y)
    paid_ids = set(str(v.get("chat_id") or str(k).split("_")[0]) for k,v in subs_y.items()) | set(str(c.get("chat_id")) for c in churned_y if c.get("chat_id") and in_year(c.get("paid_at")))
    total_paid = len(paid_ids)
    active = expired_soon = revenue = today_paid = 0
    active_clients = set()
    by_vip = {"gold":0,"single":0,"classic":0,"all":0}; by_vip_rev = {"gold":0,"single":0,"classic":0,"all":0}
    monthly = {f"{YEAR}-{m:02d}": {"rev":0,"count":0} for m in range(1,13)}
    rows = ""
    for uid, info in sorted(subs.items(), key=lambda x: x[1].get("paid_at",""), reverse=True):
        real_id = str(info.get("chat_id") or str(uid).split("_")[0])
        try: exp = datetime.datetime.fromisoformat(info["expiry"])
        except: exp = now
        is_active = exp > now
        if is_active: active += 1; active_clients.add(real_id)
        if is_active and (exp-now).total_seconds() < 86400: expired_soon += 1
        usd = info.get("usd", info.get("eur") or get_price(info.get("plan",""))) or 0
        paid_at = info.get("paid_at","")[:10]
        if in_year(paid_at):
            revenue += usd
            by_vip[info.get("vip","")] = by_vip.get(info.get("vip",""),0)+1
            by_vip_rev[info.get("vip","")] = by_vip_rev.get(info.get("vip",""),0)+usd
            mk = paid_at[:7]
            if mk in monthly: monthly[mk]["rev"] += usd; monthly[mk]["count"] += 1
            if paid_at == now.strftime("%Y-%m-%d"): today_paid += 1
        rows += f"<tr><td>@{info.get('username','')}</td><td>{real_id}</td><td>{info.get('vip','')}</td><td>{info.get('plan','')}</td><td>${usd}</td><td>{paid_at}</td><td>{exp.strftime('%d %b %Y')}</td><td>{'🟢 ACTIVE' if is_active else '🔴 EXPIRED'}</td><td>{info.get('source','')}</td></tr>"
    for c in churned_y:
        if not in_year(c.get("paid_at")): continue
        usd = c.get("usd", c.get("eur") or get_price(c.get("plan",""))) or 0
        revenue += usd
        by_vip[c.get("vip","")] = by_vip.get(c.get("vip",""),0)+1
        by_vip_rev[c.get("vip","")] = by_vip_rev.get(c.get("vip",""),0)+usd
        mk = str(c.get("paid_at"))[:7]
        if mk in monthly: monthly[mk]["rev"] += usd; monthly[mk]["count"] += 1
    conv = round(total_paid/total_users*100,1) if total_users else 0
    churn_this = [c for c in churned_y if str(c.get("churned_at",""))[:7]==now.strftime("%Y-%m")]
    churn_value_this = sum(c.get("usd", c.get("eur",0)) or 0 for c in churn_this)
    month_names = ["January","February","March","April","May","June","July","August","September","October","November","December"]
    month_rows = "".join(f"<tr><td>{month_names[m-1]} {YEAR}</td><td>{monthly[f'{YEAR}-{m:02d}']['count']}</td><td><b>${monthly[f'{YEAR}-{m:02d}']['rev']}</b></td></tr>" for m in range(1,13))
    churn_rows = "".join(f"<tr><td>@{c.get('username','')}</td><td>{c.get('chat_id','')}</td><td>{c.get('vip','')}</td><td>{c.get('plan','')}</td><td>${c.get('usd',c.get('eur',0))}</td><td>{str(c.get('churned_at',''))[:10]}</td></tr>" for c in sorted(churned_y, key=lambda x: x.get("churned_at",""), reverse=True))
    return f"""<html><head><title>Daily98 Admin {YEAR}</title><meta name='viewport' content='width=device-width, initial-scale=1'><style>body{{font-family:Arial;background:#111;color:#fff;padding:20px}}h1{{color:#FFD700}}.cards{{display:flex;gap:12px;flex-wrap:wrap}}.card{{background:#222;padding:16px;border-radius:12px;min-width:160px}}.card b{{font-size:28px;color:#FFD700}}table{{width:100%;border-collapse:collapse;margin-top:20px;background:#222}}th,td{{padding:10px;border-bottom:1px solid #444;text-align:left;font-size:13px}}th{{color:#FFD700}}input{{padding:8px;width:300px;border-radius:8px;border:0}}a.btn{{background:#FFD700;color:#000;padding:8px 16px;border-radius:8px;text-decoration:none;font-weight:bold}}</style></head>
    <body><h1>👑 Daily98 - Admin Dashboard {YEAR}</h1>
    <p><a class='btn' href='/admin?key={DASH_KEY}&year=2027'>2027</a> <a class='btn' href='/admin?key={DASH_KEY}&year=2026'>2026</a> <a class='btn' href='/admin?key={DASH_KEY}&year={YEAR}'>Refresh</a></p>
    <p>Counting {YEAR} only | Updated: {now.strftime('%d %b %Y %H:%M')}</p>
    <div class='cards'>
    <div class='card'>Started Bot {YEAR}<br><b>{total_users}</b></div>
    <div class='card'>Paid Clients {YEAR}<br><b>{total_paid}</b></div>
    <div class='card'>Active VIP Records<br><b>{active}</b><br>{len(active_clients)} clients</div>
    <div class='card'>Expiring in 24h<br><b>{expired_soon}</b></div>
    <div class='card'>Conversion {YEAR}<br><b>{conv}%</b></div>
    <div class='card'>💰 Revenue {YEAR} USD<br><b>${revenue}</b></div>
    <div class='card'>Paid Today<br><b>{today_paid}</b></div>
    <div class='card'>🔴 Churned This Month<br><b>{len(churn_this)}</b><br>${churn_value_this} lost</div>
    <div class='card'>Total Churned {YEAR}<br><b>{len(churned_y)}</b></div></div>
    <h2>📅 Monthly Revenue {YEAR}</h2>
    <table><thead><tr><th>Month</th><th>Payments</th><th>Revenue USD</th></tr></thead><tbody>{month_rows}<tr><td><b>TOTAL {YEAR}</b></td><td><b>{sum(v['count'] for v in monthly.values())}</b></td><td><b>${revenue}</b></td></tr></tbody></table>
    <h2>💰 Revenue by Plan {YEAR}</h2><div class='cards'>
    <div class='card'>🥇 GOLD<br><b>{by_vip.get('gold',0)} payments</b><br>${by_vip_rev.get('gold',0)}</div>
    <div class='card'>🥈 SINGLE<br><b>{by_vip.get('single',0)} payments</b><br>${by_vip_rev.get('single',0)}</div>
    <div class='card'>🥉 CLASSIC<br><b>{by_vip.get('classic',0)} payments</b><br>${by_vip_rev.get('classic',0)}</div>
    <div class='card'>🎆 ALL 3<br><b>{by_vip.get('all',0)} payments</b><br>${by_vip_rev.get('all',0)}</div></div>
    <h2>📋 Active Paid Clients</h2>
    <input placeholder='Search...' onkeyup="let q=this.value.toLowerCase();document.querySelectorAll('tbody tr').forEach(r=>r.style.display=r.innerText.toLowerCase().includes(q)?'':'none')">
    <table><thead><tr><th>Username</th><th>Chat ID</th><th>VIP</th><th>Plan</th><th>Paid $</th><th>Paid Date</th><th>Expiry</th><th>Status</th><th>Source</th></tr></thead><tbody>{rows}</tbody></table>
    <h2>🔴 Churned Members {YEAR}</h2>
    <table><thead><tr><th>Username</th><th>Chat ID</th><th>VIP</th><th>Plan</th><th>Value $</th><th>Churned</th></tr></thead><tbody>{churn_rows}</tbody></table>
    </body></html>"""

@app.route("/paypal-webhook", methods=["POST"])
def paypal_webhook():
    try:
        data = request.get_json(force=True) or {}; event = data.get("event_type",""); resource = data.get("resource",{}); pending = load_pending()
        if event in ["CHECKOUT.ORDER.APPROVED","PAYMENT.CAPTURE.COMPLETED","CHECKOUT.ORDER.COMPLETED"]:
            ref = ""; paypal_order_id = resource.get("id","")
            for pu in resource.get("purchase_units",[]): ref = pu.get("reference_id","")
            if not ref: ref = resource.get("invoice_id","") or resource.get("custom_id","")
            target = target_key = None
            for k,v in pending.items():
                if k == ref or v.get("paypal_id") == paypal_order_id: target, target_key = v, k; break
            if not target: return "OK", 200
            if event == "CHECKOUT.ORDER.APPROVED":
                token = paypal_get_token()
                if token and target.get("paypal_id"):
                    cap = requests.post(f"{PAYPAL_API}/v2/checkout/orders/{target['paypal_id']}/capture", headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"}, json={}, timeout=10).json()
                    if cap.get("status") != "COMPLETED": return "OK", 200
            grant_vip(target["chat_id"], target["vip"], target["plan"], get_days(target["plan"]), "PAYPAL-AUTO", username=target.get("username",""), paid_usd=target.get("usd", get_price(target["plan"])))
            send(ADMIN_ID, f"🤖 *PAYPAL AUTO-APPROVED*\nUser: @{target.get('username','')} ({target['chat_id']})\nPlan: {target['plan']}\n💵 ${target.get('usd')} USD")
            if target_key: del pending[target_key]; save_pending(pending)
        return "OK", 200
    except Exception as e: print("PayPal webhook error", e); return "OK", 200

if __name__ == "__main__":
    threading.Thread(target=poll, daemon=True).start()
    threading.Thread(target=checker, daemon=True).start()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
