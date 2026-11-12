---
name: rs-data
description: PLANNED (not implemented yet). Prepare image data and reference data for an rs project: acquisition, preprocessing, manifest, data card and calibration/validation/test split. Use when the user needs to download, preprocess, organise or split data.
---

# rs-data

**Status: planned — not written yet (v0.1.0).** This file fixes the skill's scope and the contracts the core skills already rely on. Until it is written, do the work with the user directly, produce the files listed under *Contract*, and say that this skill is not implemented yet.

## Scope

- Acquire and record raw data (add-only `data/raw/`, or cloud collection IDs).
- Preprocess to `data/proc/`, stack to a common grid in `data/stack/` (rs-stack), reference data in `data/ref/` (rs-ref).
- Split with independence between calibration and validation (rs-valid); public benchmarks keep the official split.
- Uses rs-sensor, rs-ref, rs-stack, rs-valid.

## Contract

- `data/manifest.json`: JSON object, at minimum `{"items": [{"id", "path" or "collection", "sensor", "date", "source"}]}`. Checked (exists, non-empty) by `rs_check.py exp`.
- `docs/data-card.md`: sources, licences, AOI, dates, preprocessing chain, known issues. Checked by `rs_check.py exp`.
- `data/split.json` when `has_learning`: e.g. `{"method": "spatial blocks", "train": [...], "val": [...], "test": [...]}`; `"official": true` required when `data_mode: public-benchmark`.
