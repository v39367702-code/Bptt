from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# 🔴 YOUR 3 CHANNEL IDs (Replace with yours)
CHANNEL_1 = -1003768825669  # @yourchannel1
CHANNEL_2 = -1003789116375  # @yourchannel2  
CHANNEL_3 = -1003782128357  # @yourchannel3

REQUIRED_CHANNELS = [CHANNEL_1, CHANNEL_2, CHANNEL_3]

async def check_membership(user_id, context):
    """Check if user joined ALL 3 channels"""
    for channel_id in REQUIRED_CHANNELS:
        try:
            member = await context.bot.get_chat_member(channel_id, user_id)
            if member.status in ["left", "kicked", "restricted"]:
                return False, channel_id
        except Exception as e:
            print(f"Error checking {channel_id}: {e}")
            return False, channel_id
    return True, None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_name = update.effective_user.first_name
    
    is_member, missing_channel = await check_membership(user_id, context)
    
    if not is_member:
        # 🚫 FORCE JOIN - Block karate
        buttons = [
            [InlineKeyboardButton("📢 Join Channel 1", url="https://t.me/yourchannel1")],
            [InlineKeyboardButton("📢 Join Channel 2", url="https://t.me/yourchannel2")],
            [InlineKeyboardButton("📢 Join Channel 3", url="https://t.me/yourchannel3")],
            [InlineKeyboardButton("✅ I Joined All - Verify", callback_data="verify_join")]
        ]
        
        await update.message.reply_text(
            f"""🚫 **Hey {user_name}!**

**⚠️ Access Denied**

You must join **ALL 3 Channels** to use this bot:

1️⃣ Channel 1  
2️⃣ Channel 2  
3️⃣ Channel 3  

⬇️ **Join all, then click Verify** ⬇️""",
            reply_markup=InlineKeyboardMarkup(buttons),
            parse_mode="Markdown"
        )
        return
    
    # ✅ Access Granted
    await update.message.reply_text(
        f"""✅ **Welcome {user_name}!**

🎉 You have full access now!

**Bot Commands:**
/help - Get help
/content - Access content
/support - Contact admin"""
    )

async def verify_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """When user clicks 'I Joined' button"""
    query = update.callback_query
    user_id = query.from_user.id
    
    await query.answer("Checking membership...")
    
    is_member, _ = await check_membership(user_id, context)
    
    if is_member:
        await query.edit_message_text(
            """✅ **Verification Successful!**

🎉 Welcome! You now have full access.

Use /start to see available commands!"""
        )
    else:
        await query.answer("❌ You haven't joined all channels yet!", show_alert=True)

# Run Bot
app = Application.builder().token("8595524043:AAEZU1uzBc1NswJOb-K5AkzOt0q8SuTGqds").build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(verify_callback, pattern="verify_join"))

print("🤖 Bot Started!")
app.run_polling()
