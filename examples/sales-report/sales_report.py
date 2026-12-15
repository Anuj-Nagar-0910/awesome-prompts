"""Weekly sales report: clean, sort, summarise and chart the latest weekly export.

Reference solution for Prompt 1 in prompts/code-generation.md.

    python sales_report.py --input-dir data
"""
from __future__ import annotations

import argparse
import logging
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no display needed
import matplotlib.pyplot as plt
import pandas as pd

LOG = logging.getLogger("sales_report")
FILE_RE = re.compile(r"^weekly_sales_data_(\d{4}-\d{2}-\d{2})\.xlsx$")
REQUIRED = ["Order ID", "Customer Name", "Product SKU", "Quantity Sold",
            "Sale Price (USD)", "Order Date", "Delivery Status"]


def find_latest_file(folder: Path) -> tuple[Path, str]:
    """Return (path, YYYY-MM-DD) of the newest report, chosen by the date in the file name."""
    candidates = []
    for p in folder.glob("weekly_sales_data_*.xlsx"):
        m = FILE_RE.match(p.name)
        if m:
            candidates.append((m.group(1), p))
    if not candidates:
        raise FileNotFoundError(f"No files named weekly_sales_data_YYYY-MM-DD.xlsx in {folder}")
    date_str, path = max(candidates)  # ISO dates sort correctly as strings
    return path, date_str


def clean_price(series: pd.Series) -> pd.Series:
    """Turn '$1,234.50', ' 12.00 ', 19.99 or blank into a float. Blank or unreadable -> 0.0."""
    as_text = series.astype("string").str.replace(r"[^0-9.\-]", "", regex=True)
    return pd.to_numeric(as_text, errors="coerce").fillna(0.0).astype(float)


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required column(s): {missing}")
    out = df.copy()
    out["Sale Price (USD)"] = clean_price(out["Sale Price (USD)"])
    out["Quantity Sold"] = pd.to_numeric(out["Quantity Sold"], errors="coerce").fillna(0)
    out["Order Date"] = pd.to_datetime(out["Order Date"], errors="coerce")
    out["Total Revenue"] = out["Quantity Sold"] * out["Sale Price (USD)"]
    status = out["Delivery Status"].astype("string").str.strip().str.lower()
    out = out[status != "cancelled"]
    return out.sort_values(["Order Date", "Total Revenue"], ascending=[True, False]).reset_index(drop=True)


def customer_summary(df: pd.DataFrame) -> pd.DataFrame:
    return (df.groupby("Customer Name", as_index=False)["Total Revenue"].sum()
              .sort_values("Total Revenue", ascending=False).reset_index(drop=True))


def plot_top_customers(summary: pd.DataFrame, path: Path, top_n: int = 10) -> None:
    top = summary.head(top_n)
    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars = ax.bar(top["Customer Name"], top["Total Revenue"], color="#1f6feb")
    ax.bar_label(bars, labels=[f"${v:,.0f}" for v in top["Total Revenue"]], padding=3, fontsize=8)
    ax.set_title(f"Top {len(top)} Customers by Total Revenue")
    ax.set_xlabel("Customer Name")
    ax.set_ylabel("Total Revenue (USD)")
    ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("${x:,.0f}"))
    plt.setp(ax.get_xticklabels(), rotation=40, ha="right")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def run(input_dir: Path, output_dir: Path | None = None) -> dict[str, Path]:
    output_dir = output_dir or input_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    src, date_str = find_latest_file(input_dir)
    LOG.info("Reading %s", src.name)
    raw = pd.read_excel(src, sheet_name="Raw Sales Data")
    cleaned = prepare(raw)
    summary = customer_summary(cleaned)
    LOG.info("%d rows read, %d kept (cancelled removed), %d customers",
             len(raw), len(cleaned), len(summary))

    xlsx = output_dir / f"cleaned_sorted_sales_{date_str}.xlsx"
    png = output_dir / f"top_customers_bar_chart_{date_str}.png"
    with pd.ExcelWriter(xlsx) as xw:
        cleaned.to_excel(xw, sheet_name="Cleaned Sales Data", index=False)
        summary.to_excel(xw, sheet_name="Customer Summary", index=False)
    plot_top_customers(summary, png)
    return {"excel": xlsx, "chart": png}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input-dir", type=Path, default=Path("data"))
    ap.add_argument("--output-dir", type=Path, default=None)
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    for label, path in run(args.input_dir, args.output_dir).items():
        print(f"{label}: {path}")


if __name__ == "__main__":
    main()
