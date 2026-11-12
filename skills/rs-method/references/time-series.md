# Time series

Using the temporal profile of each pixel or object: phenology, crop type, trends, disturbance
and recovery, gap filling.

## When to use

- The classes or processes differ in how they change over time rather than on one date.
- Dense, consistent observations exist (`temporal: series`). For two dates, see `change-detection`.

Method families: temporal features (percentiles, seasonal composites, harmonic coefficients) with
a classical classifier; smoothing and phenology metrics; break and trend detection (BFAST, CCDC,
LandTrendr); sequence networks (temporal convolution, recurrent, attention).

## Baselines

- The single best date, or a seasonal composite, with the same classifier.
- Temporal statistics with a random forest.
- For forecasting and gap filling: persistence, climatology, linear interpolation.

## Parameters worth sweeping

1. The temporal window and its length; which part of the season is needed.
2. Temporal resolution and compositing period.
3. Gap handling: none (irregular input), linear interpolation, harmonic fit, smoothing strength.
4. Feature type: raw sequence, statistics, harmonic terms and their number.
5. Break-detection thresholds and minimum segment length.
6. For sequence networks: sequence length, model size, and whether dates are encoded.

## Failure modes

- Residual cloud, shadow, snow and haze produce spikes → false breaks and noisy features; mask
  harder and use robust fitting.
- Observation density differs between regions, years and orbits → the model learns the sampling
  pattern; check performance against the number of valid observations.
- Training and testing on the same year → phenology shifts between years are untested; a claim
  of transfer needs a held-out year.
- Splitting observations or sub-sequences of one pixel across training and validation → leakage;
  split by location.
- Gap filling or smoothing with observations from after the date of interest, in a method
  claimed to work in near-real time → restrict every step to observations available at that date.
- Mixing sensors without harmonisation, or a processing-version change inside the series → steps
  read as change.
- Day-of-year features across hemispheres, latitudes or elevations without alignment → align by
  phenology or growing-degree days, or model the shift.
- Strong smoothing hides abrupt events; break detectors miss gradual change → choose the method for
  the kind of change claimed, and test on both kinds.

## Evaluation specifics

- Spatially blocked split; add a temporal hold-out when the claim involves other years.
- Break detection: spatial accuracy and temporal accuracy (detection within a stated tolerance),
  and detection delay for monitoring.
- Early classification: accuracy as a function of how much of the season has been seen.
- Report results against observation density.

## Key references

- Zhu, Z. & Woodcock, C. E. (2014). Continuous change detection and classification of land cover
  using all available Landsat data. *Remote Sensing of Environment* 144, 152–171.
  doi:10.1016/j.rse.2014.01.011
- Verbesselt, J. et al. (2010). Detecting trend and seasonal changes in satellite image time
  series. *Remote Sensing of Environment* 114, 106–115.
  doi:10.1016/j.rse.2009.08.014
- Kennedy, R. E. et al. (2010). Detecting trends in forest disturbance and recovery using yearly
  Landsat time series: 1. LandTrendr. *Remote Sensing of Environment* 114, 2897–2910.
  doi:10.1016/j.rse.2010.07.008
- Gómez, C. et al. (2016). Optical remotely sensed time series data for land cover
  classification: a review. *ISPRS Journal of Photogrammetry and Remote Sensing* 116, 55–72.
  doi:10.1016/j.isprsjprs.2016.03.008
- Pelletier, C. et al. (2019). Temporal convolutional neural network for the classification of
  satellite image time series. *Remote Sensing* 11, 523.
  doi:10.3390/rs11050523

## Review status

Reviewed 2026-11-12. References checked against CrossRef with `rs_cite.py`. No statement in the
sections above was checked against the methods' papers or library documentation: it is general
knowledge, so confirm defaults and model details there before relying on them.
