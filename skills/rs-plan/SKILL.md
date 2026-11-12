---
name: rs-plan
description: PLANNED (not implemented yet). Write and lock the research protocol docs/protocol.md: questions, metrics, primary metric, validation design and coded plan (H#, B#, A#). Use only when the user asks to plan or lock the study.
disable-model-invocation: true
---

# rs-plan

**Status: planned — not written yet (v0.1.0).** This file fixes the skill's scope and the contracts the core skills already rely on. Until it is written, do the work with the user directly, produce the files listed under *Contract*, and say that this skill is not implemented yet.

## Scope

- Research questions and hypotheses; what result would support or reject each.
- Primary metric (also set `track.primary_metric` and `track.higher_is_better` in `.rs/config.yaml`) and secondary metrics.
- Validation design: calibration/validation/test independence (spatial/temporal blocking), map accuracy assessment when `goal` is application or data-product.
- Coded plan: B# baselines, H# hypothesis runs, A# ablations; expected compute.
- Lock with `python .rs/bin/rs_state.py lock-protocol` after the user approves.

## Contract

- `docs/protocol.md` exists, defines plan codes, one per line starting with the code (`- **H1**: ...`, `| B1 | ...`, `A1. ...`; mentions inside sentences such as band "B8" do not count), and is locked (sha256 in `.rs/state.yaml`). Checked by `rs_check.py data`.
- `track.primary_metric` is set. Checked by `rs_check.py data`.
- Changing a locked protocol: ask the user, `rs_state.py unlock-protocol --reason "..."`, edit, `rs_state.py lock-protocol`. The reason goes to the journal as a decision.
- Interim template: [assets/protocol.md](assets/protocol.md).
