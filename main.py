import os
import asyncio
from telegram import InlineQueryResultAudio, Update
from telegram.ext import ApplicationBuilder, InlineQueryHandler, ContextTypes, CommandHandler

from config import BOT_TOKEN, OWNER_ID
from utils import load_json, save_json

# ---------------- DATA ----------------
DATA_DIR = "./data"
FILEID_FILE = f"{DATA_DIR}/file_ids.json"
BROKEN_FILE = f"{DATA_DIR}/broken.json"
USERS_FILE = f"{DATA_DIR}/users.json"

os.makedirs(DATA_DIR, exist_ok=True)

fileid_json = load_json(FILEID_FILE, {})
broken_json = load_json(BROKEN_FILE, [])
users_json = load_json(USERS_FILE, [])

# ---------------- HELPERS ----------------
async def add_user(uid: int):
    if uid not in users_json:
        users_json.append(uid)
        save_json(USERS_FILE, users_json)

def mark_broken(query: str):
    if query not in broken_json:
        broken_json.append(query)
        save_json(BROKEN_FILE, broken_json)

def search_cached_audio(query: str, limit: int = 10):
    q = query.lower()
    results = []
    for key, fid in fileid_json.items():
        if q in key:
            results.append((key, fid))
            if len(results) >= limit:
                break
    return results

# ---------------- INLINE ----------------
async def inline_cached_audio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.inline_query.query.strip()
    if not query:
        return

    await add_user(update.inline_query.from_user.id)

    results = []
    matches = search_cached_audio(query)
    for key, fid in matches:
        results.append(
            InlineQueryResultAudio(
                id=key,
                audio_url=f"tg://file?id={fid}",  # Telegram CDN reuse
                title=key
            )
        )

    await update.inline_query.answer(results, cache_time=3600)

# ---------------- COMMANDS ----------------
async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await add_user(update.effective_user.id)
    await update.message.reply_text(
        "🎵 This bot serves cached inline audio only.\nType @opsxyehsunobot <song name> in any chat."
    )

async def stats_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    total_users = len(users_json)
    total_cache = len(fileid_json)
    await update.message.reply_text(f"Users: {total_users}\nCached Tracks: {total_cache}")

# ---------------- APP ----------------
app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(InlineQueryHandler(inline_cached_audio))
app.add_handler(CommandHandler("start", start_cmd))
app.add_handler(CommandHandler("stats", stats_cmd))

print("🚀 @opsxyehsunobot running")
app.run_polling()
