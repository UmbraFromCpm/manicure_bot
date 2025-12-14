import asyncio
from aiogram import Bot, Dispatcher

from config import API_TOKEN
from handlers import register_handlers
from storage import init_file, storage_exists


async def main():
    if not storage_exists():
        init_file()
        print(
            "Таблица appointments.xlsx была создана.\n"
            "Заполните лист Schedule и перезапустите бота."
        )
        return

    bot = Bot(token=API_TOKEN)
    dp = Dispatcher()

    register_handlers(dp, bot)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
