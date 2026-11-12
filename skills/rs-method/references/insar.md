# InSAR

Phase differences between SAR acquisitions: surface deformation along the line of sight
(subsidence, landslides, earthquakes, volcanoes, infrastructure), coherence change, elevation.
Usually `task: deformation` and `has_learning: false`.

## When to use

- Deformation of millimetres to decimetres over areas that stay coherent: cities, rock, arid
  land. Vegetation and snow decorrelate, more at short wavelengths.
- Method families: single interferogram pairs (events); stacking; persistent scatterers (point
  targets, full resolution); small baseline subsets (distributed targets, multilooked); combined
  persistent and distributed scatterer methods.

## Baselines

- Public processed products for the area, when they exist, as a cross-check.
- A simple stack (average) of short-baseline unwrapped interferograms.
- The time-series result without atmospheric correction, to show what the correction does.

## Processing chain

Coregister SLCs (burst-mode data needs very high azimuth accuracy) → form interferograms →
remove flat-earth and topographic phase with a DEM → multilook and filter → unwrap → choose a
reference point → correct troposphere (weather model or empirical) and, at long wavelengths,
ionosphere → invert the network to a time series → geocode → combine ascending and descending
tracks for vertical and east–west components.

## Parameters worth sweeping

1. Interferogram network: temporal and perpendicular baseline limits, redundancy.
2. Coherence threshold and masking.
3. Multilook factors and filter strength.
4. Reference point or area.
5. Atmospheric correction: none, weather model, phase–elevation fit.
6. Unwrapping method and error correction.

## Failure modes

- Unwrapping errors: jumps of whole phase cycles (half a wavelength of range) → check phase
  closure of interferogram triplets and mask low coherence.
- Tropospheric delay correlated with topography or weather fronts read as deformation → correct
  it, and be wary of signals that follow elevation.
- Reference point inside a deforming area → the whole field is biased.
- Line-of-sight motion reported as vertical → state the geometry; decompose only with two tracks.
  North–south motion is nearly invisible to polar orbiters.
- Decorrelation over vegetation, water, snow and fast change → gaps and noise; do not
  interpolate across them silently.
- Networks made only of short-interval multilooked interferograms can carry a systematic phase
  bias that accumulates into false velocity → include longer intervals or use a bias-aware method.
- DEM errors appear as phase proportional to perpendicular baseline.
- Deformation faster than the phase gradient limit between acquisitions aliases.

## Evaluation specifics

- GNSS displacement projected into the line of sight: RMSE of velocity and of time series.
- Agreement between overlapping tracks and between ascending and descending results.
- Noise level over areas known to be stable; residuals and closure statistics.
- Report the reference point, the number of interferograms and the coherent fraction of the area.

## Key references

- Hanssen, R. F. (2001). *Radar Interferometry: Data Interpretation and Error Analysis*. Kluwer.
- Ferretti, A. et al. (2001). Permanent scatterers in SAR interferometry. *IEEE Transactions on
  Geoscience and Remote Sensing* 39, 8–20.
- Berardino, P. et al. (2002). A new algorithm for surface deformation monitoring based on small
  baseline differential SAR interferograms. *IEEE Transactions on Geoscience and Remote Sensing*
  40, 2375–2383.
- Chen, C. W. & Zebker, H. A. (2002). Phase unwrapping for large SAR interferograms: statistical
  segmentation and generalized network models. *IEEE Transactions on Geoscience and Remote
  Sensing* 40, 1709–1719.
- Yunjun, Z. et al. (2019). Small baseline InSAR time series analysis: unwrapping error
  correction and noise reduction. *Computers & Geosciences* 133, 104331.
- Ansari, H. et al. (2021). Study of systematic bias in measuring surface deformation with SAR
  interferometry. *IEEE Transactions on Geoscience and Remote Sensing* 59, 1285–1301.
