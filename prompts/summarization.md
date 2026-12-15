# Summarization prompts

Summaries fail in three ways: they add things the source never said, they drop the one point that mattered,
and they are written for nobody in particular. These prompts fix each one: they name the reader, they say what must be
kept, and the last prompt checks a summary against its source. Status labels are explained in the
[README](../README.md#status-labels). All seven are 📝 Draft (written and reviewed, not yet run on a test set).

| # | Prompt | Use it for |
|---|--------|-----------|
| 1 | [Facts only](#1-facts-only) | Neutral bullets from any text |
| 2 | [Executive brief](#2-executive-brief) | A decision-maker with 30 seconds |
| 3 | [Long document (two passes)](#3-long-document-two-passes) | Anything longer than the model's comfortable context |
| 4 | [Meeting notes to actions](#4-meeting-notes-to-actions) | Decisions, owners, open questions |
| 5 | [Research paper for a general reader](#5-research-paper-for-a-general-reader) | Plain-language summary with the limits kept |
| 6 | [Same facts, three audiences](#6-same-facts-three-audiences) | Reusing one summary for different readers |
| 7 | [Faithfulness check](#7-faithfulness-check) | Catching claims the source does not support |

Variables use double braces, for example `{{TEXT}}`.

---

## 1. Facts only

```text
Summarize the TEXT as 5 to 8 bullet points.
- Include only facts, figures, names and dates that appear in the TEXT.
- Leave out opinions, adjectives and anything the author merely hopes or predicts, unless the prediction is itself the point (then say "The author predicts ...").
- Keep every number exactly as written.
- After each bullet, add the number of the sentence it came from in square brackets, for example [3].

TEXT (sentences numbered):
{{TEXT}}
```

**Tip:** number the sentences first (a one-line script does it). The bracket numbers let you spot-check any bullet in seconds.

---

## 2. Executive brief

```text
You are writing for {{READER, e.g. a head of operations}} who has 30 seconds.
Write exactly 4 sentences from the TEXT:
1. What happened or what is proposed.
2. Why it matters, with the single most important number.
3. The main risk or unknown.
4. The decision or action needed, and by when if the TEXT says.
Use only what the TEXT says. If a sentence has no support in the TEXT, write "Not stated in the source." for it.

TEXT:
{{TEXT}}
```

---

## 3. Long document (two passes)

**Pass 1: run once per chunk** (split by heading or about 1,500 words, keeping a 100-word overlap).

```text
Summarize this section of a longer document in 3 to 6 bullets.
Keep: claims, numbers, definitions, decisions. Drop: examples, repetition, transitions.
Start with the section title and chunk number so the pieces can be joined.

SECTION {{N}} of {{TOTAL}}: {{SECTION_TITLE}}
{{CHUNK}}
```

**Pass 2: run once on all the pass-1 outputs.**

```text
Below are summaries of consecutive sections of one document. Combine them into a single summary of at most {{WORDS}} words.
- Keep the document's own order of ideas.
- Merge repeated points; keep every number exactly.
- If two sections disagree, say so instead of choosing one.
- End with "Not covered:" and list any section whose content you left out.

SECTION SUMMARIES:
{{PASS_1_OUTPUTS}}
```

---

## 4. Meeting notes to actions

```text
From the NOTES, produce three lists.
DECISIONS: what was decided, one line each.
ACTIONS: owner, task, due date. If the owner or date is not stated, write "unassigned" or "no date". Never guess either.
OPEN QUESTIONS: things raised but not resolved.
Then write a 2-sentence summary of the meeting for someone who was absent.
Do not add tasks that were only discussed as possibilities.

NOTES:
{{NOTES}}
```

---

## 5. Research paper for a general reader

```text
Summarize the paper text for an intelligent reader with no background in {{FIELD}}.
Use this order, with a heading for each:
1. The question: one sentence.
2. What they did: 2 to 3 sentences. Say how many people, animals or samples, and how they were chosen.
3. What they found: the main result with its numbers exactly as given, and what the number means in everyday terms.
4. What it does not show: the authors' stated limits, plus one limit you can see from the design (label it "My reading").
5. Why it might matter: one sentence, hedged ("suggests", "may").
Define any technical term the first time you use it. Do not say a result "proves" anything.

PAPER TEXT:
{{TEXT}}
```

---

## 6. Same facts, three audiences

```text
Here is a summary that has already been checked against its source:
{{CHECKED_SUMMARY}}

Rewrite it three times without adding or removing any fact:
A. For a specialist: precise terms, numbers up front, 80 words.
B. For a manager: outcome and decision first, no jargon, 60 words.
C. For a curious 14-year-old: everyday words, one comparison, 60 words.
After the three versions, list any fact you were tempted to add and did not.
```

---

## 7. Faithfulness check

Run this on any summary, whether a person or a model wrote it.

```text
You are a fact-checker. Compare the SUMMARY to the SOURCE.
For every claim in the SUMMARY, answer with one of:
- SUPPORTED: with the exact quote from the SOURCE
- PARTLY SUPPORTED: say what is missing or exaggerated
- NOT IN SOURCE: the SOURCE does not say this
- CONTRADICTED: with the quote that contradicts it
Then list the 3 most important points of the SOURCE that the SUMMARY leaves out.
Finish with one line: PASS if there are no NOT IN SOURCE or CONTRADICTED items, otherwise FAIL.

SOURCE:
{{SOURCE}}

SUMMARY:
{{SUMMARY}}
```

**Why this one matters:** a second pass with a narrower job (check, don't write) is a cheap safeguard against a summary that sounds right but is not in the source. Run it before you publish or send any summary, and still read the flagged items yourself.
