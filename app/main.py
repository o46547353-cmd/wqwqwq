import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from aiogram import Bot, Dispatcher, types
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

BOT_TOKEN = os.environ["BOT_TOKEN"]
WEBHOOK_PATH = f"/bot/{BOT_TOKEN}"
WEBHOOK_URL = os.environ["WEBHOOK_URL"]

DATABASE_URL = os.environ["DATABASE_URL"]

# Setup SQLAlchemy Async Engine
engine = create_async_engine(DATABASE_URL, echo=True)
async_session = async_sessionmaker(engine, expire_on_commit=False)

# Setup Aiogram Bot & Dispatcher
from app.bot.middlewares import DbSessionMiddleware
bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()
dp.update.middleware(DbSessionMiddleware(session_pool=async_session))

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Set webhook
    await bot.set_webhook(url=WEBHOOK_URL,
                          allowed_updates=dp.resolve_used_update_types(),
                          drop_pending_updates=True)
    yield
    # Shutdown: Remove webhook and close engine
    await bot.delete_webhook()
    await bot.session.close()
    await engine.dispose()

app = FastAPI(lifespan=lifespan)

@app.post(WEBHOOK_PATH)
async def bot_webhook(request: Request):
    update = types.Update.model_validate(await request.json(), context={"bot": bot})
    await dp.feed_update(bot, update)
    return {"status": "ok"}

@app.get("/health")
async def health_check():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
