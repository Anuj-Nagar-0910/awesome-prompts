# Science explainer prompts

Prompts for explaining science clearly without overselling it. They were written for blog-style
explainers such as [UnFogIt](https://unfogit.substack.com/). The shared rule: **make it simple, never make it wrong.**
Status labels are explained in the [README](../README.md#status-labels). All three are 📝 Draft.

---

## 1. One idea at three levels

```text
Explain {{CONCEPT}} three times.
Level 1: for a 10-year-old. 60 words. One everyday comparison. No technical terms.
Level 2: for a curious adult with no science background. 120 words. Name the one key term and define it.
Level 3: for a first-year university student. 150 words. Use the correct terms and one equation or unit if it helps.
Rules:
- All three levels must say the same true thing at different depth. Do not simplify by saying something false.
- After the three levels, write "Simplification check:" and list anything that Level 1 or 2 leaves out that a reader might wrongly assume.
```

## 2. Analogy with its limits

```text
Give me one analogy that explains {{CONCEPT}} to {{AUDIENCE}}.
Then fill in this table:
| What the analogy gets right | Where the analogy breaks | The wrong idea a reader might take away |
Give at least 3 rows. If the analogy is likely to create a common misconception, say so and offer a better one.
```

## 3. Blog post from a paper, with honest limits

```text
I am writing a 700-word explainer for general readers about the paper below.
Write an outline and a draft that:
1. Opens with a concrete question or scene, not "Scientists have discovered".
2. States the finding with its numbers exactly as the paper gives them.
3. Explains how the study was done in two sentences, including how many participants or samples.
4. Has a section called "What we still don't know" that uses the authors' stated limits plus any limit you can see from the design.
5. Avoids "proves", "breakthrough" and "cure" unless the paper uses them.
6. Ends with one thing the reader can do or watch for.
Then list each factual claim in the draft with the sentence of the paper that supports it, so I can check them.

PAPER (abstract and key sections):
{{TEXT}}
```

**After drafting:** run the [faithfulness check](summarization.md#7-faithfulness-check) from the summarization prompts, with the paper as the source.
