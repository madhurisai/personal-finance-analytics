from fastapi import APIRouter
from pydantic import BaseModel
from app.db import get_conn

router = APIRouter(prefix="/categories", tags=["categories"])

# ---- Request body model ----
class CategoryCreate(BaseModel):
    user_id: int
    name: str
    type: str  # "income" or "expense"


@router.get("")
def list_categories(user_id: int):
    """
    Example:
    GET /categories?user_id=1
    """
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, user_id, name, type FROM categories WHERE user_id=%s ORDER BY id DESC",
        (user_id,),
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


@router.post("")
def create_category(payload: CategoryCreate):
    """
    Example:
    POST /categories
    Body: {"user_id":1,"name":"Food","type":"expense"}
    """
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO categories (user_id, name, type)
        VALUES (%s, %s, %s)
        RETURNING id, user_id, name, type
        """,
        (payload.user_id, payload.name, payload.type),
    )
    row = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return row
