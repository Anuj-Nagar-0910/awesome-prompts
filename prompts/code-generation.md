# Code generation prompts (data analytics)

Four prompts that ask a model for complete, runnable analysis code. Each one states the input,
the tasks, the constraints and how to tell whether the result is right. Status labels are
explained in the [README](../README.md#status-labels).

| # | Prompt | Language | Status |
|---|--------|----------|--------|
| 1 | [Weekly sales report from messy Excel](#1-weekly-sales-report-from-messy-excel) | Python (pandas, matplotlib) | ✅ Run and verified: [`examples/sales-report`](../examples/sales-report) |
| 2 | [Customer lifetime value and segments](#2-customer-lifetime-value-and-segments) | R + SQL (PostgreSQL) | 📝 Draft |
| 3 | [Log anomaly detection at scale](#3-log-anomaly-detection-at-scale) | Python (PySpark) | 📝 Draft |
| 4 | [Live IoT sensor dashboard](#4-live-iot-sensor-dashboard) | JavaScript (Node.js, D3.js) | 🔗 Used to build [smart-dashboard-demos](https://github.com/Anuj-Nagar-0910/smart-dashboard-demos) |

---

## 1. Weekly sales report from messy Excel

**Use it when:** a weekly export arrives as a messy spreadsheet and you want one script you can re-run.
**Variables:** `{{INPUT_DIR}}`. Everything else is fixed by the prompt.
**Gives you:** a cleaned workbook with two sheets and a top-customers chart.
**Evidence:** the reference solution, sample data, sample outputs and six passing tests are in
[`examples/sales-report`](../examples/sales-report).

```text
ROLE
You are a senior data analyst who writes small, reliable Python scripts.

CONTEXT
I run a small e-commerce shop. Every week I download an Excel file named
weekly_sales_data_YYYY-MM-DD.xlsx (for example weekly_sales_data_2025-07-04.xlsx) into one folder,
{{INPUT_DIR}}. The sheet "Raw Sales Data" has these columns:
  Order ID, Customer Name, Product SKU, Quantity Sold, Sale Price (USD), Order Date, Delivery Status
Delivery Status is one of Processing, Shipped, Delivered, Cancelled.
The data is messy: Sale Price (USD) can be a number, text like "$1,234.50" or " 12.00 ", or blank.

TASKS
1. Find the newest weekly file by the date in its file name (not the file's modified time).
2. Clean Sale Price (USD) into a float. Blank or unreadable values become 0.0.
3. Add Total Revenue = Quantity Sold * Sale Price (USD).
4. Remove cancelled orders (ignore case and stray spaces in Delivery Status).
5. Sort by Order Date ascending, then Total Revenue descending.
6. Build a customer summary: total Total Revenue per Customer Name, highest first.
7. Plot a bar chart of the top 10 customers. Title "Top 10 Customers by Total Revenue",
   X axis Customer Name, Y axis "Total Revenue (USD)", readable (rotated) labels.
8. Save, using the date from the source file name:
   - cleaned_sorted_sales_YYYY-MM-DD.xlsx with sheets "Cleaned Sales Data" and "Customer Summary"
   - top_customers_bar_chart_YYYY-MM-DD.png

CONSTRAINTS
- Python 3.10+, pandas, openpyxl, matplotlib only.
- No hard-coded folder: take --input-dir (and optional --output-dir) on the command line.
- Fail with a clear message if there is no matching file, the sheet is missing or a column is missing.
- Keep the logic in small functions (find file, clean, summarise, plot) so each can be tested.
- Log how many rows were read and kept.

OUTPUT
One script, sales_report.py, followed by 3 to 5 pytest tests covering price cleaning,
cancelled-order removal, sort order and latest-file selection.
```

**Why it works:** it names every column, every output file and the exact edge cases, so there is
little for the model to guess. Asking for tests in the same answer stops it from describing behaviour it has not checked.
**Easy mistake it prevents:** picking the "latest" file by modified time, which breaks as soon as someone re-saves an old report.

---

## 2. Customer lifetime value and segments

**Use it when:** marketing wants customer groups and what each group buys.
**Variables:** database connection details come from environment variables, never from the prompt.
**Gives you:** one R script, a CSV of customers with segment and CLV, and three charts.

```text
ROLE
You are a data analyst fluent in R and PostgreSQL.

CONTEXT
Our e-commerce data is in PostgreSQL:
  customers(customer_id PK, first_name, last_name, email, registration_date)
  orders(order_id PK, customer_id FK, order_date, total_amount_usd)
  order_items(order_item_id PK, order_id FK, product_id FK, quantity, price_at_purchase)
  products(product_id PK, product_name, category, brand, unit_price)
Marketing wants to know which customers are most valuable and what each group buys.

TASKS
1. Connect with DBI and RPostgres. Read host, port, dbname, user and password from environment variables.
2. Customer lifetime value (CLV) = sum of orders.total_amount_usd per customer.
   Calculate it from the orders table BEFORE joining order_items. Joining first repeats
   total_amount_usd once per item and inflates CLV.
3. Segments by CLV quantile: High Value (top 25%), Medium Value (middle 50%), Low Value (bottom 25%).
   Customers with no orders get CLV 0 and are reported separately, not silently dropped.
4. Category affinity per segment: spend per category = quantity * price_at_purchase.
   Report each segment's most frequent category and each category's share of that segment's spend.
5. Charts with ggplot2: CLV distribution (histogram or density), customers per segment (bars),
   category share by segment (stacked or faceted bars). Label axes and give titles.
6. Save customer_segments_report_YYYY-MM-DD.csv and each chart as a 300 dpi PNG.

CONSTRAINTS
- Use parameterised SQL (no string-pasted values). Put each query in a named string with a comment.
- Print row counts after each step so I can sanity-check the joins.
- Show a check that the sum of segment CLV equals the sum of orders.total_amount_usd.

OUTPUT
One R script, then a short list of the assumptions you made.
```

**Why it works:** it names the classic join mistake (CLV multiplied by items per order) and asks for a reconciliation check.

---

## 3. Log anomaly detection at scale

**Use it when:** log files are too big to read by hand and you want spikes and noisy clients flagged.
**Variables:** `{{BUCKET_PATH}}`, `{{START_DATE}}`, `{{END_DATE}}`.
**Gives you:** one PySpark job that writes structured Parquet, a metrics file and an anomalies file.

```text
ROLE
You are a data engineer who writes clear, testable PySpark.

CONTEXT
Hourly Apache access logs in Apache Combined Log Format sit in {{BUCKET_PATH}}, one file per hour:
  access_log_YYYY-MM-DD-HH.log
Example line:
  192.168.1.1 - - [05/Jul/2025:10:05:01 +0000] "GET /index.html HTTP/1.1" 200 1234 "http://referrer.com" "Mozilla/5.0 (...)"
Process the days from {{START_DATE}} to {{END_DATE}}.

TASKS
1. Read the files into a DataFrame. Parse each line with one regular expression into:
   ip_address, timestamp (timestamp type), http_method, url_path, status_code (int),
   response_size_bytes (long; "-" means null), referrer, user_agent.
2. Count unparseable lines and write them to a "rejects" output. Continue with the parsed rows.
3. Metrics: total requests, count per status code, top 10 url_path, top 10 ip_address,
   requests per minute, and the peak hour and peak minute.
4. Anomaly rule A (error spikes): per url_path and per 5-minute window, count 4xx and 5xx responses.
   Flag windows whose count is more than 3 standard deviations above that path's mean for the period.
   Skip paths with fewer than 10 windows and handle a standard deviation of 0.
5. Anomaly rule B (noisy clients): flag ip_address values whose 404 count or total requests are more than
   3 standard deviations above the mean across all IPs.
6. Write: structured data as Parquet partitioned by date; metrics as one CSV; anomalies as JSON lines
   with rule name, entity, window start, observed value, threshold.

CONSTRAINTS
- Never call collect() on the full dataset; only on small aggregates.
- Take paths and dates as argparse arguments; no hard-coded buckets.
- Put the parsing regex and the thresholds in named constants at the top.
- Add comments that say why, not what.

OUTPUT
One script, then a 5-line note on how you would test the parsing and the anomaly rules on a tiny sample.
```

**Why it works:** the original prompt called the sample line "Common Log Format", but it includes referrer
and user agent, which makes it Combined Log Format. Stating the right format and the thresholds makes the regex and the rules deterministic.

---

## 4. Live IoT sensor dashboard

**Use it when:** you want a no-framework live dashboard prototype.
**Gives you:** `server.js`, `index.html`, `dashboard.js` and a mock sensor API so it runs offline.
**Used for:** [smart-dashboard-demos](https://github.com/Anuj-Nagar-0910/smart-dashboard-demos).

```text
ROLE
You are a front-end engineer who writes plain JavaScript and D3.js (v7) without build tools.

CONTEXT
A smart warehouse has 5 to 10 IoT sensors. A REST endpoint GET /latest-readings returns the latest
reading per sensor as JSON:
  [{"sensorId":"WH-TEMP-001","location":"Warehouse Zone A","timestamp":"2025-07-05T15:30:00Z",
    "temperature_celsius":22.5,"humidity_percent":55.2}, ...]
The real endpoint does not exist yet, so build a mock.

TASKS
1. server.js (Node.js + Express): serve the static files and a mock GET /latest-readings
   that returns a small random walk per sensor, so the dashboard runs with no external API.
2. index.html: a responsive grid; one card per sensor is created dynamically from the data.
3. dashboard.js:
   - fetch /latest-readings every 5 seconds; do not start a new request while one is still running;
     log errors and keep the last good data on screen;
   - per sensor, show id, location, temperature and humidity as text;
   - draw a D3 line chart of temperature over time with a rolling window of the last 20 points,
     time on X (mm:ss), degrees Celsius on Y, a title "Sensor <id> temperature", and a hover tooltip.
4. Load once immediately on page load, then poll.

CONSTRAINTS
- Insert text with textContent, never innerHTML, because sensor names come from outside.
- A sensor that appears later gets a new card; one that stops reporting is greyed out after 15 s.
- No frameworks other than Express and D3. Comment the D3 update pattern.

OUTPUT
The three files, then the command to run them (npm install, node server.js) and the URL to open.
```

**Why it works:** the original referenced an API that does not exist, so the model could only guess. Asking for a mock server makes the result runnable and testable on day one.
