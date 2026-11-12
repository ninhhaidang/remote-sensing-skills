# Atmospheric composition

Trace gases and aerosols retrieved from reflected sunlight or thermal emission: NO2, SO2, CO,
CH4, CO2, ozone, formaldehyde, aerosol optical depth. Used for air quality and emissions.

## Products and levels

- **UV–visible–SWIR spectrometers**: TROPOMI on Sentinel-5P (kilometre-scale, daily), OMI
  (longer record, coarser), geostationary sounders over Asia, North America and Europe (hourly).
- **Aerosol optical depth (AOD)** from imagers: MODIS and VIIRS (several algorithms, 1–10 km),
  geostationary imagers.
- **Greenhouse gases**: OCO-2/3 and GOSAT column CO2 and CH4 (sparse soundings).
- **Infrared sounders** (IASI, AIRS, CrIS): profiles and columns, day and night.
- Level 2: per-sounding columns on the swath, with quality value, averaging kernel and a priori.
  Level 3: gridded averages.

## Preprocessing chain

1. Choose the product version; note the processor version of every file.
2. Filter soundings with the recommended quality threshold for that product and use.
3. Grid level-2 soundings to the project grid with area weighting (oversampling for long averages).
4. Average in time, weighting by the number of valid soundings; keep the count layer.
5. When comparing with models or profiles, apply the averaging kernel.
6. Converting a column to a surface concentration needs a model or auxiliary data; treat it as a
   separate, validated step.

## Pitfalls

- A column is not a surface concentration, and AOD is not particulate mass → state which
  quantity is analysed.
- Clear-sky sampling: cloudy and snow-covered scenes are filtered out → seasonal and regional
  sampling bias; winter and monsoon months may be nearly empty.
- One overpass time (early afternoon for polar orbiters) does not represent the daily mean.
- Retrievals depend on a priori profiles, surface albedo and cloud assumptions → biases over
  bright surfaces, snow, coasts and high aerosol loads.
- Processor upgrades change values → reprocessed, consistent records for trends, or a break check.
- Pixel size varies across the swath and changed during some missions.
- Averaging level-3 products without sounding counts over-weights sparse periods.
- Wind moves plumes: a column over a source reflects emissions and meteorology together.

## Quality flags

Per-sounding quality value; cloud fraction; air mass factor; surface albedo; snow and ice flag;
solar zenith angle; retrieval uncertainty.

## Typical metrics

Bias, RMSE and correlation against ground-based remote sensing networks (sun photometers for
AOD, column spectrometers for gases); for AOD, the fraction within the expected error envelope.

## Key references

- Veefkind, J. P. et al. (2012). TROPOMI on the ESA Sentinel-5 Precursor. *Remote Sensing of
  Environment* 120, 70–83.
- Eskes, H. J. & Boersma, K. F. (2003). Averaging kernels for DOAS total-column satellite
  retrievals. *Atmospheric Chemistry and Physics* 3, 1285–1291.
- Levy, R. C. et al. (2013). The Collection 6 MODIS aerosol products over land and ocean.
  *Atmospheric Measurement Techniques* 6, 2989–3034.
- Lyapustin, A. et al. (2018). MODIS Collection 6 MAIAC algorithm. *Atmospheric Measurement
  Techniques* 11, 5741–5765.
- Crisp, D. et al. (2017). The on-orbit performance of the Orbiting Carbon Observatory-2 (OCO-2)
  instrument and its radiometrically calibrated products. *Atmospheric Measurement Techniques*
  10, 59–81.
