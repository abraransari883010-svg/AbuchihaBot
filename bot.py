import json
import time
from telethon import TelegramClient, events

# ================= CONFIG =================
api_id = 20382758
api_hash = 'f14ace9d4417a6408a9fd4b4a4ed6491'
bot_token = '8605514215:AAF5s04rHVgP4hUaTcpUONY5afrWyck0Qes'
ADMIN_ID = 7055652436

FREE_LIMIT = 1
PAID_PACK = 5

DATA_FILE = "users.json"

client = TelegramClient('pro_session', api_id, api_hash)

# ================= DATA =================
def load_data():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

users = load_data()

def get_user(uid):
    uid = str(uid)
    if uid not in users:
        users[uid] = {
            "free": 0,
            "paid": 0,
            "total": 0,
            "joined": int(time.time())
        }
    return users[uid]

# ================= START =================
@client.on(events.NewMessage(pattern='/start'))
async def start(event):
    msg = (
        "🤖 AB_HACKER PRO BOT\n\n"
        "🔍 /hunt username\n"
        "📊 /me - your stats\n"
        "🆔 /id - your id\n"
        "💰 /buy - premium\n\n"
        "🎁 Free: 1 use\n"
        "💰 ₹99 = 5 uses\n\n"
        "⚡ Fast | 🔒 Secure | 💎 Premium"
    )
    await event.reply(msg)

# ================= ID =================
@client.on(events.NewMessage(pattern='/id'))
async def get_id_cmd(event):
    await event.reply(f"🆔 Your ID: {event.sender_id}")

# ================= STATUS =================
@client.on(events.NewMessage(pattern='/me'))
async def me(event):
    user = get_user(event.sender_id)

    msg = (
        f"📊 Your Account\n\n"
        f"🎁 Free Used: {user['free']}/{FREE_LIMIT}\n"
        f"💰 Paid Left: {user['paid']}\n"
        f"📈 Total Searches: {user['total']}"
    )
    await event.reply(msg)

# ================= HUNT =================
@client.on(events.NewMessage(pattern=r'/hunt ?@?(\w+)'))
async def hunt(event):
    user = get_user(event.sender_id)
    username = event.pattern_match.group(1)

    # FREE
    if user["paid"] == 0:
        if user["free"] >= FREE_LIMIT:
            await event.reply(
                "🚫 Free Limit Over!\n\n"
                "💰 ₹99 = 5 Searches\n"
                "📩 Buy Now: @ABHACKERNO1"
            )
            return
        user["free"] += 1

    # PAID
    else:
        if user["paid"] <= 0:
            await event.reply(
                "🚫 Pack खत्म हो गया!\n\n"
                "💰 ₹99 = 5 Searches\n"
                "📩 Buy Again: @ABHACKERNO1"
            )
            return
        user["paid"] -= 1

    user["total"] += 1
    save_data(users)

    await event.reply(f"🔍 Searching @{username}...")

    try:
        entity = await client.get_entity(username)

        name = f"{entity.first_name or ''} {entity.last_name or ''}".strip()
        uname = f"@{entity.username}" if entity.username else "N/A"

        msg = f"""✅ Result

👤 Name: {name}
🔗 Username: {uname}
🆔 ID: {entity.id}

📊 Remaining Uses: {user['paid']}
"""
        await event.reply(msg)

    except:
        await event.reply("❌ User not found")

# ================= BUY =================
@client.on(events.NewMessage(pattern='/buy'))
async def buy(event):
    await event.reply(
        "💰 Premium Plan\n\n"
        "₹99 = 5 Searches\n\n"
        "📩 Contact: @ABHACKERNO1\n"
        "⚡ Instant Activation"
    )

# ================= ADMIN =================
@client.on(events.NewMessage(pattern=r'/add (\d+)'))
async def add(event):
    if event.sender_id != ADMIN_ID:
        return

    uid = event.pattern_match.group(1)
    user = get_user(uid)

    user["paid"] += PAID_PACK
    save_data(users)

    await event.reply(f"✅ {uid} → +5 uses added")

# ================= RESET =================
@client.on(events.NewMessage(pattern=r'/reset (\d+)'))
async def reset(event):
    if event.sender_id != ADMIN_ID:
        return

    uid = event.pattern_match.group(1)
    users[uid] = {"free": 0, "paid": 0, "total": 0}
    save_data(users)

    await event.reply(f"♻️ {uid} reset done")

# ================= STATS =================
@client.on(events.NewMessage(pattern='/stats'))
async def stats(event):
    if event.sender_id != ADMIN_ID:
        return

    total_users = len(users)
    total_search = sum(u["total"] for u in users.values())

    await event.reply(
        f"📊 Bot Stats\n\n"
        f"👥 Users: {total_users}\n"
        f"🔍 Total Searches: {total_search}"
    )

print("🚀 ULTRA PRO BOT RUNNING...")
client.start(bot_token=bot_token)
client.run_until_disconnected()
