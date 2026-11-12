---
name: rs-research
description: PLANNED (not implemented yet). Turn a remote sensing research idea into options: search literature, datasets and methods, and write cited notes to docs/research/. Use when the user has an idea and needs related work, data sources or candidate methods.
---

# rs-research

**Status: planned — not written yet (v0.1.0).** This file fixes the skill's scope and the contracts the core skills already rely on. Until it is written, do the work with the user directly, produce the files listed under *Contract*, and say that this skill is not implemented yet.

## Scope

- Clarify the idea: phenomenon, region, sensors, what would count as a result.
- Search literature, datasets (public benchmarks, archives, cloud catalogues) and methods; uses rs-sensor and rs-method packs.
- Cite only sources that were actually opened and read; record URL/DOI and access date.
- End with 2–3 candidate approaches with data, method, validation idea, risks and rough cost.

## Contract

- Writes `docs/research/*.md` (one file per topic plus `options.md`). Works before `.rs/` exists.
- `rs_check.py plan` warns (does not block) when `docs/research/` is empty.
- `rs-setup` reads these notes to pre-fill the project profile.
