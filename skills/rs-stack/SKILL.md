---
name: rs-stack
description: PLANNED (not implemented yet). Knowledge on co-registration, common grids and multi-source / multi-temporal stacking of remote sensing data.
user-invocable: false
---

# rs-stack

**Status: planned — not written yet (v0.1.0).** This file fixes the skill's scope and the contracts the core skills already rely on. Until it is written, do the work with the user directly, produce the files listed under *Contract*, and say that this skill is not implemented yet.

## Scope

- Co-registration and its check; resampling choices by data type.
- Common grid from `crs` and `resolution` in `.rs/config.yaml`.
- Multi-temporal compositing and gap handling.

## Contract

- Stacks are written to `data/stack/` and listed in `data/manifest.json`.
