from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from app.db import get_conn

router = APIRouter(prefix="/transactions", tags=["transactions"])


class TransactionCreate(BaseModel):
    user_id: int
    category_id: Optional[int] = None
    txn_type: str  # "income" or "expense"
    amount: float
    txn_date: str  # "YYYY-MM-DD"
    merchant: Optional[str] = None
    notes: Optional[str] = None


@router.post("")
def create_transaction(payload: TransactionCreate):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO transactions (user_id, category_id, txn_type, amount, txn_date, merchant, notes)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING id, user_id, category_id, txn_type, amount, txn_date, merchant, notes
        """,
        (
            payload.user_id,
            payload.category_id,
            payload.txn_type,
            payload.amount,
            payload.txn_date,
            payload.merchant,
            payload.notes,
        ),
    )
    row = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return row


@router.get("")
def list_transactions(
    user_id: int,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    category_id: Optional[int] = None,
    txn_type: Optional[str] = None,
):
    """
    Examples:
    GET /transactions?user_id=1
    GET /transactions?user_id=1&start_date=2026-02-01&end_date=2026-02-28
    GET /transactions?user_id=1&category_id=1
    GET /transactions?user_id=1&txn_type=expense
    """
    conn = get_conn()
    cur = conn.cursor()

    query = """
        SELECT id, user_id, category_id, txn_type, amount, txn_date, merchant, notes
        FROM transactions
        WHERE user_id = %s
    """
    params = [user_id]

    if start_date:
        query += " AND txn_date >= %s"
        params.append(start_date)

    if end_date:
        query += " AND txn_date <= %s"
        params.append(end_date)

    if category_id:
        query += " AND category_id = %s"
        params.append(category_id)

    if txn_type:
        query += " AND txn_type = %s"
        params.append(txn_type)

    query += " ORDER BY txn_date DESC, id DESC"

    cur.execute(query, tuple(params))
    rows = cur.fetchall()

    cur.close()
    conn.close()
    return rows
