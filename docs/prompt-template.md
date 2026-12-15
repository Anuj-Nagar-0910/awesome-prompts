# How the prompts in this repository are written

Every prompt follows the same shape, so it can be read, reused and judged quickly.

```text
ROLE      who the model should act as (one line)
CONTEXT   the situation and the data, including field names and formats
TASKS     numbered steps, each one checkable
CONSTRAINTS  what to use, what never to do, how to handle gaps
OUTPUT    the exact format (file names, JSON schema, section order)
```

## Rules of thumb

1. **Name the input.** Column names, example lines, a schema. A model guesses less when you show it.
2. **Number the steps.** A missing step is easy to spot in a numbered list.
3. **Say what to do when information is missing.** "Use null", "write unassigned", "ask me". Without this, models fill the gap with something plausible.
4. **Ask for evidence.** A quote, a row reference or a sanity-check query lets you verify the answer instead of trusting it.
5. **Define the edge cases you already know.** Messy prices, cancelled orders, joins that repeat rows.
6. **Put the output contract last and be exact.** File names, sheet names, JSON keys.
7. **Ask for a check in the same answer.** Tests for code, a reconciliation query for SQL, a faithfulness pass for summaries.

## Status labels

| Label | Meaning |
|-------|---------|
| ✅ Run and verified | A solution was produced, run on sample data, and passes automated tests that are in this repository |
| 🧪 Schema and quotes checked | A worked example exists; a script checks its format against a schema and that every quote is in the source |
| 🔗 Used in a project | The prompt was used to build the linked project |
| 📝 Draft | Written and reviewed, not yet run against test data |

## Adding a prompt

1. Copy the five-part shape above.
2. Say which variables the user fills in (`{{LIKE_THIS}}`).
3. Add a status label honestly. If you have not run it, it is a draft.
4. If it returns structured data, add a schema in `schemas/` and a worked example in `examples/extraction/`, then run `python examples/extraction/validate.py`.
