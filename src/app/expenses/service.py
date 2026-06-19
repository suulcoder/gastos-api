from datetime import date

from sqlalchemy.orm import Session

from app.core.exceptions import bad_request, not_found
from app.expenses.models import Expense
from app.expenses.repository import ExpenseRepository
from app.expenses.schemas import (
    CategoryTotal,
    ExpenseCreate,
    ExpenseRead,
    ExpenseSummary,
    ExpenseUpdate,
)


class ExpenseService:
    def __init__(self, db: Session) -> None:
        self.repo = ExpenseRepository(db)

    def list_expenses(
        self,
        *,
        category: str | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> list[ExpenseRead]:
        if date_from and date_to and date_from > date_to:
            raise bad_request("'date_from' no puede ser posterior a 'date_to'.")
        expenses = self.repo.get_all(
            category=category, date_from=date_from, date_to=date_to
        )
        return [ExpenseRead.model_validate(e) for e in expenses]

    def get_expense(self, expense_id: int) -> ExpenseRead:
        expense = self._get_or_404(expense_id)
        return ExpenseRead.model_validate(expense)

    def create_expense(self, data: ExpenseCreate) -> ExpenseRead:
        expense = self.repo.create(data)
        return ExpenseRead.model_validate(expense)

    def update_expense(self, expense_id: int, data: ExpenseUpdate) -> ExpenseRead:
        expense = self._get_or_404(expense_id)
        updated = self.repo.update(expense, data)
        return ExpenseRead.model_validate(updated)

    def delete_expense(self, expense_id: int) -> None:
        expense = self._get_or_404(expense_id)
        self.repo.delete(expense)

    def get_summary(
        self,
        *,
        category: str | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> ExpenseSummary:
        if date_from and date_to and date_from > date_to:
            raise bad_request("'date_from' no puede ser posterior a 'date_to'.")
        rows = self.repo.get_summary(
            category=category, date_from=date_from, date_to=date_to
        )
        by_category = [
            CategoryTotal(category=cat, total=round(total, 2), count=count)
            for cat, total, count in rows
        ]
        grand_total = sum(item.total for item in by_category)
        grand_count = sum(item.count for item in by_category)
        return ExpenseSummary(
            total=round(grand_total, 2),
            count=grand_count,
            by_category=by_category,
        )

    def _get_or_404(self, expense_id: int) -> Expense:
        expense = self.repo.get_by_id(expense_id)
        if not expense:
            raise not_found("Gasto")
        return expense
