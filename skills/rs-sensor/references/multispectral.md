# Multispectral optical

Reflected sunlight in a few broad bands from visible to shortwave infrared: vegetation, water,
soil, built-up and burned surfaces. Needs daylight and clear sky.

## Products and levels

- **Top-of-atmosphere reflectance** (Sentinel-2 L1C, Landsat Level-1): not corrected for the
  atmosphere.
- **Surface reflectance** (Sentinel-2 L2A, Landsat Collection 2 Level-2): the default for
  quantitative work and time series.
- **Harmonised products** (HLS: Landsat and Sentinel-2 on one grid with adjusted bands) for dense
  series across sensors.
- Sentinel-2: 10, 20 and 60 m bands, about 5-day revisit with two satellites. Landsat 8/9: 30 m,
  16-day per satellite. Commercial constellations: metre-scale, fewer bands, their own calibration.
- Integer products carry scale factors and offsets that differ by collection and processing
  version; read them from the metadata.

## Preprocessing chain

1. Select the level; do not mix levels in one analysis.
2. Apply scale and offset to get reflectance. Sentinel-2 products from processing baseline 04.00
   (early 2022) include an additive offset that earlier ones do not.
3. Mask cloud, cloud shadow, cirrus and snow with the product's mask or a dedicated detector;
   dilate the cloud mask by a few pixels.
4. Resample bands to the project grid (rs-stack); state how 20 m bands were brought to 10 m.
5. Optional: BRDF normalisation and topographic illumination correction for series and steep terrain.
6. Composite or build the time series; compute indices from reflectance, not from integers.

## Pitfalls

- Mixing L1C and L2A, or collections and baselines with different offsets → check a stable target
  across the change date.
- Residual cloud, haze and shadow → they dominate outliers in a series; inspect, and use a
  stricter mask rather than trusting one flag.
- Different sensors compared as if identical → bandpasses differ (NDVI from Landsat and
  Sentinel-2 are not equal); harmonise or model the sensor.
- Sun angle and view angle changing over seasons and across the swath → apparent change without
  surface change.
- Terrain shadow read as water or burned area → use a slope and illumination mask.
- Overlapping Sentinel-2 tiles and orbits give duplicate observations of one day → deduplicate.
- Landsat 7 scan-line gaps after 2003; Landsat 5 and 7 orbit drift late in life.
- Index saturation in dense vegetation (NDVI) → use an index suited to the range.
- Composites hide which date each pixel came from → keep a date or count layer.

## Quality flags

Sentinel-2 scene classification layer and cloud probability; Landsat `QA_PIXEL` bits and
radiometric saturation band; view and sun angles; aerosol quality.

## Typical metrics

Task metrics (rs-valid). For reflectance products themselves: agreement with ground radiometer
networks, expressed as accuracy, precision and uncertainty per band.

## Key references

- Drusch, M. et al. (2012). Sentinel-2: ESA's optical high-resolution mission for GMES
  operational services. *Remote Sensing of Environment* 120, 25–36.
- Wulder, M. A. et al. (2019). Current status of Landsat program, science, and applications.
  *Remote Sensing of Environment* 225, 127–147.
- Zhu, Z. & Woodcock, C. E. (2012). Object-based cloud and cloud shadow detection in Landsat
  imagery. *Remote Sensing of Environment* 118, 83–94.
- Main-Knorn, M. et al. (2017). Sen2Cor for Sentinel-2. *Proc. SPIE* 10427.
- Claverie, M. et al. (2018). The Harmonized Landsat and Sentinel-2 surface reflectance data set.
  *Remote Sensing of Environment* 219, 145–161.
