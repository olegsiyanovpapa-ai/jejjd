import os
import asyncio
import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo

# Твой токен
API_TOKEN = "8311144732:AAH19JrVM9jwXrimqHJpivfFu8fr1Ekw_ig"

# ВАЖНО: Telegram требует HTTPS для WebApp!
# Сюда нужно вписать домен твоего сервера, когда ты его привяжешь (например, https://mybot.com)
# Пока оставим твой старый URL, но на VPS тебе понадобится домен с SSL.
APP_URL = "https://portal-xkro.onrender.com" 

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# Запуск бота вместе с сервером
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 Запуск портала...")
    task = asyncio.create_task(dp.start_polling(bot))
    yield
    print("🛑 Остановка портала...")
    task.cancel()

app = FastAPI(lifespan=lifespan)

# Раздаем статику (картинки, которые ты загрузил)
app.mount("/static", StaticFiles(directory="."), name="static")

@app.get("/", response_class=HTMLResponse)
async def index():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

@dp.message(Command("start"))
async def start_cmd(m: types.Message):
    # Создаем кнопку WebApp
    web_app = WebAppInfo(url=APP_URL)
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🌌 Войти в портал", web_app=web_app)]
    ])
    
    await m.answer(
        f"⚡️ **Приветствую, {m.from_user.first_name}!**\n\nСистема полностью обновлена. Тебя ждет новый интерфейс, новые режимы и улучшенные анимации.\n\nЖми на кнопку ниже, чтобы открыть портал:",
        reply_markup=markup, 
        parse_mode="Markdown"
    )

if __name__ == "__main__":
    # Для запуска на VPS ставим хост 0.0.0.0
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port)