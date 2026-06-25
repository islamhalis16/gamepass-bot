import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
    ConversationHandler,
)

# ========== الإعدادات ==========
BOT_TOKEN = "8956868193:AAEGr89B7b-iYWjh1-4J0DAm-H4OiMKPygc"
OWNER_CHAT_ID = 8480193334

# ========== حالات المحادثة ==========
CHOOSE_TYPE, CHOOSE_DURATION, ENTER_CLIENT_NAME = range(3)

logging.basicConfig(level=logging.INFO)

# ========== أنواع الاشتراكات ==========
SUBSCRIPTIONS = {
    "ultimate_2": "🎮 Game Pass Ultimate - شهرين",
    "premium_1": "⭐ Game Pass Premium - شهر واحد",
}

# ========== بداية المحادثة ==========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🎮 Game Pass Ultimate - شهرين", callback_data="ultimate_2")],
        [InlineKeyboardButton("⭐ Game Pass Premium - شهر واحد", callback_data="premium_1")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "👋 مرحباً!\nاختر نوع الاشتراك المطلوب:",
        reply_markup=reply_markup
    )
    return CHOOSE_TYPE

# ========== اختيار نوع الاشتراك ==========
async def choose_type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data["subscription"] = SUBSCRIPTIONS[query.data]
    await query.edit_message_text(
        f"✅ تم اختيار: {SUBSCRIPTIONS[query.data]}\n\nأدخل اسم العميل:"
    )
    return ENTER_CLIENT_NAME

# ========== إدخال اسم العميل ==========
async def enter_client_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    client_name = update.message.text
    subscription = context.user_data.get("subscription")
    employee_name = update.message.from_user.first_name

    # رسالة تأكيد للموظف
    await update.message.reply_text(
        f"✅ تم إرسال الطلب بنجاح!\n\n"
        f"📋 الاشتراك: {subscription}\n"
        f"👤 العميل: {client_name}\n\n"
        f"⏳ انتظر الكود من المالك..."
    )

    # إشعار للمالك
    await context.bot.send_message(
        chat_id=OWNER_CHAT_ID,
        text=(
            f"🔔 طلب جديد!\n\n"
            f"👨‍💼 الموظف: {employee_name}\n"
            f"👤 العميل: {client_name}\n"
            f"📦 الاشتراك: {subscription}\n\n"
            f"✏️ أرسل الكود الآن للموظف عبر البوت"
        )
    )

    return ConversationHandler.END

# ========== إلغاء ==========
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ تم إلغاء الطلب.")
    return ConversationHandler.END

# ========== تشغيل البوت ==========
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            CHOOSE_TYPE: [CallbackQueryHandler(choose_type)],
            ENTER_CLIENT_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, enter_client_name)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(conv_handler)
    print("✅ البوت يعمل الآن...")
    app.run_polling()

if __name__ == "__main__":
    main()
