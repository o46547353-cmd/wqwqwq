import os
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

# Настраиваем логирование, чтобы видеть ошибки и статусы в консоли сервера
logging.basicConfig(level=logging.INFO)

# Получаем переменные окружения
BOT_TOKEN = os.environ["BOT_TOKEN"]
DATABASE_URL = os.environ["DATABASE_URL"]

# Настройка асинхронного движка БД
engine = create_async_engine(DATABASE_URL, echo=False)  # echo=False уберет лишний спам от SQL в логах
async_session = async_sessionmaker(engine, expire_on_commit=False)

# Импортируем middleware
from app.bot.middlewares import DbSessionMiddleware

async def main():
    # Настройка бота и диспетчера
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()

    # Подключаем middleware для работы с БД
    dp.update.middleware(DbSessionMiddleware(session_pool=async_session))

    # Удаляем вебхук на всякий случай (если он был привязан к токену ранее)
    await bot.delete_webhook(drop_pending_updates=True)

    try:
        logging.info("Бот успешно запущен в режиме Polling...")
        # Запускаем постоянный опрос серверов Telegram
        await dp.start_polling(bot)
    finally:
        # Корректное завершение работы при остановке контейнера
        await bot.session.close()
        await engine.dispose()

if __name__ == "__main__":
    # Запускаем асинхронный цикл
    asyncio.run(main())