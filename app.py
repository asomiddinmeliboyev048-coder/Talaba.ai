import asyncio
import logging
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from bot import run_polling
from config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    polling_task = asyncio.create_task(run_polling(), name="telegram-polling")
    app.state.polling_task = polling_task
    try:
        yield
    finally:
        polling_task.cancel()
        with suppress(asyncio.CancelledError):
            await polling_task


app = FastAPI(title="Talaba AI", version="0.1.0", lifespan=lifespan)


@app.get("/")
async def root():
    return {"name": "Talaba AI", "status": "running"}


@app.get("/health")
async def health():
    task = getattr(app.state, "polling_task", None)
    bot_running = task is not None and not task.done()
    status_code = 200 if bot_running else 503
    return JSONResponse(
        status_code=status_code,
        content={"status": "ok" if bot_running else "degraded", "bot_polling": bot_running},
    )
