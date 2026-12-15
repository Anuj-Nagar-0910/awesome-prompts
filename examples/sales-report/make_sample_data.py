"""Create three weeks of deliberately messy sales exports for testing the sales-report prompt.

The data is synthetic (random, seeded). It mimics the problems described in the prompt:
prices stored as text with "$" and commas, blank prices, cancelled orders, and an
unsorted sheet. Run:  python make_sample_data.py [output_dir]
"""
import random
import sys
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

CUSTOMERS = [
    "Aarav Shah", "Mia Chen", "Noah Peters", "Zoya Khan", "Liam O'Brien", "Sara Ali",
    "Ethan Wright", "Isha Verma", "Lucas Meyer", "Hana Sato", "Omar Haddad", "Priya Nair",
    "Jack Turner", "Elena Rossi", "Dev Malhotra",
]
SKUS = {"SKU-1001": 19.99, "SKU-1002": 49.5, "SKU-1003": 7.25, "SKU-1004": 129.0,
        "SKU-1005": 1250.0, "SKU-1006": 3.99}
STATUSES = ["Processing", "Shipped", "Delivered", "Delivered", "Delivered", "Cancelled"]


def messy_price(price: float, rng: random.Random):
    """Return the price in one of several awkward formats (or blank)."""
    roll = rng.random()
    if roll < 0.06:
        return None                      # blank cell
    if roll < 0.40:
        return f"${price:,.2f}"          # text with $ and thousands separator
    if roll < 0.55:
        return f" {price:.2f} "          # text with stray spaces
    return price                          # a proper number


def make_week(report_date: date, rng: random.Random, n_orders: int = 120) -> pd.DataFrame:
    rows = []
    for i in range(n_orders):
        sku = rng.choice(list(SKUS))
        rows.append({
            "Order ID": f"{report_date:%Y%m%d}-{i + 1:04d}",
            "Customer Name": rng.choice(CUSTOMERS),
            "Product SKU": sku,
            "Quantity Sold": rng.randint(1, 6),
            "Sale Price (USD)": messy_price(SKUS[sku], rng),
            "Order Date": report_date - timedelta(days=rng.randint(0, 6)),
            "Delivery Status": rng.choice(STATUSES),
        })
    df = pd.DataFrame(rows)
    return df.sample(frac=1, random_state=rng.randint(0, 10_000)).reset_index(drop=True)  # unsorted


def main(out_dir: str = "data") -> None:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(42)
    for report_date in (date(2025, 6, 20), date(2025, 6, 27), date(2025, 7, 4)):
        df = make_week(report_date, rng)
        path = out / f"weekly_sales_data_{report_date.isoformat()}.xlsx"
        with pd.ExcelWriter(path) as xw:
            df.to_excel(xw, sheet_name="Raw Sales Data", index=False)
        print("wrote", path)


if __name__ == "__main__":
    main(*sys.argv[1:2])
