---
name: rs-ref
description: Knowledge on reference data for remote sensing — field measurements, labels made by image interpretation, existing maps used as reference, matching reference to imagery in space and time, sampling design and label uncertainty. Use when collecting, labelling, importing, cleaning or judging reference data or training labels.
user-invocable: false
metadata:
  version: "1.1"
  last-reviewed: "2026-11-12"
---

# rs-ref: reference data

Reference data is the weakest link more often than the model. It lives in `data/ref/`, each source
is an item in `data/manifest.json`, and its origin and limits are written in `docs/data-card.md`.

## Sources and what to check

| Source | Check before using |
|---|---|
| Field measurements | GNSS accuracy against pixel size; date against image date; plot size against pixel footprint; measurement protocol and units; who measured |
| Interpreted labels (drawn on imagery) | the image and date interpreted; class definitions with examples; interpreter agreement on a subset; whether the labelled image is also a model input |
| Existing maps (land cover, cadastre, inventories) | date; minimum mapping unit and resolution; class legend against yours; reported accuracy per class; licence |
| Benchmark labels | version; known label errors; how the official split was made |
| Model or crowd labels | treat as noisy: estimate the error rate on a checked subset before training on them |

## Matching reference to imagery

- **Space.** Positional error of the reference plus geolocation error of the image must be small
  against the pixel. In training data, drop or down-weight points near class boundaries (never
  in an accuracy sample: see below). For plots smaller than a
  pixel, or pixels larger than the plot, state the support mismatch; aggregate fine reference to
  the pixel grid rather than sampling a single point from it.
- **Time.** State the allowed gap between reference date and image date, and justify it by how
  fast the target changes (hours for soil moisture and floods, a season for crops, years for
  forest type). Remove training samples where change happened in between; re-interpret
  accuracy-sample units on imagery of the right date instead of removing them.
- **Definitions.** Write each class or variable definition once, in the data card. A class that
  interpreters cannot separate on the reference source cannot be validated; merge it.
- **CRS and datum.** Reproject vectors to the project CRS; check heights for vertical datum.

## Label quality

- Estimate label noise: relabel a random subset independently and report agreement per class.
- Polygon labels: pixels inside one polygon are not independent samples. Split by polygon or
  block (rs-valid), and erode polygon edges of training polygons when mixed pixels matter.
- An existing map used as training labels transfers its errors; a model can score well against
  the map and still be wrong. Validate against independent, better reference.
- Rare classes: collect them on purpose for training, but keep a probability sample for accuracy
  assessment.
- Keep the raw reference unchanged in `data/raw/`; cleaning is a script writing to `data/ref/`,
  with every exclusion rule in the data card.

## Two sampling purposes

| Purpose | Design | Notes |
|---|---|---|
| Training and calibration | purposive or stratified to cover classes and conditions | may be unbalanced; cannot be used to state map accuracy |
| Accuracy assessment of a map | probability sample, drawn after the map is final | stratified by map class; see rs-valid `references/map-accuracy.md` |

Never draw both from the same pool after the fact. Either draw the accuracy sample after the map
is final, stratified by map class, from units never used for training; or reserve a probability
sample before training and analyse it with estimators that fit that design (post-stratified),
which `rs_accuracy.py` does not implement.

Every unit drawn for an accuracy sample is kept. Dropping boundary, mixed or changed units breaks
the probability design and inflates accuracy; handle them in the labelling protocol (primary and
alternate label, interpreter confidence) and report how they were treated.

## Record in the data card

Source, collection dates, method, positional accuracy, class or variable definitions, counts per
class and per split part, the matching rules used, the estimated label noise, and exclusions.
