import csv
from io import StringIO
from typing import Optional
from fastapi import APIRouter, UploadFile, File
from app.db import get_conn

router = APIRouter(prefix="/import", tags=["import"])

@router.post("/csv")
async def import_csv(user_id: int, file: UploadFile = File(...)):
    """
    POST /import/csv?user_id=1  (file upload)
    CSV columns:
    txn_date,amount,txn_type,merchant,notes,category_id(optional)
    """
    content = await file.read()
    text = content.decode("utf-8", errors="ignore")

    reader = csv.DictReader(StringIO(text))
    required = {"txn_date", "amount", "txn_type"}
    if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
        return {"error": f"CSV must include columns: {sorted(list(required))}. Found: {reader.fieldnames}"}

    conn = get_conn()
    cur = conn.cursor()

    inserted = 0
    errors = []

    for line_no, row in enumerate(reader, start=2):
        try:
            txn_date = row.get("txn_date")
            amount = float(row.get("amount"))
            txn_type = row.get("txn_type")

            merchant = (row.get("merchant") or "").strip() or None
            notes = (row.get("notes") or "").strip() or None

            cat = (row.get("category_id") or "").strip()
            category_id: Optional[int] = int(cat) if cat else None

            cur.execute(
                """
                INSERT INTO transactions (user_id, category_id, txn_type, amount, txn_date, merchant, notes)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (user_id, category_id, txn_type, amount, txn_date, merchant, notes),
            )
            inserted += 1
        except Exception as e:
            errors.append({"line": line_no, "error": str(e), "row": row})

    conn.commit()
    cur.close()
    conn.close()

    return {"inserted": inserted, "errors": errors[:10]}