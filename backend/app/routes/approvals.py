from fastapi import APIRouter, HTTPException
from typing import List
from pydantic import BaseModel
import sqlite3
from ..config import DATABASE_PATH

router = APIRouter(prefix="/api/approvals", tags=["Approvals"])

# ---------------- Pydantic Models ----------------
class Approval(BaseModel):
    id: int
    expense_id: int
    approver_id: int
    approval_level: int
    status: str
    comments: str | None = None
    approved_at: str | None = None

# ---------------- ROUTES ----------------
@router.get("/", response_model=List[Approval])
async def get_approvals():
    with sqlite3.connect(DATABASE_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, expense_id, approver_id, approval_level, status, comments, approved_at FROM approvals"
        )
        approvals = cursor.fetchall()
    return [
        Approval(
            id=a[0],
            expense_id=a[1],
            approver_id=a[2],
            approval_level=a[3],
            status=a[4],
            comments=a[5],
            approved_at=a[6]
        )
        for a in approvals
    ]


@router.get("/{approval_id}", response_model=Approval)
async def get_approval(approval_id: int):
    with sqlite3.connect(DATABASE_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, expense_id, approver_id, approval_level, status, comments, approved_at FROM approvals WHERE id=?",
            (approval_id,)
        )
        approval = cursor.fetchone()
    if not approval:
        raise HTTPException(status_code=404, detail="Approval not found")
    return Approval(
        id=approval[0],
        expense_id=approval[1],
        approver_id=approval[2],
        approval_level=approval[3],
        status=approval[4],
        comments=approval[5],
        approved_at=approval[6]
    )


@router.put("/{approval_id}/approve")
async def approve_approval(approval_id: int, comments: str | None = None):
    with sqlite3.connect(DATABASE_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM approvals WHERE id=?", (approval_id,))
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Approval not found")
        if row[0] == "Approved":
            raise HTTPException(status_code=400, detail="Already approved")

        cursor.execute(
            "UPDATE approvals SET status='Approved', comments=?, approved_at=CURRENT_TIMESTAMP WHERE id=?",
            (comments, approval_id)
        )
        conn.commit()
    return {"message": f"Approval {approval_id} approved successfully"}


@router.put("/{approval_id}/reject")
async def reject_approval(approval_id: int, comments: str | None = None):
    with sqlite3.connect(DATABASE_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM approvals WHERE id=?", (approval_id,))
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Approval not found")
        if row[0] == "Rejected":
            raise HTTPException(status_code=400, detail="Already rejected")

        cursor.execute(
            "UPDATE approvals SET status='Rejected', comments=?, approved_at=CURRENT_TIMESTAMP WHERE id=?",
            (comments, approval_id)
        )
        conn.commit()
    return {"message": f"Approval {approval_id} rejected successfully"}
