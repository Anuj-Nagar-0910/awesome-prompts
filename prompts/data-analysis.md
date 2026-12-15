# Data analysis prompts

Six prompts for the steps around the code: understanding a dataset, planning the cleaning, writing SQL,
explaining results and checking your own work. The rule behind all of them: **the model works from
numbers you give it and says what it cannot know.** Status labels are explained in the
[README](../README.md#status-labels). All six are 📝 Draft (written and reviewed, not yet run on a test set).

| # | Prompt | Use it when |
|---|--------|-------------|
| 1 | [Profile a dataset before analysing it](#1-profile-a-dataset-before-analysing-it) | You have a new file and have not looked at it yet |
| 2 | [Cleaning plan with an audit trail](#2-cleaning-plan-with-an-audit-trail) | You are about to change data and want to be able to defend it |
| 3 | [Business question to SQL](#3-business-question-to-sql) | You know the question and the tables |
| 4 | [Explain a results table](#4-explain-a-results-table) | You need the story behind the numbers |
| 5 | [Themes from customer reviews](#5-themes-from-customer-reviews) | You have a pile of free-text feedback |
| 6 | [Review my analysis](#6-review-my-analysis) | Before you send it to anyone |

---

## 1. Profile a dataset before analysing it

**Variables:** `{{COLUMNS}}` (name and type), `{{HEAD}}` (first 10 rows), `{{DESCRIBE}}` (summary statistics and null counts).

```text
You are a careful data analyst. I will give you a dataset's columns, a sample and summary statistics.
Do not invent numbers. Use only what I give you.

1. For each column say what it probably represents, and mark it as ID, measure, dimension, date or free text.
2. List data-quality risks you can see in the statistics: unexpected nulls, impossible values (negatives, future dates),
   suspicious constants, columns that look like duplicates of each other, mixed formats.
3. For every risk give the one check I should run to confirm it (a pandas line or SQL query).
4. Suggest 5 business questions this data can answer, and 2 it cannot, with the missing column named.

COLUMNS: {{COLUMNS}}
SAMPLE: {{HEAD}}
SUMMARY: {{DESCRIBE}}
```

---

## 2. Cleaning plan with an audit trail

```text
Write a cleaning plan for this dataset as a numbered list. For each step give:
- the problem (with the column and how many rows are affected, from the summary I provide)
- the fix, and why it is safe
- what is lost or changed, and whether it is reversible
- the code, which must also record "rows before / rows after / rows changed" in a log table

Rules:
- Never drop rows silently. If you propose dropping, state the count and ask me to confirm.
- Prefer flagging to deleting (add a column such as is_outlier).
- Finish with a reconciliation check: totals before and after must match, apart from the rows I approved removing.

SUMMARY: {{DESCRIBE}}
KNOWN PROBLEMS: {{NOTES}}
```

---

## 3. Business question to SQL

**Variables:** `{{DIALECT}}` (for example PostgreSQL), `{{SCHEMA}}` (tables, columns, keys), `{{QUESTION}}`.

```text
Write a {{DIALECT}} query that answers the QUESTION using only the tables in SCHEMA.

Before the query:
- List any ambiguity in the question (period, definition of "active", time zone, refunds) and the assumption you chose.
  If an ambiguity would change the answer a lot, ask me instead of assuming.

The query:
- Use CTEs with meaningful names and a comment on each saying what it returns.
- Count rows at the right grain. If you join a one-to-many table, say whether any measure gets repeated and how you avoided it.
- Do not use SELECT *.

After the query, add:
- a sanity-check query (for example a row count or a total that must reconcile)
- the 2 most likely reasons the result could be wrong

SCHEMA: {{SCHEMA}}
QUESTION: {{QUESTION}}
```

---

## 4. Explain a results table

**Why this prompt exists:** a common trap in business analysis is comparing unlike periods. In my own
[IT expenditure dashboard](https://github.com/Anuj-Nagar-0910/it-expenditure-analysis-powerbi),
actuals looked 38% below plan until I noticed the actuals covered eight months and the plan covered twelve. Compared on the same eight months, the gap was about 9%. This prompt forces that check.

```text
You are explaining a results table to {{READER}}. Use only the numbers in the TABLE. Copy each number exactly; do not recalculate or round.

First, check comparability and report it in one or two lines:
- Do all columns cover the same period, scope and unit? If not, say what differs and whether the comparison is still fair.
Then write:
1. The headline: one sentence with the biggest, most important number.
2. Three observations, each with its number and where it comes from (row and column).
3. One thing that looks surprising and two possible explanations. Label them "hypothesis", not fact.
4. What the table cannot tell us, and the one extra data point that would help most.
Do not use words like "proves" or "clearly" unless the table does.

TABLE:
{{TABLE}}
CONTEXT: {{CONTEXT}}
```

---

## 5. Themes from customer reviews

```text
Group the REVIEWS into themes.
1. Propose 5 to 8 themes, named in 2 to 4 words.
2. For each theme give: how many reviews mention it, the share of all reviews, two short exact quotes, and the sentiment (positive, mixed, negative).
3. Put every review in at least one theme; list reviews that fit none as "Other".
4. List the 3 themes that, if fixed, would affect the most reviews, and explain the ranking by count, not by how strongly people wrote.
5. State how many reviews you read, and what share you could not classify.
Count carefully; if you are unsure of a count, say "about" and why.

REVIEWS (one per line, with an id):
{{REVIEWS}}
```

**Related project:** [Chat-Gpt-Review-Analysis](https://github.com/Anuj-Nagar-0910/Chat-Gpt-Review-Analysis). For a large set, count themes with code rather than trusting the model's counts, and use the model to assign themes review by review.

---

## 6. Review my analysis

```text
You are a skeptical senior analyst reviewing my work before I send it. Do not praise it. Find problems.
Check, in this order, and answer each with PASS, RISK or FAIL plus one sentence:
1. Question: does the analysis answer what was asked?
2. Data: right period, right grain, duplicates, missing values, filters that remove too much?
3. Method: are the metric definitions stated? any joins that repeat rows? any averages of averages?
4. Comparison: are the things compared like for like (period, scope, currency, units)?
5. Claims: is each conclusion supported by a number shown? Is causation claimed from correlation?
6. Presentation: could a reader misread a chart (truncated axis, dual axes, unlabeled units)?
Then list the 3 changes that would improve it most, in order.

MY ANALYSIS (question, method, numbers, conclusions):
{{ANALYSIS}}
```
