# Evaluation

Run:

```bash
python3 evaluation/evaluate.py
```

## Current results (v0.1, 31 December 2026)

| Metric | Result |
|---|---|
| Category accuracy | 12/12 (100%) |
| Priority accuracy | 12/12 (100%) |
| Unit tests | 5 passing |

Caution: the 12 sample tickets are self-authored and easy. This proves the evaluation harness works; it is not evidence of production accuracy.

## Before v1.0

- Expand to at least 30 tickets, including paraphrases, mixed-category tickets, and ambiguous cases written without looking at the classifier keywords.
- Compare rule-based versus LLM classification on the same set.
- Record draft approval/edit/rejection rates during manual review.
- Record average processing time and, for the LLM version, cost per ticket.
- Keep failure cases and what changed because of them.
