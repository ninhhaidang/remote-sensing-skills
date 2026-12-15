---
name: rs-valid
description: Knowledge on validation in remote sensing — keeping calibration, validation and test data independent under spatial and temporal autocorrelation, choosing metrics per task, and map accuracy assessment with area estimation (rs_accuracy.py). Use when designing a split, choosing or reporting metrics (also for the one test-set evaluation; opening it is rs-lock), or assessing the accuracy of a map product. For comparing runs and the noise floor, use rs-track.
compatibility: Needs a project created by rs-setup (.rs/) and Python 3.8+; scripts use the standard library only.
metadata:
  version: "1.3"
  last-reviewed: "2026-12-15"
---

# rs-valid: independent validation, metrics, map accuracy

Three separate questions; do not let one answer stand in for another.

| Question | Data | Where |
|---|---|---|
| Which configuration is better? | validation split | every run's `metrics.json` |
| How good is the final model on unseen data? | test split, once | `test_metrics.json` of one run |
| How accurate is the map, and what are the areas? | probability sample of the mapped region | `docs/accuracy.md` |

## Split design

Nearby pixels are correlated, so a random pixel or patch split puts near-copies of training data in
validation and inflates every number. The same holds in time for a series.

1. **Pick the unit**: spatial block, scene, tile, site, field polygon, or year. All samples of a
   unit go to one part.
2. **Size the blocks** larger than the autocorrelation range of the target and at least as large
   as the model's receptive field or patch. When unsure, use whole scenes or administrative units.
3. **Leave a buffer** between train and validation blocks when patches or context windows could
   overlap a boundary.
4. **Stratify the units** so each part contains every class and the range of conditions
   (land cover, terrain, season). Check class counts per part and put them in the data card.
5. **Match the claim.** "Works in other regions" needs a held-out region; "works in other years"
   needs a held-out year. A random split supports neither claim.
6. **Fit nothing on validation or test**: normalisation statistics, class weights, thresholds,
   feature selection and early stopping all use training data (early stopping and model selection
   may use validation, never test).
7. `data_mode: public-benchmark`: keep the official split; if it is a random split, say so as a
   limitation rather than changing it.

With little data, use blocked (grouped) cross-validation: the folds are groups of units, and
`metrics.json` reports the mean over folds.

## Metrics

Choose one primary metric in the protocol; report the rest as secondary.

| Task | Usual primary | Also report | Avoid as the only number |
|---|---|---|---|
| classification, segmentation | mIoU or macro-F1 | per-class IoU/F1, precision and recall, confusion matrix | overall accuracy when classes are imbalanced; kappa |
| change | F1 or IoU of the change class | precision and recall separately | overall accuracy |
| detection | mAP at a stated IoU | precision, recall, count error | accuracy |
| regression, retrieval | RMSE | bias, MAE, R², ubRMSE; residuals against conditions | R² alone |
| deformation | RMSE against GNSS in line of sight | bias, consistency between tracks | visual agreement |
| restoration | PSNR or SAM | SSIM, ERGAS, downstream-task score | visual quality |

- Micro and macro averages differ a lot under imbalance; name which one is used.
- Compute metrics over the whole validation set (one confusion matrix), not as a mean of
  per-patch scores, unless the protocol says otherwise.
- Exclude nodata and unlabelled pixels explicitly; say how.
- Screening by quality flags or masks changes the population being evaluated: if the difficult
  cases (thin cloud, shadow edges, steep slopes, low-quality retrievals) are filtered out,
  accuracy is overstated for the map as delivered. Report how much was removed, and metrics per
  quality class or condition when the product will be used there.
- Report the share of valid observations behind each result (per scene, per period).
- Uncertainty for run comparisons is the noise floor from repeats or seeds (rs-track).

## Test set

Opened once, for the final configuration: only the user decides, and after their yes the agent
opens it with rs-lock. Then one evaluation writing `test_metrics.json` (rs-exp, run contract). Choosing between runs after seeing test numbers turns the test set into a
validation set; `rs_check.py` flags test metrics found anywhere else as leakage.

## Map accuracy and area

Required when `goal` is `application` or `data-product`; the result is `docs/accuracy.md`.
Model validation metrics are not map accuracy: the map covers areas and conditions the split never
sampled. Follow [references/map-accuracy.md](references/map-accuracy.md) and compute the numbers with

```
python .rs/bin/rs_accuracy.py data/ref/accuracy_samples.csv --unit ha
```

Paste its tables into `docs/accuracy.md` unchanged, under a description of the sampling and
response design.
