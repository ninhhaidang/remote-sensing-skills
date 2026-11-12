---
name: rs-method
description: PLANNED (not implemented yet). Method knowledge packs (deep learning, foundation models, classical ML, indices and thresholds, physical models, time series, change detection, object detection, InSAR, restoration) loaded according to methods in .rs/config.yaml.
user-invocable: false
---

# rs-method

**Status: planned — not written yet (v0.1.0).** This file fixes the skill's scope and the contracts the core skills already rely on. Until it is written, do the work with the user directly, produce the files listed under *Contract*, and say that this skill is not implemented yet.

## Scope

- One file per pack in `references/<pack>.md` with the same sections: when to use, baselines, key parameters worth sweeping, failure modes, evaluation specifics, key references.
- Only packs named in `methods` are loaded.

## Contract

- Pack names must match `KNOWN_METHODS` in `rs-setup/scripts/rslib.py`.
