---
name: rs-method
description: Method knowledge packs for remote sensing — deep learning, foundation models, classical ML, indices and thresholds, physical models, time series, change detection, object detection, InSAR, restoration — each giving when to use it, baselines, parameters worth sweeping, failure modes and evaluation specifics. Use when choosing a method or baseline, planning which parameters to test, or interpreting a method's results, loading only the packs named in methods in .rs/config.yaml.
user-invocable: false
metadata:
  version: "1.0"
  last-reviewed: "2026-11-12"
---

# rs-method: knowledge by method family

One file per pack in `references/`, all with the same sections. Read only the packs listed in
`methods` in `.rs/config.yaml` (before a project exists: the ones the idea involves).

| `methods` value | Pack |
|---|---|
| `deep-learning` | [references/deep-learning.md](references/deep-learning.md) |
| `foundation-model` | [references/foundation-model.md](references/foundation-model.md) |
| `classical-ml` | [references/classical-ml.md](references/classical-ml.md) |
| `index-threshold` | [references/index-threshold.md](references/index-threshold.md) |
| `physical-model` | [references/physical-model.md](references/physical-model.md) |
| `time-series` | [references/time-series.md](references/time-series.md) |
| `change-detection` | [references/change-detection.md](references/change-detection.md) |
| `object-detection` | [references/object-detection.md](references/object-detection.md) |
| `insar` | [references/insar.md](references/insar.md) |
| `restoration` | [references/restoration.md](references/restoration.md) |

## How the sections map to the workflow

| Section | Used by | For |
|---|---|---|
| When to use | rs-research, `/rs-plan` | choosing between candidate approaches |
| Baselines | `/rs-plan` | the B codes: what a reviewer expects to see beaten |
| Parameters worth sweeping | `/rs-plan`, rs-exp | the H codes, and the order to test them; each becomes a config key |
| Failure modes | rs-exp, rs-diag | what to check when a result is surprising |
| Evaluation specifics | `/rs-plan`, rs-valid | what the usual metric hides for this method |

Every parameter named in a pack must exist as a key in `configs/` before it can be changed by a
run (rs-exp: one run, one change). A simple baseline from another family (an index threshold, a
random forest) is cheap and belongs in almost every plan.

## Limits of the packs

Each pack ends with **Review status**: the date of the last review and what was checked. The
packs are checklists written from general knowledge. Model names, weights and benchmarks move
fast, and defaults differ between libraries: confirm them in the library's or model's own
documentation, and record the versions used in the run config. The references were checked to
exist (CrossRef), not re-read; cite one only after opening it (rs-research).

## A method without a pack

A name in `methods` with no pack produces a warning in `rs_check.py setup`. Work from the
method's papers and tell the user there is no pack. To add one: copy
[references/_template.md](references/_template.md) to `references/<name>.md`, fill every section,
add the name to `KNOWN_METHODS` in `rs-setup/scripts/rslib.py` and to
`rs-setup/references/profile.md`, and add a row to the table above.
