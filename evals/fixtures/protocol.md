# Protocol — flood

## In short

We test whether adding Sentinel-1 SAR (VV, VH) to Sentinel-2 optical bands improves flood
segmentation with a U-Net in the Mekong delta, 2022–2023 flood seasons. The deciding metric is mIoU
on a spatially blocked validation split. Success is an mIoU gain of at least 0.02 over the
optical-only baseline, beyond the run-to-run noise.

## 1. Question

Does SAR improve flood segmentation over optical-only input, for the Mekong delta (An Giang and
Dong Thap provinces), flood seasons August–November 2022 and 2023, using Sentinel-2 L2A and
Sentinel-1 GRD (IW, VV/VH) acquired within 3 days of each other?

## 2. Hypotheses

**H2 (main): adding SAR VV/VH improves mIoU.**

- **Supports it:** mIoU gain ≥ 0.02 and beyond the noise floor.
- **Rejects it:** gain within the noise floor or below 0.02.
- **Anti-claim:** the gain comes from more input channels, not from radar. Ruled out by A2.

**H1 (secondary): tuning the learning rate around the baseline improves mIoU.**

- **Supports it:** some lr in 0.0001–0.01 beats B1 beyond the noise floor.
- **Rejects it:** every lr tried is within the noise floor or worse.
- **Anti-claim:** none beyond the noise floor.

## 3. Data and reference

Sentinel-2 L2A (B2, B3, B4, B8) and Sentinel-1 GRD σ0 in dB, both resampled to 10 m,
EPSG:32648. Reference: flood masks digitised from PlanetScope by two annotators (agreement checked
on 10% of tiles). Details go in `docs/data-card.md`.

## 4. Validation design

- Split: 10 km spatial blocks, assigned 70/15/15 to train / validation / test, stratified by
  province. A block is never split. Recorded in `data/split.json`.
- Test set: opened once, for the final configuration chosen on validation, after the user types
  `/rs-lock test`.
- Map accuracy assessment (if a map product is made): stratified random sample, Olofsson et al.
  (2014) area estimation.

## 5. Metrics

- Primary: mIoU on the validation split (higher is better).
- Secondary: F1 of the flood class.
- Noise: 3 repeats of B1 with different seeds; the noise floor is twice their standard deviation.
- Smallest effect that matters: 0.02 mIoU, the gap reported between optical and SAR-optical models
  in comparable studies. If the noise floor is larger, the plan is revised before tuning starts.

## 6. Plan

- **B1**: optical-only U-Net (ResNet-34 encoder), lr 0.001, 20 epochs. (main text)
- **H1**: learning rate tuned around the baseline, 0.0001–0.01, one value per run. (appendix)
- **H2**: B1 + SAR VV/VH. (main text)
- **A1**: B1 without data augmentation — how much does augmentation carry? (appendix)
- **A2**: optical with two duplicated optical channels instead of SAR — same channel count. (main text)

## 7. Compute and stopping rules

One GPU, about 40 minutes per run, budget 40 GPU-hours. A line of work stops after two results in a
row within the noise floor.
