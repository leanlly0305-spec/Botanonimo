# anon_bot.py
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, CommandHandler, filters

# ========== CONFIG ==========
BOT_TOKEN = "8255119030:AAHe093LZATA5k48ZGpE2QLkn3dZI5Ts5Ow"
TARGET_CHAT_ID = "-1003117624775"  
# ============================

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

# (Opcional) generar y guardar pseudónimos por usuario
pseudonyms = {}
def get_pseudonym(user_id):
    if user_id in pseudonyms:
        return pseudonyms[user_id]
    # ejemplo simple: USER + nº
    pname = f"Usuario#{len(pseudonyms)+1}"
    pseudonyms[user_id] = pname
    return pname

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Hola — envíame lo que quieras publicar de forma anónima y yo lo publicaré en el canal."
    )

async def handle_private_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Recibe mensajes en privado y los publica anónimamente en TARGET_CHAT_ID."""
    msg = update.effective_message
    user = update.effective_user

    # Construir texto anónimo (puedes cambiar a solo bot sin pseudónimo)
    pseud = get_pseudonym(user.id)
    header = f"📨 Mensaje anónimo — {pseud}\n\n"

    # 1) Si es texto
    if msg.text:
        text_to_send = header + msg.text
        await context.bot.send_message(chat_id=TARGET_CHAT_ID, text=text_to_send)
        await msg.reply_text("Publicado anónimamente ✅")

    # 2) Si tiene foto(s) o media - usar copy_message para mantener calidad y sin 'forwarded from'
    elif msg.photo or msg.document or msg.video or msg.audio:
        # copy_message envía la misma media pero como bot (sin 'forward from')
        caption = (header + (msg.caption or ""))[:1024]  # Telegram limita captions
        await context.bot.copy_message(chat_id=TARGET_CHAT_ID,
                                       from_chat_id=msg.chat_id,
                                       message_id=msg.message_id,
                                       caption=caption)
        await msg.reply_text("Archivo publicado anónimamente ✅")

    else:
        # Otros tipos: stickers, voice, location, etc.
        try:
            # Intentamos copiar cualquier tipo de mensaje
            caption = header
            await context.bot.copy_message(chat_id=TARGET_CHAT_ID,
                                           from_chat_id=msg.chat_id,
                                           message_id=msg.message_id)
            await msg.reply_text("Publicado anónimamente ✅")
        except Exception as e:
            log.exception("No se pudo reenviar el mensaje")
            await msg.reply_text("No pude publicar ese tipo de mensaje. Intenta con texto o archivo.")

async def handle_group_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Opcional: Si quieres permitir envíos desde grupos usando /anon <texto>"""
    msg = update.effective_message
    if not msg.text:
        return
    # ejemplo: /anon hola esto es anónimo
    if msg.text.startswith("/anon "):
        text = msg.text.split(" ", 1)[1]
        await context.bot.send_message(chat_id=TARGET_CHAT_ID, text=f"📨 Mensaje anónimo\n\n{text}")
        await msg.reply_text("Publicado anónimamente ✅")

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    # Handlers
    app.add_handler(CommandHandler("start", start))
    # Mensajes privados -> publicar anónimo
    app.add_handler(MessageHandler(filters.ChatType.PRIVATE & ~filters.StatusUpdate.ALL, handle_private_message))
    # (Opcional) mensajes / comandos en grupos
    app.add_handler(MessageHandler(filters.ChatType.GROUPS & filters.TEXT & filters.Command("anon"), handle_group_message))

    print("Bot arrancando...")
    app.run_polling(poll_interval=1.0)

if __name__ == "__main__":
    main()
