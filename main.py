import os
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery
from aiogram.webhook.aiohttp_server import SimpleRequestHandler
from aiohttp import web

BOT_TOKEN   = os.getenv("TG_BOT_TOKEN")         # токен бота
WEBHOOK_BASE= os.getenv("WEBHOOK_BASE")         # https://<your-app>.onrender.com
PORT        = int(os.getenv("PORT", "8080"))    # Render передаёт PORT

GAME_SHORT  = "sudoku_elq"
GAME_URL    = "https://spidernetint83.github.io/Sudoku_ELQ/"

bot = Bot(BOT_TOKEN)
dp  = Dispatcher()

@dp.message(F.text.regexp(r"^/(start|play)"))
async def play(msg: Message):
    await bot.send_game(chat_id=msg.chat.id, game_short_name=GAME_SHORT)

@dp.callback_query(F.game_short_name == GAME_SHORT)
async def game(cb: CallbackQuery):
    await bot.answer_callback_query(cb.id, url=GAME_URL)

async def on_startup(app: web.Application):
    # Привязываем вебхук к публичному URL Render
    await bot.set_webhook(f"{WEBHOOK_BASE}/webhook/{BOT_TOKEN}")

async def on_shutdown(app: web.Application):
    await bot.delete_webhook()

def build_app():
    app = web.Application()
    SimpleRequestHandler(dispatcher=dp, bot=bot).register(app, path=f"/webhook/{BOT_TOKEN}")
    app.router.add_get("/", lambda _: web.Response(text="ok"))  # health-check
    app.on_startup.append(on_startup)
    app.on_shutdown.append(on_shutdown)
    return app

if __name__ == "__main__":
    web.run_app(build_app(), host="0.0.0.0", port=PORT)
