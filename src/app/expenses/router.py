from datetime import date

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.expenses.constants import CATEGORIES
from app.expenses.schemas import ExpenseCreate, ExpenseRead, ExpenseSummary, ExpenseUpdate
from app.expenses.service import ExpenseService

router = APIRouter(prefix="/api/v1/expenses", tags=["expenses"])


def get_service(db: Session = Depends(get_db)) -> ExpenseService:
    return ExpenseService(db)


@router.get("/summary", response_model=ExpenseSummary)
def get_summary(
    category: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    service: ExpenseService = Depends(get_service),
) -> ExpenseSummary:
    """Resumen total y desglose por categoría. Acepta los mismos filtros que el listado."""
    return service.get_summary(category=category, date_from=date_from, date_to=date_to)


@router.get("", response_model=list[ExpenseRead])
def list_expenses(
    category: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    service: ExpenseService = Depends(get_service),
) -> list[ExpenseRead]:
    """Lista de gastos con filtros opcionales por categoría y rango de fechas."""
    return service.list_expenses(
        category=category, date_from=date_from, date_to=date_to
    )


@router.post("", response_model=ExpenseRead, status_code=status.HTTP_201_CREATED)
def create_expense(
    data: ExpenseCreate,
    service: ExpenseService = Depends(get_service),
) -> ExpenseRead:
    return service.create_expense(data)


@router.get("/{expense_id}", response_model=ExpenseRead)
def get_expense(
    expense_id: int,
    service: ExpenseService = Depends(get_service),
) -> ExpenseRead:
    return service.get_expense(expense_id)


@router.put("/{expense_id}", response_model=ExpenseRead)
def update_expense(
    expense_id: int,
    data: ExpenseUpdate,
    service: ExpenseService = Depends(get_service),
) -> ExpenseRead:
    return service.update_expense(expense_id, data)


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(
    expense_id: int,
    service: ExpenseService = Depends(get_service),
) -> None:
    service.delete_expense(expense_id)


@router.get("/meta/categories", response_model=list[str], tags=["meta"])
def list_categories() -> list[str]:
    """Devuelve la lista de categorías permitidas."""
    return CATEGORIES
