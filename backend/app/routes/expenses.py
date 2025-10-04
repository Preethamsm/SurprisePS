# backend/app/routes/expenses.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
import sqlite3
from ..config import DATABASE_PATH

router = APIRouter(prefix="/api/expenses", tags=["Expenses"])

class Expense(BaseModel):
    id: int
    employee_id: int
    amount: float
    category: str
    description: str | None
    status: str

@router.get("/", response_model=List[Expense])
async def get_expenses():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, employee_id, amount, category, description, status FROM expenses")
    expenses = cursor.fetchall()
    conn.close()
    return [Expense(id=e[0], employee_id=e[1], amount=e[2], category=e[3], description=e[4], status=e[5]) for e in expenses]
