"""Tests for the KPI math. I check the same rules the DAX measures use:
returns excluded from sales, margin on net sales, YoY on full years."""

import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from kpi_engine import (  # noqa: E402
    average_order_value,
    gross_margin_pct,
    load_products,
    load_sales,
    load_targets,
    net_sales_row,
    return_rate_pct,
    sales_mtd,
    sales_vs_target_pct,
    sales_ytd,
    summary,
    top_product,
    total_orders,
    total_sales,
    yoy_growth_pct,
)

BASE = Path(__file__).resolve().parent.parent / "sample_data"


def row(order, d, qty=1, price=100.0, cost=60.0, disc=0.0, ret=0, pid="P001"):
    return {
        "order_id": order, "order_date": d, "product_id": pid, "store_id": "S01",
        "customer_id": "C001", "quantity": qty, "unit_price": price,
        "unit_cost": cost, "discount_pct": disc, "is_return": ret,
    }


class KpiMathTest(unittest.TestCase):
    def test_net_sales_applies_discount(self):
        self.assertEqual(net_sales_row(row("A", date(2025, 1, 1), qty=2, disc=0.10)), 180.0)

    def test_returns_excluded_from_sales_and_orders(self):
        rows = [row("A", date(2025, 1, 1)), row("B", date(2025, 1, 2), ret=1)]
        self.assertEqual(total_sales(rows), 100.0)
        self.assertEqual(total_orders(rows), 1)
        self.assertEqual(return_rate_pct(rows), 50.0)

    def test_aov_and_margin(self):
        rows = [row("A", date(2025, 1, 1)), row("B", date(2025, 1, 2), price=50.0, cost=20.0)]
        self.assertEqual(average_order_value(rows), 75.0)
        # sales 150, cost 80, margin 70/150
        self.assertAlmostEqual(gross_margin_pct(rows), 46.67, places=2)

    def test_yoy_mtd_ytd(self):
        rows = [
            row("A", date(2024, 6, 1), price=100.0),
            row("B", date(2025, 6, 1), price=150.0),
            row("C", date(2025, 6, 15), price=50.0),
        ]
        self.assertEqual(yoy_growth_pct(rows, 2025), 100.0)
        self.assertEqual(sales_mtd(rows, date(2025, 6, 10)), 150.0)
        self.assertEqual(sales_ytd(rows, date(2025, 12, 31)), 200.0)

    def test_top_product_and_target(self):
        rows = [row("A", date(2025, 1, 1), pid="P001"), row("B", date(2025, 1, 2), price=300.0, pid="P002")]
        products = {"P001": {"product_name": "Shoes"}, "P002": {"product_name": "Watch"}}
        self.assertEqual(top_product(rows, products), ("Watch", 300.0))
        self.assertEqual(sales_vs_target_pct(rows, {"2025-01": 800.0}, 2025), 50.0)

    def test_sample_data_summary_is_consistent(self):
        rows = load_sales(BASE / "sales.csv")
        result = summary(rows, load_products(BASE / "products.csv"), load_targets(BASE / "targets.csv"))
        self.assertGreater(result["total_sales"], 0)
        self.assertGreater(result["total_orders"], 0)
        self.assertAlmostEqual(
            result["average_order_value"],
            round(result["total_sales"] / result["total_orders"], 2),
            places=2,
        )
        self.assertGreater(result["sales_2025"], result["sales_2024"])
        category_total = round(sum(result["sales_by_category"].values()), 2)
        self.assertAlmostEqual(category_total, result["total_sales"], delta=0.05)


if __name__ == "__main__":
    unittest.main()
