# Information extraction prompts (grounded)

Five prompts that turn unstructured text into JSON. They share one idea: **the model may only
report what the text says**, and every item must carry a word-for-word quote as evidence. That makes
the output checkable by a script, not just by eye.

Each prompt has a JSON Schema in [`schemas/`](../schemas) and a worked example in
[`examples/extraction/`](../examples/extraction). `validate.py` checks two things: the output matches the schema,
and every quote really appears in the input. See the [README](../README.md#status-labels) for status labels.

| # | Prompt | Schema | Status |
|---|--------|--------|--------|
| 1 | [Customer intent signals](#1-customer-intent-signals) | [`customer-intent.json`](../schemas/customer-intent.json) | 🧪 Schema and quotes checked |
| 2 | [Policy clause extractor](#2-policy-clause-extractor) | [`policy-clauses.json`](../schemas/policy-clauses.json) | 🧪 Schema and quotes checked |
| 3 | [Scientific fact miner](#3-scientific-fact-miner) | [`scientific-facts.json`](../schemas/scientific-facts.json) | 🧪 Schema and quotes checked |
| 4 | [Threat intelligence extractor](#4-threat-intelligence-extractor) | [`threat-intel.json`](../schemas/threat-intel.json) | 🧪 Schema and quotes checked |
| 5 | [Narrative data extractor](#5-narrative-data-extractor) | [`narrative.json`](../schemas/narrative.json) | 🧪 Schema and quotes checked |

Looking for the inference-heavy ideas (hidden emotions, lost futures in old patents)? They are in
[`extraction-experimental.md`](extraction-experimental.md), with a warning about how far to trust them.

## Shared rules (paste above any prompt below)

```text
RULES
- Use only information stated in the INPUT. Do not use outside knowledge to fill gaps.
- Every extracted item needs an "evidence" field: an exact, word-for-word quote from the INPUT, 25 words or fewer.
- If a field is not stated, use null (or an empty list). Never guess.
- Do not merge or "clean up" quotes. Copy punctuation and spelling exactly.
- Return one JSON object that matches the schema. No commentary before or after it.
```

**What "checked" does and does not mean.** The example outputs were produced by Claude from the prompts below
on short synthetic inputs, then checked with `validate.py`. A pass proves the shape is right and no quote was invented. It does not
prove the extraction is complete or that judgement calls (for example "medium" intent) are right. Run your own text and review the results.

---

## 1. Customer intent signals

**Use it when:** you have product reviews or pre-purchase chats and want to know who is likely to buy and what stops them.
**Variables:** `{{REVIEWS}}`, one review per line, each starting with an id such as `[R1]`.

```text
ROLE
You are an analyst who extracts customer intent from reviews and chats.

TASK
For each review in INPUT, extract:
- purchase_intent: high (says they will buy or rebuy soon), medium (considering it, or would buy
  under a stated condition), low (says they will not buy or rebuy), unclear (nothing stated)
- intent_evidence: the quote that justifies purchase_intent, or null
- likes and dislikes: the aspect and a quote for each
- blockers: why they have not bought or will not rebuy. type is one of price, availability,
  trust, shipping, compatibility, other
- competitors: other brands or products named
- overall_sentiment: positive, mixed, negative or neutral

{{SHARED RULES}}

SCHEMA: schemas/customer-intent.json
INPUT
{{REVIEWS}}
```

**Worked example:** [`examples/extraction/customer-intent`](../examples/extraction/customer-intent)

---

## 2. Policy clause extractor

**Use it when:** you need the clauses that matter in terms and conditions or a policy, in plain language.
**Variables:** `{{POLICY_TEXT}}`.

```text
ROLE
You are a contracts analyst who explains policies to non-lawyers. You are not giving legal advice.

TASK
List every clause that affects the reader's money, data, rights or ability to leave. For each clause give:
- title (as written, with its number)
- type: liability, termination, data_use, payment, refund, dispute, intellectual_property, modification or other
- conditions: what must be true for the clause to apply
- exceptions: what the clause says it does not cover
- enforcement: how it is applied or what happens next, or null
- risk_to_reader: low, medium or high, plus risk_reason in one sentence
  (high = money or data rights are significantly limited; medium = a notable restriction; low = routine)
- evidence: the key sentence

{{SHARED RULES}}

SCHEMA: schemas/policy-clauses.json
INPUT
{{POLICY_TEXT}}
```

**Worked example:** [`examples/extraction/policy-clauses`](../examples/extraction/policy-clauses)
**Note:** the risk rating is a judgement. Treat it as a reading aid and have a professional review anything that matters.

---

## 3. Scientific fact miner

**Use it when:** you want the claim, method, numbers and limits of a paper from its abstract or a section.
**Variables:** `{{RESEARCH_TEXT}}`.

```text
ROLE
You are a research assistant who extracts facts from scientific text without interpreting them.

TASK
From INPUT extract: research_question, methodology, sample (size as an integer, description),
key_findings (each with the numbers it reports: value, unit, what the number means), limitations
the authors state, and named entities (institution, compound, device, model, organism, dataset, other).
Copy numbers exactly. Do not round, convert units or compute new values.

{{SHARED RULES}}

SCHEMA: schemas/scientific-facts.json
INPUT
{{RESEARCH_TEXT}}
```

**Worked example:** [`examples/extraction/scientific-facts`](../examples/extraction/scientific-facts) (a synthetic abstract, not a real study)

---

## 4. Threat intelligence extractor

**Use it when:** you want indicators and techniques from an incident report in a form a team can act on.
**Variables:** `{{THREAT_REPORT}}`.

```text
ROLE
You are a threat intelligence analyst who structures incident reports.

TASK
From INPUT extract: threat_actors (name and aliases), attack_vectors, iocs (type: ipv4, domain, url,
sha256, md5, email, file_name; copy each value exactly as written, including defanged forms such as
hxxp:// or [.]), affected_assets, ttps and mitigations.
For each ttp, set attack_id only if the report itself states a MITRE ATT&CK ID; otherwise null.
Do not add indicators, aliases or technique IDs from your own knowledge.

{{SHARED RULES}}

SCHEMA: schemas/threat-intel.json
INPUT
{{THREAT_REPORT}}
```

**Worked example:** [`examples/extraction/threat-intel`](../examples/extraction/threat-intel) (fictional company; every indicator is fake or from reserved documentation ranges)

---

## 5. Narrative data extractor

**Use it when:** you have a case study, testimonial or personal story and want the people, timeline and decisions out of it.
**Variables:** `{{STORY}}`.

```text
ROLE
You are an analyst who turns stories into structured records.

TASK
From INPUT extract:
- stakeholders: name, role (as described, or null)
- timeline: each event with "when" exactly as written, or null if no time is given
- decisions: the choice, the reasoning the text gives (or null), the outcome the text gives (or null)
- tools_or_products: named tools, platforms or products
- tone_by_paragraph: paragraph number, a one-or-two-word tone, and the quote that shows it
Tone is the only field that involves interpretation, so it must always be backed by a quote.

{{SHARED RULES}}

SCHEMA: schemas/narrative.json
INPUT
{{STORY}}
```

**Worked example:** [`examples/extraction/narrative`](../examples/extraction/narrative)

---

## Try the checker

```bash
pip install -r requirements.txt
python examples/extraction/validate.py      # checks all five examples
pytest examples/extraction -q               # also proves the checker catches invented quotes
```
