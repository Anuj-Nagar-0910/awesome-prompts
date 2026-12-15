"""Checks that the reference solution does what the prompt asks. Run: pytest -q"""
from pathlib import Path

import pandas as pd
import pytest

import make_sample_data
import sales_report as sr


def test_clean_price_handles_text_blank_and_numbers():
    s = pd.Series(["$1,234.50", " 12.00 ", 19.99, None, "n/a"])
    assert sr.clean_price(s).tolist() == [1234.5, 12.0, 19.99, 0.0, 0.0]


def test_prepare_removes_cancelled_computes_revenue_and_sorts():
    df = pd.DataFrame({
        "Order ID": ["a", "b", "c", "d"],
        "Customer Name": ["X", "Y", "X", "Z"],
        "Product SKU": ["s"] * 4,
        "Quantity Sold": [2, 1, 3, 5],
        "Sale Price (USD)": ["$10.00", 100, " 5 ", 9],
        "Order Date": ["2025-07-02", "2025-07-01", "2025-07-01", "2025-07-01"],
        "Delivery Status": ["Delivered", "Delivered", "Shipped", " cancelled "],
    })
    out = sr.prepare(df)
    assert out["Order ID"].tolist() == ["b", "c", "a"]           # "d" cancelled; date asc, revenue desc
    assert out["Total Revenue"].tolist() == [100.0, 15.0, 20.0]


def test_missing_column_is_reported():
    with pytest.raises(ValueError, match="Missing required"):
        sr.prepare(pd.DataFrame({"Order ID": [1]}))


def test_latest_file_chosen_by_date_in_name(tmp_path: Path):
    for d in ("2025-06-20", "2025-07-04", "2025-06-27"):
        (tmp_path / f"weekly_sales_data_{d}.xlsx").touch()
    (tmp_path / "weekly_sales_data_notes.xlsx").touch()          # ignored: wrong pattern
    assert sr.find_latest_file(tmp_path)[1] == "2025-07-04"


def test_no_files_raises(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        sr.find_latest_file(tmp_path)


def test_end_to_end(tmp_path: Path):
    make_sample_data.main(str(tmp_path))
    res = sr.run(tmp_path)
    assert res["excel"].name == "cleaned_sorted_sales_2025-07-04.xlsx"
    assert res["chart"].exists() and res["chart"].stat().st_size > 10_000
    sheets = pd.read_excel(res["excel"], sheet_name=None)
    assert set(sheets) == {"Cleaned Sales Data", "Customer Summary"}
    cleaned, summary = sheets["Cleaned Sales Data"], sheets["Customer Summary"]
    assert "Cancelled" not in set(cleaned["Delivery Status"])
    assert cleaned["Order Date"].is_monotonic_increasing
    assert summary["Total Revenue"].is_monotonic_decreasing
    assert summary["Total Revenue"].sum() == pytest.approx(cleaned["Total Revenue"].sum())
