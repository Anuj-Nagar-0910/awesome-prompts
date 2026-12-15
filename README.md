# awesome-prompts

![tests](https://github.com/Anuj-Nagar-0910/awesome-prompts/actions/workflows/tests.yml/badge.svg)
![license](https://img.shields.io/badge/license-MIT-blue)

**Prompts for data analysis, information extraction, summarization and science writing, each with
its inputs, its output format and an honest status. Where it was possible to check a prompt, the check is in this repository and runs.**

Most prompt collections are lists of text you have to trust. This one is built so you do not have to:

- **A code prompt with a working solution.** The weekly sales-report prompt has a reference script, sample data, outputs and 6 passing tests.
- **Extraction prompts that cannot quietly invent things.** Every extracted item carries a word-for-word quote, and a script checks both the JSON schema and that each quote is really in the source text.
- **No pretending.** Each prompt says whether it was run and verified, checked, used in a project, or is still a draft.

## What is inside

| File | What it covers | Prompts | Status |
|------|---------------|--------:|--------|
| [`prompts/code-generation.md`](prompts/code-generation.md) | Excel to report (Python), CLV and segments (R + SQL), log anomalies (PySpark), live dashboard (Node + D3) | 4 | ✅ 1 verified, 🔗 1 used in a project, 📝 2 drafts |
| [`prompts/data-analysis.md`](prompts/data-analysis.md) | Profile a dataset, cleaning plan, question to SQL, explain a results table, review themes, review my analysis | 6 | 📝 Draft |
| [`prompts/extraction.md`](prompts/extraction.md) | Customer intent, policy clauses, scientific facts, threat intelligence, narratives, all returning schema-checked JSON | 5 | 🧪 Schema and quotes checked |
| [`prompts/summarization.md`](prompts/summarization.md) | Facts only, executive brief, long documents, meeting actions, papers for general readers, audiences, faithfulness check | 7 | 📝 Draft |
| [`prompts/science-explainers.md`](prompts/science-explainers.md) | One idea at three levels, analogies with their limits, blog post from a paper | 3 | 📝 Draft |
| [`prompts/creative-writing.md`](prompts/creative-writing.md) | Ten speculative-fiction prompts with controls and a quality checklist | 10 | 📝 Draft |
| [`prompts/extraction-experimental.md`](prompts/extraction-experimental.md) | Five inference-heavy ideas (hidden emotions, lost futures), with a warning about how far to trust them | 5 | 📝 Draft |

### Status labels

| Label | Meaning |
|-------|---------|
| ✅ Run and verified | A solution was produced, run on sample data, and passes automated tests that are in this repository |
| 🧪 Schema and quotes checked | A worked example exists; a script checks its format against a schema and that every quote is in the source |
| 🔗 Used in a project | The prompt was used to build the linked project |
| 📝 Draft | Written and reviewed, not yet run against test data |

## Try it in two minutes

```bash
git clone https://github.com/Anuj-Nagar-0910/awesome-prompts
cd awesome-prompts
pip install -r requirements.txt

# 1. The code prompt: run its reference solution on messy sample data
python examples/sales-report/make_sample_data.py examples/sales-report/data
python examples/sales-report/sales_report.py --input-dir examples/sales-report/data --output-dir examples/sales-report/output

# 2. The extraction prompts: check that example outputs match their schema and that no quote is invented
python examples/extraction/validate.py

# 3. Everything
pytest examples -q
```

Expected: the report script prints how many rows were kept and writes a cleaned workbook and a chart;
the validator prints `ok` for five examples; pytest passes.

## How a prompt is built

Every prompt uses the same five parts: **role, context, tasks, constraints, output.** It names the input fields,
says what to do when information is missing (use `null`, ask, or write "unassigned"), and asks for something you can check:
a quote, a test, a reconciliation query. The full guide, including rules of thumb and how to add a prompt, is in
[`docs/prompt-template.md`](docs/prompt-template.md).

Two lessons that shaped the prompts:

1. **Compare like with like.** In my [IT expenditure dashboard](https://github.com/Anuj-Nagar-0910/it-expenditure-analysis-powerbi), actuals looked 38% below plan until I saw they covered 8 months against 12 for the plan. The fair comparison was about 9%. The explain-a-results-table prompt makes the model check periods first.
2. **Joins can multiply numbers.** Joining orders to order items repeats each order's total once per item. The CLV prompt tells the model to total first and join after, then reconcile.

## Repository layout

```text
prompts/            the prompts, one file per task family
schemas/            JSON Schemas for the five extraction prompts
examples/
  sales-report/     reference solution, sample data, sample outputs, tests for Prompt 1
  extraction/       input.txt and output.json for each extraction prompt, plus validate.py
docs/               how the prompts are written
.github/workflows/  runs the tests on every push
```

## Limits, stated plainly

- **Example outputs come from Claude**, run on short synthetic inputs (no real customer, security or contract data). The checks prove format and that quotes exist in the source. They do not prove an extraction is complete or that a judgement such as "medium intent" is right.
- **The drafts have not been run against test data yet.** Treat them as strong starting points and test them on your own text.
- **Models differ and change.** A prompt that works well in one model can behave differently in another. Re-check on the model you use.
- The Policy clause prompt is a reading aid, not legal advice.

## Related work

- [mf4-log-analytics](https://github.com/Anuj-Nagar-0910/mf4-log-analytics): Python pipeline and dashboard for ECU start-up analysis
- [smart-dashboard-demos](https://github.com/Anuj-Nagar-0910/smart-dashboard-demos): built from the live-dashboard prompt
- [UnFogIt](https://unfogit.substack.com/): science writing

## License

MIT. See [LICENSE](LICENSE).
