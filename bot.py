
import asyncio
import os
from aiohttp import web
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application

TOKEN = os.getenv("BOT_TOKEN")
HOST = os.getenv("RENDER_EXTERNAL_HOSTNAME")
PORT = int(os.getenv("PORT", 10000))

if not TOKEN or not HOST:
    raise RuntimeError("BOT_TOKEN yoki RENDER_EXTERNAL_HOSTNAME topilmadi")

bot = Bot(token=TOKEN)
dp = Dispatcher()

menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📐 Hisob-kitob")],
        [KeyboardButton(text="📦 Materiallar")]
    ],
    resize_keyboard=True
)

@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "🏠 Mebel Usta AI botiga xush kelibsiz!",
        reply_markup=menu
    )

@dp.message(F.text == "📐 Hisob-kitob")
async def hisob(message: Message):
    await message.answer(
        "Detal o‘lchamini yuboring.\n"
        "Masalan: 600x400x2"
    )

@dp.message(F.text == "📦 Materiallar")
async def material(message: Message):
    await message.answer("📦 Materiallar bo‘limi tayyorlanmoqda.")

@dp.message()
async def calculate(message: Message):
    try:
        parts = message.text.lower().replace("х", "x").split("x")
        uzunlik, eni, dona = map(float, parts)

        yuza = uzunlik * eni * dona / 1000000
        kromka = 2 * (uzunlik + eni) * dona / 1000

        await message.answer(
            f"📐 Hisob-kitob:\n"
            f"Yuza: {yuza:.3f} m²\n"
            f"Kromka: {kromka:.2f} metr"
        )
    except Exception:
        await message.answer("O‘lchamni 600x400x2 shaklida yuboring.")

async def on_startup(bot: Bot):
    await bot.set_webhook(f"https://{HOST}/webhook")

async def on_shutdown(bot: Bot):
    await bot.delete_webhook()

dp.startup.register(on_startup)
dp.shutdown.register(on_shutdown)

app = web.Application()
SimpleRequestHandler(
    dispatcher=dp,
    bot=bot
).register(app, path="/webhook")

setup_application(app, dp, bot=bot)

if __name__ == "__main__":
    web.run_app(app, host="0.0.0.0", port=PORT)

