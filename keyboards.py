from aiogram.utils.keyboard import InlineKeyboardBuilder
from storage import get_available_dates, get_available_times


def main_menu():
    kb = InlineKeyboardBuilder()
    kb.button(text="💅 Записаться на маникюр", callback_data="book")
    kb.button(text="📋 Мои записи", callback_data="my_appointments")
    kb.adjust(1)
    return kb.as_markup()


def dates_keyboard():
    kb = InlineKeyboardBuilder()

    dates = get_available_dates()
    if not dates:
        kb.button(
            text="❌ Нет доступных дат",
            callback_data="no_dates"
        )
        return kb.as_markup()

    for date in dates:
        kb.button(
            text=date,
            callback_data=f"date_{date}"
        )

    kb.adjust(2)
    return kb.as_markup()


def time_keyboard(date):
    kb = InlineKeyboardBuilder()

    times = get_available_times(date)
    if not times:
        kb.button(
            text="❌ Нет свободного времени",
            callback_data="no_times"
        )
        return kb.as_markup()

    for time in times:
        kb.button(
            text=time,
            callback_data=f"time_{date}_{time}"
        )

    kb.adjust(2)
    return kb.as_markup()
