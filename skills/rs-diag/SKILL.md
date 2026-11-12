---
name: rs-diag
description: Ordered checklist for diagnosing unexpected remote sensing experiment results — failed runs, NaNs, metrics at chance level, sudden drops, results too good to be true, validation and test disagreeing — covering leakage, misregistration, label errors, normalisation, nodata, class imbalance and training failures. Use when a run's result is surprising or a run failed, before interpreting it or trying a fix. It only reads and reports; the fix is a new run through rs-exp.
user-invocable: false
metadata:
  version: "1.0"
  last-reviewed: "2026-11-12"
---

# rs-diag: find the cause before changing anything

Diagnose first, fix later. This skill only reads data and runs, and writes its findings to
`experiments/NNN-slug/diag.md` and the journal. A fix is a new run through rs-exp (a config or
code change with a parent), never an edit of the surprising run.

All commands are `python .rs/bin/<script>` from the project root.

## Procedure

1. State the surprise in one line: what was expected, what happened, compared with which run.
2. Work down the checks, cheapest first. Stop at the first check that explains the result, then
   confirm it with one targeted test.
3. Write `diag.md` (format below) and a journal entry: `note` for the finding, `lesson` if it is
   reusable, `question` if the cause is still open, `deadend` if an idea is ruled out.
4. Propose the next run to the user. If the cause is in the data or the split, say which earlier
   runs are affected; they may all need repeating.

## Checks

### 1. The run itself (minutes)

- `log.txt`: first error or warning, out-of-memory, NaN or inf in the loss, early exit.
- `rs_run.py diff <parent> NNN`: is the only difference the intended change? Did a default change?
- `config.yaml`: does the run point at the intended data, split and checkpoint?
- `metrics.json`: split name, metric names, number of seeds; is the primary metric the one in
  `track.primary_metric`?
- Is the difference inside the noise floor (`rs_query.py run NNN`)? Then there is nothing to explain.
- Code state: did the code change since the parent ran, without a config option?

### 2. Inputs as the model sees them (minutes to an hour)

- Plot a few input samples with their labels after the full loading pipeline, not from the files.
- Value ranges per band: unscaled integers, dB against linear, reflectance offsets, a processing
  baseline change part-way through a series.
- Nodata: is it masked, or fed in as zero and counted in the loss and metric?
- Normalisation: statistics from training data only, same statistics at validation and inference,
  correct band order.
- Band order and count against what the model or pretrained weights expect.
- Label alignment: overlay labels on imagery; check for a pixel shift, a flipped axis, a CRS
  mismatch, or labels from another date.
- Class balance per split part: a class missing from validation, or a part dominated by one class.

### 3. Too good to be true

- Overlap between train and validation or test: the same unit id in two lists of
  `data/split.json`, overlapping patches, neighbouring pixels of one polygon, the same location at
  another date.
- A feature that encodes the label: a band derived from the reference map, a mask, coordinates,
  acquisition metadata that correlates with class.
- Statistics, thresholds or early stopping fitted on the evaluation split.
- Test metrics appearing before `open-test`: `rs_check.py all` reports leakage.
- Evaluation only on easy areas (cloud-free, flat, labelled where interpretation was easy).

### 4. Training behaviour (learning methods)

- Curves: loss flat from the start (learning rate, frozen weights, labels not reaching the loss);
  diverging (learning rate, bad samples, mixed precision); training good and validation poor
  (overfitting, or a distribution shift between parts); both poor (capacity, inputs, labels).
- Can the model overfit a handful of samples? If not, the pipeline is broken, not the idea.
- Predictions collapsed to one class: imbalance, loss weighting, a wrong ignore index.
- Batch normalisation with tiny batches; augmentation that breaks the signal.
- Seed sensitivity: run a `repeat` before believing a single surprising number.

### 5. Evaluation

- One confusion matrix over the whole split, or an average of per-patch scores? Micro or macro?
- Are ignored pixels and nodata excluded the same way as in the parent run?
- Tiled inference against direct evaluation on the same block (rs-map).
- Per-class and per-region breakdown in `eval/`: is the change everywhere, or in one class, scene
  or date?

### 6. Data and physics (hours)

- Per-scene results against acquisition conditions: incidence angle, orbit direction, season,
  sun angle, cloud remnants, snow, wind, soil moisture. Read the pitfalls in the rs-sensor packs.
- Registration between dates and sensors (rs-stack).
- Reference quality: relabel a small random subset (rs-ref).
- The method's own failure modes in the rs-method pack.

## `diag.md`

```markdown
# Diagnosis — run NNN-slug (YYYY-MM-DD)

**Surprise:** expected ..., got ... (against run PPP).
**Checks done:** 1 (ok), 2 (found: ...), ...
**Evidence:** file, plot or command output for each finding.
**Cause:** confirmed | likely | unknown — one sentence.
**Affected runs:** ...
**Proposed next run:** ...
```

Numbers in it are copied from script output. "Likely" causes are labelled as such until a
targeted run confirms them.
