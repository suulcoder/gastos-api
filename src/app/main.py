from contextlib import asynccontextmanager
from datetime import date
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.expenses.models import Expense  # noqa: F401 — required for Base metadata
from app.expenses.router import router as expenses_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    Base.metadata.create_all(bind=engine)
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
        if db.query(Expense).count() > 0:
            return
        seed_data = [
            Expense(
                amount=42.50,
                category="Comida",
                description="Supermercado semanal",
                date=date(2024, 6, 10),
            ),
            Expense(
                amount=15.00,
                category="Transporte",
                description="Abono mensual metro",
                date=date(2024, 6, 11),
            ),
            Expense(
                amount=9.99,
                category="Ocio",
                description="Suscripción streaming",
                date=date(2024, 6, 12),
            ),
            Expense(
                amount=23.75,
                category="Material de oficina (OBS)",
                description="Cuaderno y bolígrafos",
                date=date(2024, 6, 13),
            ),
        ]
        db.add_all(seed_data)
        db.commit()
    finally:
        db.close()
