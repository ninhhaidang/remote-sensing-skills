---
name: rs-ref
description: PLANNED (not implemented yet). Knowledge on reference data for remote sensing: field measurements, labels, existing maps, sampling design and their uncertainty.
user-invocable: false
---

# rs-ref

**Status: planned — not written yet (v0.1.0).** This file fixes the skill's scope and the contracts the core skills already rely on. Until it is written, do the work with the user directly, produce the files listed under *Contract*, and say that this skill is not implemented yet.

## Scope

- Field data and labels: collection, positional and temporal matching to imagery, label noise.
- Existing maps as reference: suitability, resolution and date mismatch.
- Sampling design for training and for accuracy assessment.

## Contract

- Reference data lives in `data/ref/` and is described in `docs/data-card.md`.
