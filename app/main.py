from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os

from app.config import get_settings
from app.database import engine, Base
from app.routers import indicators, aaii

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = settings.google_application_credentials
    async with engine.begin() as conn:
        pass
    yield
    await engine.dispose()


app = FastAPI(
    title="AAII Indicator API",
    description="Read-only API for AAII sentiment indicator data",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["*"],
)

app.include_router(indicators.router)
app.include_router(aaii.router)


@app.get("/", tags=["health"])
async def root():
    return {"status": "healthy", "service": "aaii-indicator-api", "version": "1.0.0"}
