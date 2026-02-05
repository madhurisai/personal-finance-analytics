from fastapi import APIRouter
from pydantic import BaseModel
from app.db import get_conn

router = APIRouter(prefix="/budgets", tags=["budgets"])

class BudgetCreate(BaseModel):
    user_id: int
    category_id: int
    month: int
    year: int
    limit_amount: float

@router.post("")
def create_budget(payload: BudgetCreate):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO budgets (user_id, category_id, month, year, limit_amount)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (user_id, category_id, month, year)
        DO UPDATE SET limit_amount = EXCLUDED.limit_amount
        RETURNING id, user_id, category_id, month, year, limit_amount
        """,
        (payload.user_id, payload.category_id, payload.month, payload.year, payload.limit_amount),
    )
    row = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return row

@router.get("")
def list_budgets(user_id: int, month: int, year: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT id, user_id, category_id, month, year, limit_amount
        FROM budgets
        WHERE user_id=%s AND month=%s AND year=%s
        ORDER BY category_id
        """,
        (user_id, month, year),
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"id": r["id"], "user_id": r["user_id"], "category_id": r["category_id"],
             "month": r["month"], "year": r["year"], "limit_amount": float(r["limit_amount"])} for r in rows]
