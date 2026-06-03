import logging
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = "8898535502:AAH-wD8WKeNxm3hc41fknGCdd35oZ0m3fnM"

logging.basicConfig(level=logging.INFO)

DAY_CONFIG = {
    0: {"type": "shdr",    "label": "🎬 DUSHANBA — SHDR Siyomka"},
    1: {"type": "montaj",  "label": "✂️ SESHANBA — Montaj kuni"},
    2: {"type": "arentik", "label": "🎬 CHORSHANBA — Arentik Siyomka"},
    3: {"type": "uzum",    "label": "🛒 PAYSHANBA — Uzum Market"},
    4: {"type": "td",      "label": "🎬 JUMA — Tools Doctor Siyomka"},
    5: {"type": "montaj2", "label": "✂️ SHANBA — Montaj + Tahlil"},
    6: {"type": "tahlil",  "label": "📊 YAKSHANBA — Tahlil + Dam"},
}

TASKS = {
    "shdr": [
        "Kamera va yoritgich tayyorlash",
        "SHDR — 1-blok siyomka (3–4 ta video)",
        "Videolarni ko'rib chiqish + saralash",
        "Ovqat + dam olish",
        "SHDR — 2-blok siyomka (3–4 ta video)",
        "Story material siyomkasi",
        "Videolarni telefonga uzatish",
        "Kamera va joy tartibga solish",
        "Kommentlarga javob berish",
    ],
    "arentik": [
        "Kamera va yoritgich tayyorlash",
        "Arentik — 1-blok siyomka (3–4 ta video)",
        "Videolarni ko'rib chiqish + saralash",
        "Ovqat + dam olish",
        "Arentik — 2-blok siyomka (3–4 ta video)",
        "Story material siyomkasi",
        "Videolarni telefonga uzatish",
        "Kamera va joy tartibga solish",
        "Kommentlarga javob berish",
    ],
    "td": [
        "Kamera va yoritgich tayyorlash",
        "Tools Doctor — 1-blok siyomka (3–4 ta video)",
        "Videolarni ko'rib chiqish + saralash",
        "Ovqat + dam olish",
        "Tools Doctor — 2-blok siyomka (3–4 ta video)",
        "Story material siyomkasi",
        "Videolarni telefonga uzatish",
        "Kamera va joy tartibga solish",
        "Kommentlarga javob berish",
    ],
    "montaj": [
        "Videolarni tartiblab papkaga ajratish",
        "Montaj — 1-blok (3–4 ta video)",
        "Tavsif, hashtag, kalit so'zlar yozish",
        "Ovqat + dam olish",
        "Montaj — 2-blok + thumbnail",
        "Videolarni schedule qilib yuklash",
        "Story yuklash",
        "Kommentlarga javob + faollik",
        "Statistikani tekshirish",
    ],
    "montaj2": [
        "Arentik + TD videolarni tartiblab ajratish",
        "Montaj — 1-blok (Arentik videolar)",
        "Montaj — 2-blok (Tools Doctor videolar)",
        "Ovqat + dam olish",
        "Tavsif, hashtag yozish",
        "Videolarni schedule qilib yuklash",
        "Haftalik statistika tahlili",
        "Kelasi hafta uchun g'oyalar yozish",
        "Kommentlarga javob berish",
    ],
    "uzum": [
        "Mahsulotlarni tanlash va tayyorlash",
        "Mahsulot foto va video olish",
        "Ovqat + dam olish",
        "Tavsif, nom, kalit so'z yozish",
        "Qadoqlash va yuk yuborish",
        "SHDR: 1 ta Reels + 2 TG post",
        "Story yuklash (barcha sahifalar)",
        "Kommentlarga javob berish",
    ],
    "tahlil": [
        "Haftalik statistikani ko'rib chiqish",
        "Qaysi post ko'p views olganini aniqlash",
        "Kelasi hafta g'oyalar yozish",
        "Kelasi hafta siyomka rejasi tuzish",
        "Dam olish 😴",
    ],
}

def get_today_key():
    return datetime.now().strftime("%Y-%m-%d")

def get_day_index():
    return datetime.now().weekday()

def get_user_state(context, user_id):
    today = get_today_key()
    data = context.user_data.get("tracker", {})
    if data.get("date") != today:
        data = {"date": today, "checked": {}}
        context.user_data["tracker"] = data
    return data

def build_keyboard(checked, tasks):
    keyboard = []
    for i, task in enumerate(tasks):
        done = checked.get(i, False)
        icon = "✅" if done else "⬜"
        label = f"{icon} {task}"
        keyboard.append([InlineKeyboardButton(label, callback_data=f"toggle_{i}")])
    keyboard.append([InlineKeyboardButton("🔄 Yangilash", callback_data="refresh")])
    return InlineKeyboardMarkup(keyboard)

def build_message(day_cfg, tasks, checked):
    label = day_cfg["label"]
    done_count = sum(1 for i in range(len(tasks)) if checked.get(i, False))
    total = len(tasks)
    pct = int((done_count / total) * 100) if total else 0
    filled = int(pct / 10)
    bar = "🟥" * filled + "⬜" * (10 - filled)
    header = f"*{label}*\n{bar} *{pct}%*\n✅ {done_count}/{total} vazifa bajarildi\n"
    if done_count == total and total > 0:
        header += "\n🔥 *BARCHA VAZIFALAR BAJARILDI! AJOYIB!*"
    else:
        header += f"\n📌 _{total - done_count} ta qoldi_"
    return header

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    day_idx = get_day_index()
    cfg = DAY_CONFIG[day_idx]
    tasks = TASKS[cfg["type"]]
    state = get_user_state(context, update.effective_user.id)
    checked = state["checked"]
    text = build_message(cfg, tasks, checked)
    keyboard = build_keyboard(checked, tasks)
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=keyboard)

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    day_idx = get_day_index()
    cfg = DAY_CONFIG[day_idx]
    tasks = TASKS[cfg["type"]]
    state = get_user_state(context, query.from_user.id)
    checked = state["checked"]
    if query.data.startswith("toggle_"):
        idx = int(query.data.split("_")[1])
        checked[idx] = not checked.get(idx, False)
        state["checked"] = checked
    text = build_message(cfg, tasks, checked)
    keyboard = build_keyboard(checked, tasks)
    await query.edit_message_text(text, parse_mode="Markdown", reply_markup=keyboard)

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bugun", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("Bot ishga tushdi...")
    app.run_polling()

if __name__ == "__main__":
    main()
