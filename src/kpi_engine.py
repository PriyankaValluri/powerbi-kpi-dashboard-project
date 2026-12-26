"""KPI engine for the Power BI KPI dashboard learning project.

I wrote this in Python so I can check the dashboard numbers without
opening Power BI. Every function here matches a DAX measure in
dax/measures.dax and a definition in docs/kpi_definitions.md.

Rules I kept consistent everywhere:
- Net sales = quantity * unit_price * (1 - discount_pct)
- Returned rows (is_return = 1) are excluded from sales, margin and
  order counts, and only used for the return rate.
- Gross margin % = (net sales - cost) / net sales
"""

from __future__ import annotations

import csv
from collections import defaultdict
from datetime import date
from pathlib import Path


def load_sales(path: str | Path) -> list[dict]:
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows.append(
                {
                    "order_id": r["order_id"],
                    "order_date": date.fromisoformat(r["order_date"]),
                    "product_id": r["product_id"],
                    "store_id": r["store_id"],
                    "customer_id": r["customer_id"],
                    "quantity": int(r["quantity"]),
                    "unit_price": float(r["unit_price"]),
                    "unit_cost": float(r["unit_cost"]),
                    "discount_pct": float(r["discount_pct"]),
                    "is_return": int(r["is_return"]),
                }
            )
    return rows


def load_targets(path: str | Path) -> dict[str, float]:
    with open(path, newline="", encoding="utf-8") as fh:
        return {r["year_month"]: float(r["sales_target"]) for r in csv.DictReader(fh)}


def load_products(path: str | Path) -> dict[str, dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        return {r["product_id"]: r for r in csv.DictReader(fh)}


def net_sales_row(row: dict) -> float:
    return row["quantity"] * row["unit_price"] * (1 - row["discount_pct"])


def cost_row(row: dict) -> float:
    return row["quantity"] * row["unit_cost"]


def kept(rows: list[dict]) -> list[dict]:
    """Rows that count as real sales (returns removed)."""
    return [r for r in rows if r["is_return"] == 0]


def total_sales(rows: list[dict]) -> float:
    return round(sum(net_sales_row(r) for r in kept(rows)), 2)


def total_orders(rows: list[dict]) -> int:
    return len({r["order_id"] for r in kept(rows)})


def average_order_value(rows: list[dict]) -> float:
    orders = total_orders(rows)
    return round(total_sales(rows) / orders, 2) if orders else 0.0


def gross_margin_pct(rows: list[dict]) -> float:
    sales = total_sales(rows)
    if not sales:
        return 0.0
    cost = sum(cost_row(r) for r in kept(rows))
    return round((sales - cost) / sales * 100, 2)


def return_rate_pct(rows: list[dict]) -> float:
    if not rows:
        return 0.0
    returned = sum(1 for r in rows if r["is_return"] == 1)
    return round(returned / len(rows) * 100, 2)


def sales_for_year(rows: list[dict], year: int) -> float:
    return total_sales([r for r in rows if r["order_date"].year == year])


def yoy_growth_pct(rows: list[dict], year: int) -> float:
    current = sales_for_year(rows, year)
    previous = sales_for_year(rows, year - 1)
    if not previous:
        return 0.0
    return round((current - previous) / previous * 100, 2)


def sales_mtd(rows: list[dict], as_of: date) -> float:
    return total_sales(
        [r for r in rows if r["order_date"].year == as_of.year
         and r["order_date"].month == as_of.month and r["order_date"] <= as_of]
    )


def sales_ytd(rows: list[dict], as_of: date) -> float:
    return total_sales(
        [r for r in rows if r["order_date"].year == as_of.year and r["order_date"] <= as_of]
    )


def top_product(rows: list[dict], products: dict[str, dict]) -> tuple[str, float]:
    by_product: dict[str, float] = defaultdict(float)
    for r in kept(rows):
        by_product[r["product_id"]] += net_sales_row(r)
    if not by_product:
        return ("", 0.0)
    pid, value = max(by_product.items(), key=lambda kv: kv[1])
    name = products.get(pid, {}).get("product_name", pid)
    return (name, round(value, 2))


def sales_by_category(rows: list[dict], products: dict[str, dict]) -> dict[str, float]:
    out: dict[str, float] = defaultdict(float)
    for r in kept(rows):
        category = products.get(r["product_id"], {}).get("category", "Unknown")
        out[category] += net_sales_row(r)
    return {k: round(v, 2) for k, v in sorted(out.items(), key=lambda kv: -kv[1])}


def sales_vs_target_pct(rows: list[dict], targets: dict[str, float], year: int) -> float:
    actual = sales_for_year(rows, year)
    target = sum(v for k, v in targets.items() if k.startswith(str(year)))
    if not target:
        return 0.0
    return round(actual / target * 100, 2)


def summary(rows: list[dict], products: dict[str, dict], targets: dict[str, float]) -> dict:
    latest = max(r["order_date"] for r in rows)
    top_name, top_value = top_product(rows, products)
    return {
        "total_sales": total_sales(rows),
        "total_orders": total_orders(rows),
        "average_order_value": average_order_value(rows),
        "gross_margin_pct": gross_margin_pct(rows),
        "return_rate_pct": return_rate_pct(rows),
        "sales_2024": sales_for_year(rows, 2024),
        "sales_2025": sales_for_year(rows, 2025),
        "yoy_growth_2025_pct": yoy_growth_pct(rows, 2025),
        "sales_ytd_2025": sales_ytd(rows, date(2025, 12, 31)),
        "sales_mtd_dec_2025": sales_mtd(rows, date(2025, 12, 31)),
        "top_product": top_name,
        "top_product_sales": top_value,
        "sales_vs_target_2025_pct": sales_vs_target_pct(rows, targets, 2025),
        "sales_by_category": sales_by_category(rows, products),
        "latest_order_date": latest.isoformat(),
    }


if __name__ == "__main__":
    base = Path(__file__).resolve().parent.parent / "sample_data"
    result = summary(
        load_sales(base / "sales.csv"),
        load_products(base / "products.csv"),
        load_targets(base / "targets.csv"),
    )
    print("Power BI KPI dashboard - sample KPI check (synthetic data)")
    for key, value in result.items():
        print(f"{key}: {value}")
