"""FastAPI application entrypoint.

Run with:  uvicorn app.main:app --reload --port 8000
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.routers import ai, complaints


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup (modern replacement for @app.on_event).
    init_db()
    yield


app = FastAPI(
    title="AI Customer Complaint Management System",
    description=(
        "Pharma QMS customer-complaint intake with a LangGraph + Groq agent that "
        "extracts structured complaint fields and classifies risk."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ai.router)
app.include_router(complaints.router)


@app.get("/api/health")
def health() -> dict:
    return {
        "status": "ok",
        "groq_enabled": settings.groq_enabled,
        "model": settings.groq_model,
        "offline_fallback": settings.allow_offline_fallback,
    }
