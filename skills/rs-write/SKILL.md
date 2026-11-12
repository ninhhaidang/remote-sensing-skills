---
name: rs-write
description: PLANNED (not implemented yet). Write the paper from recorded results: claims list with evidence, tables and figures from the ledger and products. Use only when the user asks to write the paper or a results section.
disable-model-invocation: true
---

# rs-write

**Status: planned — not written yet (v0.1.0).** This file fixes the skill's scope and the contracts the core skills already rely on. Until it is written, do the work with the user directly, produce the files listed under *Contract*, and say that this skill is not implemented yet.

## Scope

- Build `paper/claims.md`: every claim tied to run ids, verdicts, test result or product accuracy, labelled supported / not supported / inconclusive.
- Tables and figures come from scripts (`rs_ledger.py report`, rs-map, rs-valid), copied into `paper/figures/`.
- Uses rs-valid and rs-map.

## Contract

- Requires `rs_check.py write` to pass: a finished run, `experiments/ledger.csv`, `experiments/REPORT.md`; products and `docs/accuracy.md` when `goal` is application or data-product; warns when the test set is not opened yet.
