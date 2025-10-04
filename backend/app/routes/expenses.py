from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
import sqlite3
from datetime import date
from ..config import DATABASE_PATH

router = APIRouter(prefix="/api/expenses", tags=["Expenses"])

# ------------------- Pydantic Models -------------------
class Expense(BaseModel):
    id: int | None = None
    employee_id: int
    amount: float
    category: str
    description: str | None = None
    status: str | None = "Pending"
    expense_date:date=date.today()

# ------------------- GET Endpoints -------------------
@router.get("/", response_model=List[Expense])
async def get_expenses():
    with sqlite3.connect(DATABASE_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, employee_id, amount, category, description, status, expense_date FROM expenses"
        )
        rows = cursor.fetchall()

    expenses = [
        Expense(
            id=row[0],
            employee_id=row[1],
            amount=row[2],
            category=row[3],
            description=row[4],
            status=row[5],
            expense_date=row[6]
        )
        for row in rows
    ]
    return expenses

@router.get("/{expense_id}", response_model=Expense)
async def get_expense(expense_id: int):
    with sqlite3.connect(DATABASE_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, employee_id, amount, category, description, status, expense_date FROM expenses WHERE id=?",
            (expense_id,)
        )
        row = cursor.fetchone()

    if not row:
        raise HTTPException(status_code=404, detail="Expense not found")

    return Expense(
        id=row[0],
        employee_id=row[1],
        amount=row[2],
        category=row[3],
        description=row[4],
        status=row[5],
        expense_date=row[6]
    )

# ------------------- POST Endpoint -------------------
@router.post("/", response_model=Expense)
async def create_expense(expense: Expense):
    with sqlite3.connect(DATABASE_PATH) as conn:
        cursor = conn.cursor()
        # Use provided date or default to today
        expense_date = expense.expense_date or date.today()
        cursor.execute(
            """
            INSERT INTO expenses (employee_id, amount, category, description, status, expense_date)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (expense.employee_id, expense.amount, expense.category, expense.description, "Pending", expense_date)
        )
        conn.commit()
        expense.id = cursor.lastrowid

    return expense
