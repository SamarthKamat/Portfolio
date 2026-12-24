"""All business numbers. Every figure in the app comes from these SQL queries."""

import duckdb
import pandas as pd

QUERIES = {
    "Key numbers": """
SELECT COALESCE(SUM(revenue), 0)                                   AS revenue,
       SUM(profit)                                                 AS profit,
       SUM(revenue) FILTER (WHERE cost IS NOT NULL)                AS costed_revenue,
       SUM(profit) / NULLIF(SUM(revenue) FILTER (WHERE cost IS NOT NULL), 0) AS margin,
       COALESCE(SUM(quantity), 0)                                  AS units,
       COUNT(DISTINCT bill)                                        AS bills,
       COUNT(DISTINCT date)                                        AS selling_days
FROM sales
WHERE date BETWEEN $start AND $end""",
    "Trend": """
SELECT CAST(date_trunc($grain, date) AS DATE) AS period,
       SUM(revenue) AS revenue,
       SUM(profit)  AS profit
FROM sales
WHERE date BETWEEN $start AND $end
GROUP BY 1
ORDER BY 1""",
    "Products": """
WITH totals AS (
    SELECT product,
           mode(category) AS category,
           SUM(quantity)  AS units,
           SUM(revenue)   AS revenue,
           SUM(profit)    AS profit,
           SUM(profit) / NULLIF(SUM(revenue) FILTER (WHERE cost IS NOT NULL), 0) AS margin
    FROM sales
    WHERE date BETWEEN $start AND $end
    GROUP BY product
)
SELECT *,
       RANK() OVER (ORDER BY revenue DESC)              AS sales_rank,
       revenue / NULLIF(SUM(revenue) OVER (), 0)        AS share_of_sales
FROM totals
ORDER BY revenue DESC, product""",
    "Categories": """
SELECT category, SUM(revenue) AS revenue, SUM(profit) AS profit
FROM sales
WHERE date BETWEEN $start AND $end
GROUP BY category
ORDER BY revenue DESC""",
    "Weekdays": """
WITH calendar AS (
    SELECT CAST(d AS DATE) AS date
    FROM generate_series(CAST($start AS TIMESTAMP), CAST($end AS TIMESTAMP), INTERVAL 1 DAY) AS g(d)
),
daily AS (
    SELECT c.date, COALESCE(SUM(s.revenue), 0) AS revenue
    FROM calendar c
    LEFT JOIN sales s ON CAST(s.date AS DATE) = c.date
    GROUP BY c.date
)
SELECT isodow(date) AS day_number, AVG(revenue) AS average_sales
FROM daily
GROUP BY 1
ORDER BY 1""",
    "Stock position": """
WITH latest AS (
    SELECT product,
           arg_max(stock, date) FILTER (WHERE stock IS NOT NULL) AS stock,
           arg_max(cost, date)  FILTER (WHERE cost IS NOT NULL)  AS unit_cost,
           MAX(date) FILTER (WHERE quantity > 0)                 AS last_sold,
           SUM(quantity)                                         AS units_all_time
    FROM sales
    GROUP BY product
),
recent AS (
    SELECT product,
           GREATEST(SUM(quantity), 0) / $window AS units_per_day,
           GREATEST(SUM(revenue), 0) / $window  AS sales_per_day
    FROM sales
    WHERE date > CAST($today AS TIMESTAMP) - to_days(CAST($window AS INTEGER))
    GROUP BY product
)
SELECT l.product, l.stock, l.unit_cost, l.last_sold, l.units_all_time,
       date_diff('day', l.last_sold, CAST($today AS TIMESTAMP)) AS days_since_sale,
       COALESCE(r.units_per_day, 0)                             AS units_per_day,
       COALESCE(r.sales_per_day, 0)                             AS sales_per_day,
       l.stock / NULLIF(r.units_per_day, 0)                     AS days_left,
       GREATEST(l.stock, 0) * l.unit_cost                       AS stock_value
FROM latest l
LEFT JOIN recent r USING (product)
ORDER BY l.product""",
    "Customers": """
WITH visits AS (
    SELECT customer,
           COUNT(DISTINCT date) AS visits,
           SUM(revenue)         AS spent,
           MAX(date)            AS last_visit
    FROM sales
    WHERE customer IS NOT NULL AND date BETWEEN $start AND $end
    GROUP BY customer
)
SELECT *, visits > 1 AS is_repeat
FROM visits
ORDER BY spent DESC, customer""",
}


def run(sales: pd.DataFrame, name: str, **params) -> pd.DataFrame:
    con = duckdb.connect(":memory:")
    try:
        con.register("sales", sales)
        clean = {k: (v.to_pydatetime() if isinstance(v, pd.Timestamp) else v) for k, v in params.items()}
        return con.execute(QUERIES[name], clean).df()
    finally:
        con.close()


def grain_for(start: pd.Timestamp, end: pd.Timestamp) -> str:
    days = (end - start).days + 1
    return "day" if days <= 31 else "week" if days <= 120 else "month"


def previous_period(sales, start, end):
    """Same-length period just before, or None when the file does not cover all of it."""
    days = (end - start).days + 1
    prev_start, prev_end = start - pd.Timedelta(days=days), start - pd.Timedelta(days=1)
    return (prev_start, prev_end) if sales["date"].min() <= prev_start else None


def stock_position(sales: pd.DataFrame, window: int = 30) -> pd.DataFrame:
    today = sales["date"].max()
    window = max(1, min(window, (today - sales["date"].min()).days + 1))
    return run(sales, "Stock position", today=today, window=window)


def reorder_list(stock: pd.DataFrame, cover_days: int, lead_days: int = 7) -> pd.DataFrame:
    """What to buy so the shelf lasts `cover_days`. Without stock data, the expected sales."""
    df = stock[stock["units_per_day"] > 0].copy()
    df["expected"] = (df["units_per_day"] * cover_days).round(6).apply(lambda x: -(-x // 1))
    if df["stock"].notna().any():
        df = df[df["stock"].notna()]
        df["order"] = (df["expected"] - df["stock"].clip(lower=0)).clip(lower=0)
        df = df[(df["order"] > 0) & (df["days_left"] <= max(lead_days, cover_days / 2))]
        df["order_cost"] = df["order"] * df["unit_cost"]
        return df.sort_values("days_left")
    df["order"] = float("nan")
    df["order_cost"] = float("nan")
    return df.sort_values("sales_per_day", ascending=False)


def slow_list(stock: pd.DataFrame, idle_days: int) -> pd.DataFrame:
    df = stock[stock["days_since_sale"] >= idle_days]
    if stock["stock"].notna().any():
        df = df[df["stock"].fillna(1) > 0]
    return df.sort_values(["stock_value", "days_since_sale"], ascending=False, na_position="last")
