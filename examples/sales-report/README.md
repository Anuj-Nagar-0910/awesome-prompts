# Example: weekly sales report (Prompt 1)

Reference solution for [Prompt 1 in `prompts/code-generation.md`](../../prompts/code-generation.md#1-weekly-sales-report-from-messy-excel).
The script was written from that prompt and then run and tested here, so the prompt's claim ("one reliable script") has evidence behind it.

## Run it

```bash
pip install -r ../../requirements.txt
python make_sample_data.py data                         # 3 synthetic weekly files with messy prices
python sales_report.py --input-dir data --output-dir output
pytest -q                                               # 6 tests
```

## What it does with the messy data

| Problem in the export | How the script handles it |
|---|---|
| Price as `"$1,234.50"`, `" 12.00 "`, a number, or blank | Cleaned to a float; blank or unreadable becomes `0.0` |
| Cancelled orders (any case, stray spaces) | Removed |
| Several weekly files | Newest chosen by the date in the file name, not modified time |
| Wrong or missing sheet or column | Stops with a clear error message |

## What is in this folder

- `make_sample_data.py`: generates the synthetic input (random, seeded, 120 orders a week; no real customer data)
- `sales_report.py`: the solution
- `test_sales_report.py`: the tests
- `data/`: generated input files
- `output/`: the results of the last run (cleaned workbook with two sheets, and the chart)

![Top 10 customers](output/top_customers_bar_chart_2025-07-04.png)

Sample output: 120 rows read, 101 kept after removing cancelled orders, 15 customers.
