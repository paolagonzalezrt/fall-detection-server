from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database.connection import create_tables
from app.api.routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield


app = FastAPI(
    title="Fall Detection API",
    description="Central incident management service",
    version="1.0.0",
    lifespan=lifespan
)


app.include_router(router)


@app.get("/")
def home():
    return {
        "message": "Fall Detection API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }