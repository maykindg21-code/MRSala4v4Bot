from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
import sqlite3, asyncio

TOKEN = 8501931064:AAEyDFlzxngfvUqeW9Uic7hPhT9ARMQcZ4w

# Banco
conn = sqlite3.connect("database.db", check_same_thread=False)
cur = conn.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, saldo INTEGER DEFAULT 5, go INTEGER DEFAULT 5)")
cur.execute("CREATE TABLE IF NOT EXISTS salas (user INTEGER, sala TEXT)")
conn.commit()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = [
        [InlineKeyboardButton("🔥 Criar Sala 4v4", callback_data="criar")],
        [InlineKeyboardButton("⏱️ Tempo do GO", callback_data="tempo")],
        [InlineKeyboardButton("💰 Saldo", callback_data="saldo")],
        [InlineKeyboardButton("📊 Histórico", callback_data="historico")]
    ]
    await update.message.reply_text(
        "Opa, o que deseja?",
        reply_markup=InlineKeyboardMarkup(kb)
    )

async def criar_sala(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user = query.from_user.id

    cur.execute("INSERT OR IGNORE INTO users (id) VALUES (?)", (user,))
    cur.execute("SELECT saldo, go FROM users WHERE id=?", (user,))
    saldo, go = cur.fetchone()

    if saldo <= 0:
        await query.edit_message_text("❌ Você não tem saldo de salas.")
        return

    context.user_data["aguardando"] = True
    await query.edit_message_text("📌 Envie:\n/sala ID SENHA")

async def sala(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user.id
    try:
        sala_id, senha = context.args
    except:
        await update.message.reply_text("❌ Use: /sala ID SENHA")
        return

    cur.execute("SELECT saldo, go FROM users WHERE id=?", (user,))
    saldo, go = cur.fetchone()

    if saldo <= 0:
        await update.message.reply_text("❌ Sem saldo.")
        return

    cur.execute("UPDATE users SET saldo=saldo-1 WHERE id=?", (user,))
    cur.execute("INSERT INTO salas VALUES (?,?)", (user, sala_id))
    conn.commit()

    msg = f"""🔥 SALA 4V4 APOSTADO – OFICIAL 🔥

🆔 ID: {sala_id}
🔐 Senha: {senha}

🎮 Modo: Contra Squad (4v4 Apostado)
🗺️ Mapa: Bermuda
🏁 Rodadas: 13
💰 Economia: 9999 de ouro por round

⏱️ GO automático em: {go} minutos
⚠️ Não usar outro comando até que a sala seja criada

Boa partida a todos! 🔥
"""

    await update.message.reply_text(msg)
    await asyncio.sleep(go * 60)
    await update.message.reply_text("🚨 GO GO GO 🚨\n🔥 SALA LIBERADA 🔥")

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    if q.data == "criar":
        await criar_sala(update, context)
    elif q.data == "saldo":
        cur.execute("SELECT saldo FROM users WHERE id=?", (q.from_user.id,))
        saldo = cur.fetchone()[0]
        await q.edit_message_text(f"💰 Seu saldo: {saldo} salas")

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("sala", sala))
app.add_handler(CallbackQueryHandler(buttons))
app.run_polling()
