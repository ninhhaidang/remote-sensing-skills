# Atmospheric composition

Trace gases and aerosols retrieved from reflected sunlight or thermal emission: NO2, SO2, CO,
CH4, CO2, ozone, formaldehyde, aerosol optical depth. Used for air quality and emissions.

## Products and levels

- **UV–visible–SWIR spectrometers**: TROPOMI on Sentinel-5P (kilometre-scale, daily), OMI
  (longer record, coarser), geostationary sounders over Asia, North America and Europe (hourly).
- **Aerosol optical depth (AOD)** from imagers: MODIS and VIIRS (several algorithms, 1–10 km),
  geostationary imagers.
- **Greenhouse gases**: OCO-2/3 column CO2; GOSAT and GOSAT-2 column CO2 and CH4 (sparse
  soundings); TROPOMI column CH4 (imaging).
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
- One overpass time does not represent the daily mean, and overpass times differ between
  missions: early afternoon for TROPOMI, OMI, Aqua and OCO-2, mid-morning for IASI and GOME-2
  on MetOp → do not merge morning and afternoon records of a gas with a daily cycle (NO2).
- Units differ between products: TROPOMI columns are in mol/m², OMI and much of the literature
  in molecules/cm² (1 mol/m² = 6.022 × 10¹⁹ molecules/cm²); total, tropospheric and
  stratospheric columns are separate variables → convert before comparing, and name the column type.
- Small negative columns are valid noise around zero → removing them biases averages high over
  clean regions.
- Retrievals depend on a priori profiles, surface albedo and cloud assumptions → biases over
  bright surfaces, snow, coasts and high aerosol loads.
- Processor upgrades change values → reprocessed, consistent records for trends, or a break check.
- Pixel size varies across the swath and changed during some missions → weight by pixel area when
  gridding and check for a step at the change date.
- Averaging level-3 products without sounding counts over-weights sparse periods → weight by the
  number of valid soundings.
- Wind moves plumes: a column over a source reflects emissions and meteorology together → use wind
  data (rotation, divergence or a transport model) before attributing it to the source.

## Quality flags

Per-sounding quality value; cloud fraction; air mass factor; surface albedo; snow and ice flag;
solar zenith angle; retrieval uncertainty.

## Typical metrics

Bias, RMSE and correlation against ground-based remote sensing networks (sun photometers for
AOD, column spectrometers for gases); for AOD, the fraction within the expected error envelope.

## Key references

- Veefkind, J. P. et al. (2012). TROPOMI on the ESA Sentinel-5 Precursor: a GMES mission for
  global observations of the atmospheric composition for climate, air quality and ozone layer
  applications. *Remote Sensing of Environment* 120, 70–83.
  doi:10.1016/j.rse.2011.09.027
- Eskes, H. J. & Boersma, K. F. (2003). Averaging kernels for DOAS total-column satellite
  retrievals. *Atmospheric Chemistry and Physics* 3, 1285–1291.
  doi:10.5194/acp-3-1285-2003
- Levy, R. C. et al. (2013). The Collection 6 MODIS aerosol products over land and ocean.
  *Atmospheric Measurement Techniques* 6, 2989–3034.
  doi:10.5194/amt-6-2989-2013
- Lyapustin, A. et al. (2018). MODIS Collection 6 MAIAC algorithm. *Atmospheric Measurement
  Techniques* 11, 5741–5765.
  doi:10.5194/amt-11-5741-2018
- Crisp, D. et al. (2017). The on-orbit performance of the Orbiting Carbon Observatory-2 (OCO-2)
  instrument and its radiometrically calibrated products. *Atmospheric Measurement Techniques*
  10, 59–81.
  doi:10.5194/amt-10-59-2017

## Provider documentation

- <https://sentiwiki.copernicus.eu/web/s5p-products>
- <https://www.tropomi.eu/>
- <https://ocov2.jpl.nasa.gov/>

Links resolved on 2026-11-12. Read these for current product versions, flags and scale factors.

## Review status

Reviewed 2026-11-12. References checked against CrossRef with `rs_cite.py`. Only some statements were checked against
provider or published sources. Confirmed against NASA, ESA and EUMETSAT-derived sources: the overpass times of OCO-2, TROPOMI, IASI and GOME-2. Everything else is general knowledge:
confirm values in the product's own documentation before relying on them.
