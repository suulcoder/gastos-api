from contextlib import asynccontextmanager
from datetime import date, timedelta
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select

from app.core.config import settings
from app.core.database import SessionLocal, init_db
from app.expenses.models import Expense
from app.expenses.router import router as expenses_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    init_db()
    if settings.SEED_ON_STARTUP:
        _seed_if_empty()
    yield


app = FastAPI(
    title="Gestor de Gastos API",
    description="API REST para registrar y consultar gastos personales.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(expenses_router)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}


def _seed_if_empty() -> None:
    db = SessionLocal()
    try:
        count = db.scalar(select(func.count()).select_from(Expense)) or 0
        if count > 0:
            return
        today = date.today()
        seed_data = [
            Expense(
                amount=42.50,
                category="Comida",
                description="Supermercado semanal",
                date=today - timedelta(days=6),
            ),
            Expense(
                amount=15.00,
                category="Transporte",
                description="Abono mensual metro",
                date=today - timedelta(days=4),
            ),
            Expense(
                amount=9.99,
                category="Ocio",
                description="Suscripción streaming",
                date=today - timedelta(days=2),
            ),
            Expense(
                amount=23.75,
                category="Material de oficina (OBS)",
                description="Cuaderno y bolígrafos",
                date=today - timedelta(days=1),
            ),
        ]
        db.add_all(seed_data)
        db.commit()
    finally:
        db.close()
