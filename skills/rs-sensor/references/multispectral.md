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
2. Apply scale and offset to get reflectance, read from each product's metadata.
   - Sentinel-2: from processing baseline 04.00 (in operation since 2022-01-25) the integer
     values carry an offset of −1000 (`BOA_ADD_OFFSET` / `RADIO_ADD_OFFSET`), so
     `reflectance = (DN − 1000) / 10000`; older baselines have no offset. Decide per product from
     its baseline or the offset tag in its metadata, never from the sensing date: reprocessed
     archive scenes (Collection-1, baseline 05.00) carry the offset too, and old and reprocessed
     versions of one scene can coexist. Two L2A scenes of different baselines differ by a
     constant unless the offset is applied.
   - Harmonised collections (Earth Engine `COPERNICUS/S2_SR_HARMONIZED`, and some other mirrors)
     have already shifted the newer scenes back. Do not apply the offset again.
   - Landsat Collection 2 Level-2 surface reflectance: `DN × 0.0000275 − 0.2`.
   Record the processing baseline of every scene in the manifest, not only the level.
3. Mask cloud, cloud shadow, cirrus and snow with the product's mask or a dedicated detector;
   dilate the cloud mask by a few pixels.
4. Resample bands to the project grid (rs-stack); state how 20 m bands were brought to 10 m.
5. Optional: BRDF normalisation and topographic illumination correction for series and steep terrain.
6. Composite or build the time series; compute indices from reflectance, not from integers.

## Pitfalls

- Mixing L1C and L2A, or collections and baselines with different offsets → check a stable target
  across the change date.
- Scaling before masking: DN 0 is nodata in Sentinel-2 and Landsat Collection 2 products, and
  becomes −0.1 or −0.2 "reflectance" once scale and offset are applied → mask nodata first.
- Band numbers are not portable: NIR is B5 on Landsat 8/9 but B4 on Landsat 4–7; Sentinel-2 has a
  broad 10 m NIR (B8) and a narrow 20 m one (B8A) → index code reused across sensors silently
  computes another index; select bands by wavelength name, not by number.
- Correcting the Sentinel-2 offset twice on an already harmonised collection → the error is
  inverted, not removed. Find out which kind of collection the data came from before correcting.
- Masking after computing an index or a composite → mask reflectance first, and report the share
  of valid pixels per scene; drop scenes that are mostly masked.
- Residual cloud, haze and shadow → they dominate outliers in a series; inspect, and use a
  stricter mask rather than trusting one flag.
- Different sensors compared as if identical → bandpasses differ (NDVI from Landsat and
  Sentinel-2 are not equal); harmonise or model the sensor.
- Sun angle and view angle changing over seasons and across the swath → apparent change without
  surface change.
- Terrain shadow read as water or burned area → use a slope and illumination mask.
- Overlapping Sentinel-2 tiles and orbits give duplicate observations of one day → deduplicate.
- Landsat 7 scan-line gaps after 2003; Landsat 5 and 7 orbit drift late in life → check the
  acquisition time, and mask gaps rather than filling them silently.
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
  doi:10.1016/j.rse.2011.11.026
- Wulder, M. A. et al. (2019). Current status of Landsat program, science, and applications.
  *Remote Sensing of Environment* 225, 127–147.
  doi:10.1016/j.rse.2019.02.015
- Zhu, Z. & Woodcock, C. E. (2012). Object-based cloud and cloud shadow detection in Landsat
  imagery. *Remote Sensing of Environment* 118, 83–94.
  doi:10.1016/j.rse.2011.10.028
- Main-Knorn, M. et al. (2017). Sen2Cor for Sentinel-2. *Proc. SPIE* 10427.
  doi:10.1117/12.2278218
- Claverie, M. et al. (2018). The Harmonized Landsat and Sentinel-2 surface reflectance data set.
  *Remote Sensing of Environment* 219, 145–161.
  doi:10.1016/j.rse.2018.09.002

## Provider documentation

- <https://sentiwiki.copernicus.eu/web/s2-products>
- <https://sentiwiki.copernicus.eu/web/s2-processing>
- <https://www.usgs.gov/landsat-missions/landsat-collection-2-level-2-science-products>
- <https://hls.gsfc.nasa.gov/>
- <https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED>

Links resolved on 2026-11-12. Read these for current product versions, flags and scale factors.

## Review status

Reviewed 2026-11-12. References checked against CrossRef with `rs_cite.py`. Confirmed against
provider pages: the Sentinel-2 baseline 04.00 shift, its presence in the reprocessed archive
(Collection-1) and the formula (ESA Sentinel-2 Annual Performance Report 2025, SentiWiki), the
harmonised collection (Earth Engine catalogue), and the Landsat Collection 2 surface reflectance scale and offset (USGS). Everything
else is general knowledge: confirm values in the product's own documentation before relying on
them.
