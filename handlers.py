from aiogram import F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from aiogram.utils.keyboard import InlineKeyboardBuilder

from keyboards import main_menu, dates_keyboard, time_keyboard
from storage import (
    add_appointment,
    get_user_appointments,
    delete_appointment
)
from config import ADMIN_ID

user_data = {}


def register_handlers(dp, bot):

    # ---------- START ----------

    @dp.message(CommandStart())
    async def start(message: Message):
        await message.answer(
            "Привет! Я бот для записи на маникюр 💅",
            reply_markup=main_menu()
        )

    # ---------- ЗАПИСЬ ----------

    @dp.callback_query(F.data == "book")
    async def book(callback: CallbackQuery):
        user_data[callback.from_user.id] = {}
        await callback.message.answer(
            "Выберите дату:",
            reply_markup=dates_keyboard()
        )
        await callback.answer()

    @dp.callback_query(F.data.startswith("date_"))
    async def choose_date(callback: CallbackQuery):
        date = callback.data.split("_")[1]
        user_data[callback.from_user.id]["date"] = date
        await callback.message.answer(
            "Выберите время:",
            reply_markup=time_keyboard(date)
        )
        await callback.answer()

    @dp.callback_query(F.data.startswith("time_"))
    async def choose_time(callback: CallbackQuery):
        _, date, time = callback.data.split("_")
        user_data[callback.from_user.id]["time"] = time
        await callback.message.answer("Введите ваше имя:")
        await callback.answer()

    @dp.message()
    async def get_data(message: Message):
        uid = message.from_user.id
        if uid not in user_data:
            return

        if "name" not in user_data[uid]:
            user_data[uid]["name"] = message.text
            await message.answer("Введите номер телефона:")
            return

        if "phone" not in user_data[uid]:
            user_data[uid]["phone"] = message.text
            data = user_data[uid]

            username = message.from_user.username
            if not username:
                username = "без username"
            else:
                username = f"@{username}"

            add_appointment(
                data["date"],
                data["time"],
                data["name"],
                data["phone"],
                username
            )

            await message.answer(
                "✅ Вы успешно записаны!",
                reply_markup=main_menu()
            )

            await bot.send_message(
                ADMIN_ID,
                "📌 Новая запись на маникюр.\n"
                "Проверь файл appointments.xlsx"
            )

            user_data.pop(uid)

    # ---------- МОИ ЗАПИСИ ----------

    @dp.callback_query(F.data == "my_appointments")
    async def my_appointments(callback: CallbackQuery):
        username = callback.from_user.username
        if not username:
            await callback.message.answer(
                "У вас нет username в Telegram.\n"
                "Добавьте его в настройках профиля."
            )
            await callback.answer()
            return

        username = f"@{username}"
        rows = get_user_appointments(username)

        if not rows:
            await callback.message.answer(
                "У вас пока нет записей.",
                reply_markup=main_menu()
            )
            await callback.answer()
            return

        for r in rows:
            kb = InlineKeyboardBuilder()
            kb.button(
                text="❌ Отменить запись",
                callback_data=f"cancel_{r[0]}_{r[1]}"
            )

            await callback.message.answer(
                f"📅 {r[0]} в {r[1]}",
                reply_markup=kb.as_markup()
            )

        await callback.answer()

    # ---------- ОТМЕНА ЗАПИСИ ----------

    @dp.callback_query(F.data.startswith("cancel_"))
    async def cancel_appointment(callback: CallbackQuery):
        username = callback.from_user.username
        if not username:
            await callback.answer()
            return

        _, date, time = callback.data.split("_")
        username = f"@{username}"

        success = delete_appointment(username, date, time)

        if success:
            await callback.message.answer("❌ Запись отменена.")
            await bot.send_message(
                ADMIN_ID,
                f"❗ Клиент {username} отменил запись\n{date} {time}"
            )
        else:
            await callback.message.answer(
                "⚠️ Не удалось отменить запись."
            )

        await callback.answer()
