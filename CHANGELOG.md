# Changelog

## 0.1.0 — 2026-11-12

First skeleton and core.

- Plugin manifest, marketplace entry, hooks (SessionStart status, PreToolUse guard).
- Core skills written: rs-setup, rs-exp, rs-track, rs-log, rs-ask.
- Runtime scripts (stdlib only): rslib, rs_init, rs_check, rs_state, rs_run, rs_ledger,
  rs_journal, rs_status, rs_query.
- Planned skills present as scope + contract stubs: rs-research, rs-plan (with interim protocol
  template), rs-data, rs-write, rs-sensor, rs-method, rs-ref, rs-stack, rs-valid, rs-map, rs-diag.
- Tests: tests/test_core.py (20 end-to-end tests). Evals: evals/core.json (prompts, not automated).
