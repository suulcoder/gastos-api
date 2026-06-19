from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.expenses.models import Expense
from app.expenses.schemas import ExpenseCreate, ExpenseUpdate


class ExpenseRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_all(
        self,
        *,
        category: str | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> list[Expense]:
        stmt = select(Expense).order_by(Expense.date.desc(), Expense.id.desc())
        if category:
            stmt = stmt.where(Expense.category == category)
        if date_from:
            stmt = stmt.where(Expense.date >= date_from)
        if date_to:
            stmt = stmt.where(Expense.date <= date_to)
        return list(self.db.scalars(stmt).all())

    def get_by_id(self, expense_id: int) -> Expense | None:
        return self.db.get(Expense, expense_id)

    def create(self, data: ExpenseCreate) -> Expense:
        expense = Expense(**data.model_dump())
        self.db.add(expense)
        self.db.commit()
        self.db.refresh(expense)
        return expense

    def update(self, expense: Expense, data: ExpenseUpdate) -> Expense:
        for field, value in data.model_dump().items():
            setattr(expense, field, value)
        self.db.commit()
        self.db.refresh(expense)
        return expense

    def delete(self, expense: Expense) -> None:
        self.db.delete(expense)
        self.db.commit()

    def get_summary(
        self,
        *,
        category: str | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> list[tuple[str, float, int]]:
        """Returns rows of (category, total_amount, count)."""
        stmt = (
            select(
                Expense.category,
                func.sum(Expense.amount).label("total"),
                func.count(Expense.id).label("count"),
            )
            .group_by(Expense.category)
            .order_by(func.sum(Expense.amount).desc())
        )
        if category:
            stmt = stmt.where(Expense.category == category)
        if date_from:
            stmt = stmt.where(Expense.date >= date_from)
        if date_to:
            stmt = stmt.where(Expense.date <= date_to)
        return self.db.execute(stmt).all()  # type: ignore[return-value]

    def count(self) -> int:
        return self.db.scalar(select(func.count()).select_from(Expense)) or 0
