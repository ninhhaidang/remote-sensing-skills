# Thermal infrared

Emitted radiation at 8–14 µm: land and sea surface temperature, urban heat, evapotranspiration,
volcanic and geothermal activity. Active fire is detected mainly in the mid-wave infrared
(3.7–4 µm), with the 8–14 µm bands as background.

## Products and levels

- **Brightness temperature** at the top of the atmosphere: not surface temperature.
- **Land surface temperature (LST)** products: Landsat Collection 2 Level-2 surface temperature
  (thermal sensor at about 100 m, delivered on the 30 m grid), ECOSTRESS (about 70 m, varying
  overpass time), ASTER (90 m), MODIS and VIIRS (about 1 km, daily, day and night), Sentinel-3
  SLSTR (1 km), geostationary sensors (kilometres, sub-hourly).
- Retrieval families: single-channel (needs atmospheric profile and emissivity), split-window
  (two thermal bands), temperature–emissivity separation (several bands).

## Preprocessing chain

1. Prefer a provider LST product; apply its scale and offset to get kelvin (Landsat Collection 2
   Level-2 surface temperature: `DN × 0.00341802 + 149.0`).
2. Mask cloud and cloud-adjacent pixels generously; thin cloud biases LST cold.
3. Apply the product's quality and uncertainty layers.
4. If retrieving from radiance: calibrate → atmospheric correction → emissivity (from land cover,
   NDVI, or an emissivity database) → invert.
5. Resample to the project grid following rs-stack (average only when going coarser); do not
   present the delivered grid spacing, or a finer project grid, as the resolution.
6. For comparison across dates, record overpass time and weather.

## Pitfalls

- LST is skin temperature, not air temperature → state which is meant; relate them only with a
  model.
- Overpass time matters: mid-morning Landsat against early-afternoon MODIS Aqua against variable
  ECOSTRESS → compare like with like.
- Emissivity errors over bare soil, rock and urban materials → kelvin-scale bias.
- Undetected cirrus and cloud edges → cold outliers.
- Comparing dates without accounting for weather (wind, antecedent rain, air temperature) →
  apparent "change" is meteorology; normalise or compare spatial anomalies within a scene.
- Native resolution coarser than optical bands: sharpened products are model output, not measurement
  → validate at the native resolution.
- View angle and shadow effects over cities and rough terrain (thermal anisotropy) → compare scenes
  of similar view angle and sun position.
- Landsat 8 thermal band 11 is affected by stray light; band 10 is the one normally used → prefer
  band 10 or the provider's surface temperature product.
- Gaps in provider LST where auxiliary emissivity data is missing → keep them as nodata; do not
  interpolate across them silently.

## Quality flags

Cloud and cloud-distance layers; LST uncertainty or quality band; emissivity and its uncertainty;
view zenith angle; atmospheric transmittance.

## Typical metrics

RMSE, bias and unbiased RMSE against in situ radiometer stations or buoys; consistency between
sensors at matched time and view angle.

## Key references

- Li, Z.-L. et al. (2013). Satellite-derived land surface temperature: current status and
  perspectives. *Remote Sensing of Environment* 131, 14–37.
  doi:10.1016/j.rse.2012.12.008
- Wan, Z. & Dozier, J. (1996). A generalized split-window algorithm for retrieving land-surface
  temperature from space. *IEEE Transactions on Geoscience and Remote Sensing* 34, 892–905.
  doi:10.1109/36.508406
- Jiménez-Muñoz, J. C. & Sobrino, J. A. (2003). A generalized single-channel method for
  retrieving land surface temperature from remote sensing data. *Journal of Geophysical Research*
  108, 4688.
  doi:10.1029/2003jd003480
- Gillespie, A. et al. (1998). A temperature and emissivity separation algorithm for Advanced
  Spaceborne Thermal Emission and Reflection Radiometer (ASTER) images. *IEEE Transactions on
  Geoscience and Remote Sensing* 36, 1113–1126.
  doi:10.1109/36.700995
- Fisher, J. B. et al. (2020). ECOSTRESS: NASA's next generation mission to measure
  evapotranspiration from the International Space Station. *Water Resources Research* 56,
  e2019WR026058.
  doi:10.1029/2019wr026058

## Provider documentation

- <https://www.usgs.gov/landsat-missions/landsat-collection-2-level-2-science-products>
- <https://ecostress.jpl.nasa.gov/>
- <https://lpdaac.usgs.gov/>

Links resolved on 2026-11-12. Read these for current product versions, flags and scale factors.

## Review status

Reviewed 2026-11-12. References checked against CrossRef with `rs_cite.py`. Confirmed against
provider pages: the Landsat Collection 2 surface temperature scale and offset (USGS). Everything
else is general knowledge: confirm values in the product's own documentation before relying on
them.
