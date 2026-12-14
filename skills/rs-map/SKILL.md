---
name: rs-map
description: Knowledge on producing large-area map products from a finished run — tiling with overlap, inference over tiles, seam handling, mosaicking, output formats (Cloud Optimized GeoTIFF), nodata, and the provenance sidecar naming the run that made the product. Use when predicting over a full area, exporting a map, or writing anything to products/.
user-invocable: false
metadata:
  version: "1.3"
  last-reviewed: "2026-12-14"
---

# rs-map: from a run to a product

A product is made by one finished run and says so. Required when `goal` is `application` or
`data-product`. Producing a map is expensive and overwrites nothing: ask the user before a
full-area run, and write each version to a new file.

## Which run

The final configuration chosen on validation results, normally the run the test set was opened
for (rs-lock). The map is produced with that run's `config.yaml` and weights, by a script
(`scripts/predict.py --run-dir experiments/NNN-slug --out products/...`, or the project's own),
never from a notebook. Running it as a `process` run with that run as parent
(`rs_run.py new --kind process --parent NNN`, then `exec`) keeps the settings and log of every
map version next to the experiments. Inputs are preprocessed by the same chain as the training data, with the same
normalisation statistics.

## Tiling and inference

- Tile the area on the common grid (rs-stack). Tile size is what memory allows; larger is better
  for context.
- **Overlap** tiles by at least the model's receptive field, or a quarter to half a tile when it
  is unknown or larger than the tile (transformers, deep encoders). Predictions near tile edges
  lack context.
- **Merge** either by keeping only the central part of each tile, or by blending overlapping
  probabilities with a window that falls to zero at the edges (pad the area by the overlap, or
  the outer border of the mosaic gets no weight). Merge probabilities or logits, then take the
  class; merging class labels leaves seams.
- Detection: run with overlap, map boxes to global coordinates, then apply non-maximum
  suppression across tile borders.
- Skip tiles that are entirely nodata; carry the nodata mask to the output.
- Make the run restartable: write per-tile outputs, then mosaic. Log failed tiles.
- Check a few tile borders visually, and compare predictions of a validation block made through
  the tiled path with those from the evaluation path. They should agree.

## Post-processing

Any filter (minimum mapping unit, sieve, morphological clean-up, masks for slope or permanent
water) changes the map and therefore its accuracy. Each one is a config option of the predict
script, recorded in the sidecar, and applied before the accuracy assessment, not after.

## Output format

- **Cloud Optimized GeoTIFF**: internal tiling (512), overviews, compression (DEFLATE or ZSTD;
  LZW is fine; add a predictor for continuous data).
- Overviews: nearest or mode for class maps, average for continuous values.
- Data type as small as fits: `uint8` for class maps, scaled integers or `float32` for continuous
  values. State scale and offset.
- A declared nodata value that is not a valid class or measurement.
- Class maps: embed a colour table and class names, or ship a legend file.
- Optional layers: per-pixel confidence or probability, number of valid observations.
- Vector products: GeoPackage or GeoParquet, with attribute definitions.

## Provenance sidecar

Next to every product file, `<product>.meta.json`:

```json
{"product": "flood_2023_v1.tif", "run": "012-sar-fusion", "created": "2026-11-12",
 "config_sha256": "...", "inputs": ["s1_stack_2023", "s2_composite_2023"],
 "crs": "EPSG:32648", "resolution": 10, "nodata": 255,
 "classes": {"0": "no water", "1": "flood", "2": "permanent water"},
 "postprocessing": {"min_mapping_unit_px": 9},
 "accuracy": "docs/accuracy.md"}
```

`inputs` are ids from `data/manifest.json`. Write a short `products/README.md` listing the
products, their versions and which one the paper uses.

## After the map exists

Assess it: a probability sample and `rs_accuracy.py` (rs-valid, `references/map-accuracy.md`),
written to `docs/accuracy.md`. `rs_check.py write` requires both the product and the assessment.
Areas quoted anywhere come from that assessment, not from counting pixels.
