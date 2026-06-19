from datetime import date, datetime
from typing import Annotated

from pydantic import BaseModel, Field, field_validator

from app.expenses.constants import CATEGORIES


class ExpenseBase(BaseModel):
    amount: Annotated[float, Field(gt=0, description="Importe en euros, mayor que 0")]
    category: str = Field(..., description=f"Una de: {', '.join(CATEGORIES)}")
    description: str = Field(..., min_length=1, max_length=200)
    date: date

    @field_validator("category")
    @classmethod
    def category_must_be_valid(cls, v: str) -> str:
        if v not in CATEGORIES:
            raise ValueError(
                f"Categoría '{v}' no válida. Opciones: {', '.join(CATEGORIES)}"
            )
        return v

    @field_validator("description")
    @classmethod
    def description_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("La descripción no puede estar vacía.")
        return v.strip()


class ExpenseCreate(ExpenseBase):
    pass


class ExpenseUpdate(ExpenseBase):
    pass


class ExpenseRead(ExpenseBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class CategoryTotal(BaseModel):
    category: str
    total: float
    count: int


class ExpenseSummary(BaseModel):
    total: float
    count: int
    by_category: list[CategoryTotal]
