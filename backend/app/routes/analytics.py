from fastapi import APIRouter
from typing import Optional
from app.db import get_conn

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary")
def monthly_summary(user_id: int, month: int, year: int):
    """
    GET /analytics/summary?user_id=1&month=2&year=2026
    Returns: total_income, total_expense, savings
    """
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT
          COALESCE(SUM(CASE WHEN txn_type='income' THEN amount END), 0) AS total_income,
          COALESCE(SUM(CASE WHEN txn_type='expense' THEN amount END), 0) AS total_expense
        FROM transactions
        WHERE user_id=%s
          AND EXTRACT(MONTH FROM txn_date)=%s
          AND EXTRACT(YEAR FROM txn_date)=%s
        """,
        (user_id, month, year),
    )

    row = cur.fetchone()
    cur.close()
    conn.close()

    total_income = float(row["total_income"])
    total_expense = float(row["total_expense"])
    return {
        "user_id": user_id,
        "month": month,
        "year": year,
        "total_income": total_income,
        "total_expense": total_expense,
        "savings": total_income - total_expense,
    }


@router.get("/by-category")
def by_category(user_id: int, month: int, year: int, txn_type: str = "expense"):
    """
    GET /analytics/by-category?user_id=1&month=2&year=2026&txn_type=expense
    Returns spending grouped by category
    """
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT
          c.name AS category,
          COALESCE(SUM(t.amount), 0) AS total
        FROM transactions t
        LEFT JOIN categories c ON c.id = t.category_id
        WHERE t.user_id=%s
          AND t.txn_type=%s
          AND EXTRACT(MONTH FROM t.txn_date)=%s
          AND EXTRACT(YEAR FROM t.txn_date)=%s
        GROUP BY c.name
        ORDER BY total DESC
        """,
        (user_id, txn_type, month, year),
    )

    rows = cur.fetchall()
    cur.close()
    conn.close()

    # Convert Decimal to float
    return [{"category": r["category"], "total": float(r["total"])} for r in rows]


@router.get("/trend")
def trend(user_id: int, txn_type: str = "expense", months: int = 6):
    """
    GET /analytics/trend?user_id=1&txn_type=expense&months=6
    Returns last N months totals
    """
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT
          TO_CHAR(DATE_TRUNC('month', txn_date), 'YYYY-MM') AS month,
          COALESCE(SUM(amount), 0) AS total
        FROM transactions
        WHERE user_id=%s AND txn_type=%s
        GROUP BY DATE_TRUNC('month', txn_date)
        ORDER BY DATE_TRUNC('month', txn_date) DESC
        LIMIT %s
        """,
        (user_id, txn_type, months),
    )

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return [{"month": r["month"], "total": float(r["total"])} for r in rows]

@router.get("/budget-vs-actual")
def budget_vs_actual(user_id: int, month: int, year: int):
    """
    GET /analytics/budget-vs-actual?user_id=1&month=2&year=2026
    Returns: category, budget_limit, actual_spend, remaining
    """
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT
          c.name AS category,
          b.limit_amount AS budget_limit,
          COALESCE(SUM(t.amount), 0) AS actual_spend
        FROM budgets b
        JOIN categories c ON c.id = b.category_id
        LEFT JOIN transactions t
          ON t.category_id = b.category_id
         AND t.user_id = b.user_id
         AND t.txn_type = 'expense'
         AND EXTRACT(MONTH FROM t.txn_date) = b.month
         AND EXTRACT(YEAR FROM t.txn_date) = b.year
        WHERE b.user_id=%s AND b.month=%s AND b.year=%s
        GROUP BY c.name, b.limit_amount
        ORDER BY c.name
        """,
        (user_id, month, year),
    )

    rows = cur.fetchall()
    cur.close()
    conn.close()

    result = []
    for r in rows:
        budget_limit = float(r["budget_limit"])
        actual_spend = float(r["actual_spend"])
        result.append(
            {
                "category": r["category"],
                "budget_limit": budget_limit,
                "actual_spend": actual_spend,
                "remaining": budget_limit - actual_spend,
            }
        )

    return result

@router.get("/recurring")
def recurring_expenses(user_id: int, min_months: int = 3):
    """
    GET /analytics/recurring?user_id=1&min_months=3
    Detect merchants appearing in multiple different months.
    """
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        WITH monthly AS (
          SELECT
            merchant,
            DATE_TRUNC('month', txn_date) AS m,
            SUM(amount) AS month_total,
            COUNT(*) AS month_count
          FROM transactions
          WHERE user_id=%s
            AND txn_type='expense'
            AND merchant IS NOT NULL
            AND merchant <> ''
          GROUP BY merchant, DATE_TRUNC('month', txn_date)
        ),
        agg AS (
          SELECT
            merchant,
            COUNT(*) AS active_months,
            SUM(month_total) AS total_spent,
            AVG(month_total) AS avg_monthly_spend,
            SUM(month_count) AS total_txns
          FROM monthly
          GROUP BY merchant
        )
        SELECT merchant, active_months, total_spent, avg_monthly_spend, total_txns
        FROM agg
        WHERE active_months >= %s
        ORDER BY total_spent DESC
        """,
        (user_id, min_months),
    )

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return [
        {
            "merchant": r["merchant"],
            "active_months": int(r["active_months"]),
            "total_txns": int(r["total_txns"]),
            "total_spent": float(r["total_spent"]),
            "avg_monthly_spend": float(r["avg_monthly_spend"]),
            "flag": "subscription",
        }
        for r in rows
    ]

@router.get("/anomalies")
def spending_anomalies(user_id: int, factor: float = 2.0, lookback_days: int = 30):
    """
    GET /analytics/anomalies?user_id=1&factor=2&lookback_days=30
    Flags days where spend > factor * avg daily spend (lookback period).
    """
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        WITH daily AS (
          SELECT txn_date::date AS day, SUM(amount) AS day_spend
          FROM transactions
          WHERE user_id=%s
            AND txn_type='expense'
            AND txn_date >= (CURRENT_DATE - (%s || ' days')::interval)
          GROUP BY txn_date::date
        ),
        stats AS (
          SELECT COALESCE(AVG(day_spend), 0) AS avg_spend FROM daily
        )
        SELECT d.day, d.day_spend, s.avg_spend
        FROM daily d CROSS JOIN stats s
        WHERE s.avg_spend > 0 AND d.day_spend > (%s * s.avg_spend)
        ORDER BY d.day DESC
        """,
        (user_id, lookback_days, factor),
    )

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return [
        {
            "day": str(r["day"]),
            "day_spend": float(r["day_spend"]),
            "avg_daily_spend": float(r["avg_spend"]),
            "factor": factor,
            "is_anomaly": True,
        }
        for r in rows
    ]

