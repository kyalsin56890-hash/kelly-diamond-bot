
import os
from telegram import Update
from telegram.ext import (
    Application,
    ChatMemberHandler,
    ContextTypes,
)

TOKEN = os.environ["BOT_TOKEN"]


async def member_update(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    change = update.chat_member
    if not change:
        return

    chat = change.chat
    old = change.old_chat_member
    new = change.new_chat_member

    if chat.type != "channel":
        return

    was_member = old.status in ("member", "administrator", "creator")
    has_left = new.status in ("left", "kicked")

    if was_member and has_left:
        user = new.user

        if user.is_bot:
            return

        try:
            await context.bot.ban_chat_member(
                chat_id=chat.id,
                user_id=user.id
            )
            print(f"Auto-banned user {user.id} from {chat.id}")
        except Exception as e:
            print(f"Ban failed: {e}")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "💜 Kelly Channel Guard is running!"
    )


def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(
        ChatMemberHandler(member_update, ChatMemberHandler.CHAT_MEMBER)
    )
    app.add_handler(
        __import__("telegram.ext", fromlist=["CommandHandler"])
        .CommandHandler("start", start)
    )

    url = os.environ["RENDER_EXTERNAL_URL"]

    app.run_webhook(
        listen="0.0.0.0",
        port=int(os.environ.get("PORT", 10000)),
        webhook_url=f"{url}/{TOKEN}",
        url_path=TOKEN,
        allowed_updates=["message", "chat_member"],
    )


if __name__ == "__main__":
    main()
