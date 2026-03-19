from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from flask import Flask
import threading
import os

# Keep alive server (prevents sleep)
app = Flask(__name__)

@app.route('/')
def home():
    return "🤖 Bot is running!"

def run():
    app.run(host='0.0.0.0', port=10000)

def keep_alive():
    t = threading.Thread(target=run)
    t.start()

keep_alive()  # Start immediately

# Bot token from env
BOT_TOKEN = os.environ.get("BOT_TOKEN")

# 🔴 YOUR 3 CHANNEL IDs (REPLACE THESE!)
CHANNEL_1 = -1001234567890
CHANNEL_2 = -1001234567891
CHANNEL_3 = -1001234567892

REQUIRED_CHANNELS = [CHANNEL_1, CHANNEL_2, CHANNEL_3]

async def check_membership(user_id, context):
    for channel_id in REQUIRED_CHANNELS:
        try:
            member = await context.bot.get_chat_member(channel_id, user_id)
            if member.status in ["left", "kicked"]:
                return False
        except:
            return False
    return True

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    if not await check_membership(user_id, context):
        buttons = [
            [InlineKeyboardButton("📢 Channel 1", url="https://t.me/yourchannel1")],
            [InlineKeyboardButton("📢 Channel 2", url="https://t.me/yourchannel2")],
            [InlineKeyboardButton("📢 Channel 3", url="https://t.me/yourchannel3")],
            [InlineKeyboardButton("✅ Verify Join", callback_data="verify")]
        ]
        
        await update.message.reply_text(
            "🚫 **Join ALL 3 Channels to Access!**",
            reply_markup=InlineKeyboardMarkup(buttons),
            parse_mode="Markdown"
        )
        return
    
    await update.message.reply_text("✅ **Welcome! Full Access Granted!**")

async def verify(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    
    if await check_membership(user_id, context):
        await query.edit_message_text("✅ **Verified! Welcome!**")
    else:
        await query.answer("❌ Join all channels first!", show_alert=True)

# Start bot
application = Application.builder().token(BOT_TOKEN).build()
application.add_handler(CommandHandler("start", start))
application.add_handler(CallbackQueryHandler(verify, pattern="verify"))

print("🤖 Bot is running 24/7...")
application.run_polling()
