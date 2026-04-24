import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from config import BOT_TOKEN, ADMIN_ID

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# --- ГОЛОВНЕ МЕНЮ ---
main_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📅 Записатися")],
        [KeyboardButton(text="💰 Ціни"), KeyboardButton(text="📍 Адреса")]
    ],
    resize_keyboard=True
)

@dp.message(F.text == "/start")
async def start(message: Message):
    await message.answer(
        "Привіт! 👋\nЛаскаво просимо до барбершопу\n\nОберіть дію:",
        reply_markup=main_kb
    )

# --- ЦІНИ ---
@dp.message(F.text == "💰 Ціни")
async def prices(message: Message):
    await message.answer(
        "✂️ Стрижка — 300 грн\n🧔 Борода — 200 грн\n💇‍♂️ Комплекс — 450 грн"
    )

# --- АДРЕСА ---
@dp.message(F.text == "📍 Адреса")
async def address(message: Message):
    await message.answer(
        "м. Ваше місто, вул. Центральна 1"
    )

# --- ПОЧАТОК ЗАПИСУ ---
@dp.message(F.text == "📅 Записатися")
async def booking(message: Message):
    kb = InlineKeyboardBuilder()
    kb.button(text="✂️ Стрижка", callback_data="service_hair")
    kb.button(text="🧔 Борода", callback_data="service_beard")
    kb.button(text="💇‍♂️ Комплекс", callback_data="service_full")

    await message.answer("Оберіть послугу:", reply_markup=kb.as_markup())

# --- ВИБІР ПОСЛУГИ ---
@dp.callback_query(F.data.startswith("service"))
async def choose_date(callback: CallbackQuery):
    service = callback.data.split("_")[1]

    kb = InlineKeyboardBuilder()
    kb.button(text="Сьогодні", callback_data=f"date_today_{service}")
    kb.button(text="Завтра", callback_data=f"date_tomorrow_{service}")

    await callback.message.answer("Оберіть дату:", reply_markup=kb.as_markup())

# --- ВИБІР ДАТИ ---
@dp.callback_query(F.data.startswith("date"))
async def choose_time(callback: CallbackQuery):
    parts = callback.data.split("_")
    date = parts[1]
    service = parts[2]

    kb = InlineKeyboardBuilder()
    for time in ["10:00", "12:00", "14:00", "16:00"]:
        kb.button(text=time, callback_data=f"time_{time}_{date}_{service}")

    await callback.message.answer("Оберіть час:", reply_markup=kb.as_markup())

# --- ПІДТВЕРДЖЕННЯ ---
@dp.callback_query(F.data.startswith("time"))
async def confirm(callback: CallbackQuery):
    _, time, date, service = callback.data.split("_")

    text = f"""
Ваш запис:

Послуга: {service}
Дата: {date}
Час: {time}

Підтвердити?
"""

    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Так", callback_data=f"confirm_{time}_{date}_{service}")
    kb.button(text="❌ Ні", callback_data="cancel")

    await callback.message.answer(text, reply_markup=kb.as_markup())

# --- ПІДТВЕРДЖЕНО ---
@dp.callback_query(F.data.startswith("confirm"))
async def confirmed(callback: CallbackQuery):
    _, time, date, service = callback.data.split("_")

    user = callback.from_user

    await callback.message.answer("Дякуємо! Ви записані ✅")

    # повідомлення адміну
    await bot.send_message(
        ADMIN_ID,
        f"🔥 Новий запис\n\n"
        f"Ім’я: {user.full_name}\n"
        f"Послуга: {service}\n"
        f"Дата: {date}\n"
        f"Час: {time}"
    )

# --- ЗАПУСК ---
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
