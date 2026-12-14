---
name: rs-data
description: Prepare image data and reference data for an rs project — acquisition, preprocessing, stacking, reference data, the calibration/validation/test split, data/manifest.json and docs/data-card.md. Use when the user needs to download, preprocess, organise, stack or split data in a project that has .rs/.
argument-hint: "[what to prepare]"
metadata:
  version: "1.2"
  last-reviewed: "2026-12-14"
---

# rs-data: data, manifest, split

Turns what the study needs into files the experiments can use, and records where every file came
from. It can start before the plan is locked: seeing what data exists often shapes the plan. All
commands are `python .rs/bin/<script>` from the project root.

## Before anything

1. `rs_check.py setup`. Then `rs_state.py show`:
   - **protocol locked** → follow its data and validation sections; they decide the split.
   - **no locked protocol yet** → prepare what the user asked for, design the split with rs-valid
     yourself, and say in one line that the plan will build on it and that changing it after the
     lock is an amendment. Keep the test part unseen from the start, exactly as below.
2. Read `docs/protocol.md` (data and validation sections) if it exists, and `.rs/config.yaml`.
3. Read the knowledge you need: the rs-sensor packs named in `sensors`; rs-stack when more than
   one source or date is combined; rs-ref for reference data; rs-valid before splitting.

## Steps

1. **Plan the acquisition.** List what will be fetched: source, product and level, dates, tiles,
   estimated size. Small downloads (a few GB, free, no quota) go ahead: state the size and start.
   Ask first for anything larger, paid, quota-limited, or a large cloud export.

2. **Acquire.**

   | `data_mode` | Do |
   |---|---|
   | `self-prepared` | download into `data/raw/<source>/`, original file names, nothing modified. `data/raw/` is add-only: the guard blocks changes to existing files. |
   | `public-benchmark` | download the official release into `data/raw/<benchmark>/`; record version and checksum; keep the official split files. |
   | `cloud` | no local raw files. Record platform, collection id, filters and the export or processing code (`scripts/`), so the same data can be requested again. |

3. **Preprocess** with a script (in `scripts/`, or the project's own) that reads its parameters
   from a config file (`configs/data/*.yaml` in a standard project) and writes to `data/proc/`.
   Running it as a `process` run (`rs_run.py new --kind process --from <config>`, then `exec`)
   records the exact settings and log next to the experiments; it needs no plan and no metrics.
   Follow the pack's preprocessing chain in order. No manual steps in a GUI; if one is
   unavoidable, write it in the data card. Mask before computing indices or
   composites, and have the script report the valid fraction of each scene; exclude scenes that
   are mostly masked and list them in the data card. Stack to the common grid (`crs`,
   `resolution` in the profile) into `data/stack/` following rs-stack, and run its registration
   check when `temporal` is `bi` or `series` or sensors are mixed.

4. **Reference data** goes to `data/ref/` following rs-ref: source, collection date, positional
   accuracy, class definitions, how it was matched to the imagery in space and time.

5. **Split** (only when `has_learning: true`). Design it with rs-valid: the split unit is a
   spatial block, scene, site or year, never a random pixel or an overlapping patch. Write
   `data/split.json`; for `public-benchmark` copy the official split and set `"official": true`.
   The test part is written once and not looked at again: no statistics, no plots, no tuning on it.

6. **Write `data/manifest.json`** (format below), one item per file or collection actually used.

7. **Write `docs/data-card.md`** from [assets/data-card.md](assets/data-card.md).

8. **Verify and hand over.** Journal what was prepared and any known issue
   (`rs_journal.py add --kind note --text "..."`). If `rs_check.py exp` prints `READY`, run
   `rs_state.py set-stage exp` and go on to the baseline. If only the lock is missing, say the
   data is ready, that quick runs on it are probes until the plan is locked, and offer to draft
   or finish the plan.

## File formats

`data/manifest.json`:

```json
{"items": [
  {"id": "s1_20230814_asc", "path": "data/raw/s1/S1A_IW_GRDH_....zip", "sensor": "sar",
   "date": "2023-08-14", "source": "ASF", "product": "GRD", "sha256": "..."},
  {"id": "s2_20230702_t48pwv", "path": "data/raw/s2/S2B_MSIL2A_....SAFE", "sensor": "multispectral",
   "date": "2023-07-02", "source": "CDSE", "product": "L2A", "item_id": "S2B_MSIL2A_...",
   "processing_baseline": "05.09", "valid_fraction": 0.83},
  {"id": "s2_l2a_2023", "collection": "COPERNICUS/S2_SR_HARMONIZED", "sensor": "multispectral",
   "date": "2023-06-01/2023-09-30", "source": "Google Earth Engine", "filter": "cloud < 30%"}
]}
```

Each item needs `id`, `path` or `collection`, `sensor`, `date`, `source`. Record as well, when
they exist: `product` (level), `item_id` (the provider's or catalogue's id), `processing_baseline`
or product version (two scenes of the same level are not comparable across a baseline change; see
the multispectral pack), and `valid_fraction` (share of the AOI left after masking, written by
the preprocessing script). Add derived stacks with `"derived_from": [ids]` and the script that
made them.

`data/split.json`:

```json
{"method": "spatial blocks, 10 km", "unit": "block", "seed": 0, "official": false,
 "train": ["b01", "b02"], "val": ["b03"], "test": ["b04"]}
```

The lists hold unit ids (blocks, scenes, sites), not pixels. A unit appears in one list only.

## Never

- modify or delete files in `data/raw/`;
- download or export large data without asking;
- compute normalisation statistics, class weights or thresholds on validation or test data;
- move a unit between train, val and test once the plan is locked. If the split must change then,
  it is a protocol amendment (rs-plan, *Amending*) and earlier runs no longer compare.
