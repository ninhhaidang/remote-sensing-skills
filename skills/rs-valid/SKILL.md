---
name: rs-valid
description: PLANNED (not implemented yet). Knowledge on validation in remote sensing: independent calibration/validation splits, spatial and temporal autocorrelation, metrics, and map accuracy assessment with area estimation.
user-invocable: false
---

# rs-valid

**Status: planned — not written yet (v0.1.0).** This file fixes the skill's scope and the contracts the core skills already rely on. Until it is written, do the work with the user directly, produce the files listed under *Contract*, and say that this skill is not implemented yet.

## Scope

- Split design that keeps validation independent of calibration (spatial/temporal blocks).
- Metric choice per task; confidence intervals.
- Map accuracy assessment and area estimation for application and data-product goals.

## Contract

- `docs/accuracy.md` holds the map accuracy assessment when `goal` is application or data-product (checked by `rs_check.py write`).
- The test set is opened once with `rs_state.py open-test`; `rs_check.py` flags test metrics elsewhere as leakage.
