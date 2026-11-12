# Physical and semi-empirical models

Retrieval of a physical quantity (leaf area index, chlorophyll, soil moisture, biomass, water
constituents, gas columns) by inverting a model of how the signal is formed.

## When to use

- The physics is understood and in situ data is too scarce to train on alone.
- Results must transfer across sites and seasons, or be explained physically.
- Hybrid use: train a fast statistical model on simulations from the physical model.

Model families: canopy radiative transfer (PROSAIL), surface and vegetation scattering for SAR
(water cloud model, surface scattering models), microwave emission (tau–omega), bio-optical
models for water, atmospheric radiative transfer codes.

## Baselines

- An empirical regression between an index or band and the in situ variable.
- An existing operational product of the same variable.
- The physical model with default parameters, before any site calibration.

## Parameters worth sweeping

1. Inversion method: look-up table, numerical optimisation, hybrid regression on simulations.
2. Parameter ranges and distributions used to build the look-up table (the prior).
3. Noise added to simulated signals, and the cost function.
4. Number of best solutions averaged in a look-up table inversion.
5. Which bands or channels enter the inversion.
6. For semi-empirical models: which coefficients are calibrated and which are fixed.

## Failure modes

- Ill-posed inversion: different parameter combinations give the same signal → constrain with
  priors, more bands or angles, or report the ambiguity as uncertainty.
- The model's assumptions do not hold: turbid-medium canopy models on row crops or open forest;
  bare-soil scattering models under vegetation → state the validity range and mask or
  flag the cover types outside it.
- Simulations cleaner than reality → a hybrid model trained without realistic noise fails on
  real data.
- Errors in atmospheric correction or calibration propagate straight into the retrieval → propagate
  the input uncertainty, and test the sensitivity to it.
- Coefficients calibrated and validated on the same sites and dates → no evidence of transfer;
  calibrate on some sites or years, validate on others.
- Definitions differ: effective against true leaf area index, green against total, volumetric
  against gravimetric soil moisture, depth sensed against depth measured → write the definition used
  and convert the reference data to it.
- Sensor spectral response not applied when simulating bands → convolve the simulated
  spectra with the sensor's response functions.
- Saturation: the signal stops responding at high biomass or leaf area → report the range in which
  the retrieval is valid and flag values beyond it.

## Evaluation specifics

- Independent in situ sites and dates; RMSE, bias, relative RMSE and R², and residuals against
  the retrieved value and conditions.
- Compare with the empirical baseline and the operational product on the same samples.
- Report the retrieval uncertainty from the inversion, not only agreement with reference.
- State the support mismatch between plot measurements and pixels.

## Key references

- Jacquemoud, S. et al. (2009). PROSPECT + SAIL models: a review of use for vegetation
  characterization. *Remote Sensing of Environment* 113, S56–S66.
  doi:10.1016/j.rse.2008.01.026
- Verrelst, J. et al. (2015). Optical remote sensing and the retrieval of terrestrial vegetation
  bio-geophysical properties — a review. *ISPRS Journal of Photogrammetry and Remote Sensing*
  108, 273–290.
  doi:10.1016/j.isprsjprs.2015.05.005
- Attema, E. P. W. & Ulaby, F. T. (1978). Vegetation modeled as a water cloud. *Radio Science*
  13, 357–364.
  doi:10.1029/rs013i002p00357
- Rodgers, C. D. (2000). *Inverse Methods for Atmospheric Sounding: Theory and Practice*. World
  Scientific.
  doi:10.1142/3171
- Vermote, E. F. et al. (1997). Second simulation of the satellite signal in the solar spectrum,
  6S: an overview. *IEEE Transactions on Geoscience and Remote Sensing* 35, 675–686.
  doi:10.1109/36.581987

## Review status

Reviewed 2026-11-12. References checked against CrossRef with `rs_cite.py`. No statement in the
sections above was checked against the methods' papers or library documentation: it is general
knowledge, so confirm defaults and model details there before relying on them.
