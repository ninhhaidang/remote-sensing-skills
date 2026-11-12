# Changelog

## 0.2.0 — 2026-11-12

All skills written.

- Workflow skills: rs-research (note template), rs-plan (protocol template, amendment path),
  rs-data (manifest and split formats, data-card template), rs-write (claims list).
- Knowledge skills: rs-valid (split design, metrics, map accuracy reference), rs-ref, rs-stack,
  rs-map (tiling, COG, provenance sidecar), rs-diag (ordered checklist, diag.md).
- Knowledge packs: 10 sensor packs in rs-sensor and 10 method packs in rs-method, plus templates.
  Written from general knowledge; not yet checked against provider documentation.
- New runtime script `rs_accuracy.py` (rs-valid): stratified accuracy and area estimators after
  Olofsson et al. 2014, installed in `.rs/bin`. Test: tests/test_accuracy.py (the paper's example).
- rs-exp points to rs-diag and the method packs; rs-ask lists docs/accuracy.md.
- Evals: evals/workflow.json (prompts for the new skills, not automated). Root .gitignore.

## 0.1.0 — 2026-11-12

First skeleton and core.

- Plugin manifest, marketplace entry, hooks (SessionStart status, PreToolUse guard).
- Core skills written: rs-setup, rs-exp, rs-track, rs-log, rs-ask.
- Runtime scripts (stdlib only): rslib, rs_init, rs_check, rs_state, rs_run, rs_ledger,
  rs_journal, rs_status, rs_query.
- Planned skills present as scope + contract stubs: rs-research, rs-plan (with interim protocol
  template), rs-data, rs-write, rs-sensor, rs-method, rs-ref, rs-stack, rs-valid, rs-map, rs-diag.
- Tests: tests/test_core.py (20 end-to-end tests). Evals: evals/core.json (prompts, not automated).
