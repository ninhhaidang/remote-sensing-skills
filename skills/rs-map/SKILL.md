---
name: rs-map
description: PLANNED (not implemented yet). Knowledge on producing large-area map products: tiling, inference over tiles, mosaicking, formats (COG), metadata and provenance.
user-invocable: false
---

# rs-map

**Status: planned — not written yet (v0.1.0).** This file fixes the skill's scope and the contracts the core skills already rely on. Until it is written, do the work with the user directly, produce the files listed under *Contract*, and say that this skill is not implemented yet.

## Scope

- Tiling with overlap and seam handling; mosaicking.
- Output formats (Cloud Optimized GeoTIFF), nodata, compression, overviews.
- Metadata and provenance: run id, config, data versions.

## Contract

- Products go to `products/` with a sidecar metadata file naming the run id that produced them (`rs_check.py write` currently checks only that `products/` is not empty for application and data-product goals).
