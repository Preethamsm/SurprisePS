# backend/app/routes/approvals.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
import sqlite3
from ..config import DATABASE_PATH

router = APIRouter(prefix="/api/approvals", tags=["Approvals"])

class Approval(BaseModel):
    id: int
    expense_id: int
    approver_id: int
    approval_level: int
    status: str
    comments: str | None

@router.get("/", response_model=List[Approval])
async def get_approvals():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, expense_id, approver_id, approval_level, status, comments FROM approvals")
    approvals = cursor.fetchall()
    conn.close()
    return [Approval(id=a[0], expense_id=a[1], approver_id=a[2], approval_level=a[3], status=a[4], comments=a[5]) for a in approvals]
