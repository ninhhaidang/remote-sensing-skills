# Change detection

Finding where the surface changed between two dates (or a few): deforestation, urban growth,
flood, burn, damage. For dense series see `time-series`.

## When to use

- A defined before and after (`temporal: bi`), and a change that alters the signal more than
  season, illumination and noise do.

Method families: differencing and ratioing of bands or indices (log-ratio for SAR); change vector
analysis; statistical transforms (PCA, multivariate alteration detection); post-classification
comparison; siamese and transformer networks trained on labelled pairs.

## Baselines

- Difference or log-ratio of one index or band, with an automatic threshold.
- Post-classification comparison of two independently classified maps.
- "No change everywhere": shows what the metric gives for free under imbalance.

## Parameters worth sweeping

1. Date pair: same season and similar geometry (anniversary dates); composites against single
   images.
2. The change feature and the threshold.
3. Radiometric normalisation between dates.
4. Minimum mapping unit and post-filtering.
5. For networks: loss weighting for the rare change class, patch size, fusion stage.

## Failure modes

- Misregistration → false change along every edge; measure and correct it first (rs-stack).
- Phenology, sun angle, soil moisture, tide or water level differences read as change → match
  dates, normalise, or model the seasonal signal.
- Post-classification comparison multiplies the errors of two maps → change accuracy is far below
  either map's accuracy.
- Extreme imbalance (change is a few percent or less) → overall accuracy is meaningless and
  thresholds are unstable.
- Benchmarks cover one change type (mostly buildings) in a few cities → no evidence for other
  changes or regions.
- The same location at other dates, or neighbouring tiles of one scene pair, in training and
  test → leakage; split by location.
- SAR: speckle in single-look differences → use log-ratio with multilooking or filtering.
- Counting changed pixels as the changed area → biased by omission and commission; estimate area
  from a sample.

## Evaluation specifics

- F1 or IoU of the change class with precision and recall separately; never overall accuracy alone.
- For a change map: stratified sample with a change stratum and a buffer stratum around it, and
  error-adjusted area with confidence intervals (rs-valid, `references/map-accuracy.md`).
- Report by change type and by size of the changed patch when both vary.
- Reference labels need imagery of both dates at adequate resolution.

## Key references

- Singh, A. (1989). Digital change detection techniques using remotely-sensed data.
  *International Journal of Remote Sensing* 10, 989–1003.
  doi:10.1080/01431168908903939
- Lu, D. et al. (2004). Change detection techniques. *International Journal of Remote Sensing*
  25, 2365–2401.
  doi:10.1080/0143116031000139863
- Hussain, M. et al. (2013). Change detection from remotely sensed images: from pixel-based to
  object-based approaches. *ISPRS Journal of Photogrammetry and Remote Sensing* 80, 91–106.
  doi:10.1016/j.isprsjprs.2013.03.006
- Nielsen, A. A. (2007). The regularized iteratively reweighted MAD method for change detection
  in multi- and hyperspectral data. *IEEE Transactions on Image Processing* 16, 463–478.
  doi:10.1109/tip.2006.888195
- Daudt, R. C. et al. (2018). Fully convolutional siamese networks for change detection. *ICIP*.
  doi:10.1109/icip.2018.8451652
- Olofsson, P. et al. (2014). Good practices for estimating area and assessing accuracy of land
  change. *Remote Sensing of Environment* 148, 42–57.
  doi:10.1016/j.rse.2014.02.015

## Review status

Reviewed 2026-11-12. References checked against CrossRef with `rs_cite.py`. No statement in the
sections above was checked against the methods' papers or library documentation: it is general
knowledge, so confirm defaults and model details there before relying on them.
