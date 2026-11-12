---
name: rs-diag
description: PLANNED (not implemented yet). Checklist for diagnosing unexpected remote sensing experiment results: data leakage, misregistration, label errors, normalisation, class imbalance, NaNs, training failures.
user-invocable: false
---

# rs-diag

**Status: planned — not written yet (v0.1.0).** This file fixes the skill's scope and the contracts the core skills already rely on. Until it is written, do the work with the user directly, produce the files listed under *Contract*, and say that this skill is not implemented yet.

## Scope

- Ordered checks from cheap to expensive; each check names the evidence to look at.
- Writes findings to `experiments/NNN/diag.md` and the journal.

## Contract

- Read-only on data and runs except `experiments/NNN/diag.md`; findings go to the journal via `rs_journal.py`.
