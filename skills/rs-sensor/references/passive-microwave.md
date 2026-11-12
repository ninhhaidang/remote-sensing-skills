# Passive microwave

Natural microwave emission measured as brightness temperature: soil moisture, sea ice, snow,
ocean wind and salinity, precipitation. Coarse (tens of kilometres) but frequent and nearly
all-weather.

## Products and levels

- **L-band radiometers** (SMAP, SMOS): surface soil moisture, sea surface salinity; native
  footprints of about 40 km.
- **Multi-frequency imagers** (AMSR2, SSM/I and SSMIS, GMI): sea ice concentration, snow water
  equivalent, precipitation, vegetation optical depth; resolution depends on frequency.
- Level 1: brightness temperature. Level 2/3: geophysical retrievals on swath or grid.
  Level 4: model-assimilated products.
- Enhanced and downscaled products are posted on finer grids than the measurement resolves.

## Preprocessing chain

1. Choose level and version; keep morning and evening overpasses separate.
2. Apply retrieval quality flags and surface-condition flags.
3. Keep the provider's grid, or aggregate finer data to it; do not interpolate it to image scale.
4. Match to in situ data in time (overpass hour) and by depth and footprint.
5. For series: remove the seasonal cycle when analysing anomalies; check for version changes.

## Pitfalls

- Grid spacing is not resolution → a 9 km grid can carry a 30–40 km measurement.
- A point station against a footprint of hundreds of square kilometres → representativeness
  error; use dense networks or upscaling, and unbiased metrics.
- Retrievals fail or degrade under dense vegetation, frozen ground, snow, open water inside the
  footprint, mountains, and near coasts → mask them.
- Radio-frequency interference, strongest at L-band in some regions → use the flags.
- L-band senses the top few centimetres of soil; root-zone moisture is a model product → compare
  with in situ sensors at matching depth, and name model products as such.
- Morning and evening overpasses differ (temperature gradients, dew) → do not mix without checking.
  Separate them by local time, not by orbit direction: the 6 am pass is descending for SMAP and
  ascending for SMOS.
- Downscaled soil moisture inherits patterns from its auxiliary data (optical, radar, model), which
  may be the very predictors under study → use the native-resolution product when those predictors
  are part of the analysis.
- Sensor transitions and algorithm versions create steps in long records → use a consistent
  reprocessed record, or test for a break at each transition.

## Quality flags

Retrieval quality flag; radio-frequency interference flag; freeze/thaw state; vegetation water
content; open-water fraction; surface temperature source.

## Typical metrics

Unbiased RMSE, bias, correlation and anomaly correlation against in situ networks; triple
collocation when no reference is clearly better. Mission requirements are stated in unbiased
RMSE, so report it.

## Key references

- Entekhabi, D. et al. (2010). The Soil Moisture Active Passive (SMAP) mission. *Proceedings of
  the IEEE* 98, 704–716.
  doi:10.1109/jproc.2010.2043918
- Kerr, Y. H. et al. (2010). The SMOS mission: new tool for monitoring key elements of the global
  water cycle. *Proceedings of the IEEE* 98, 666–687.
  doi:10.1109/jproc.2010.2043032
- Gruber, A. et al. (2020). Validation practices for satellite soil moisture retrievals: what are
  (the) errors? *Remote Sensing of Environment* 244, 111806.
  doi:10.1016/j.rse.2020.111806
- Imaoka, K. et al. (2010). Global Change Observation Mission (GCOM) for monitoring carbon,
  water cycles, and climate change. *Proceedings of the IEEE* 98, 717–734.
  doi:10.1109/jproc.2009.2036869

## Provider documentation

- <https://smap.jpl.nasa.gov/>
- <https://nsidc.org/data/smap>
- <https://earth.esa.int/eogateway/missions/smos>

Links resolved on 2026-11-12. Read these for current product versions, flags and scale factors.

## Review status

Reviewed 2026-11-12. References checked against CrossRef with `rs_cite.py`. Only some statements were checked against
provider or published sources. Confirmed against NASA sources (JPL, NSIDC): the SMAP and SMOS morning and evening pass directions. Everything else is general knowledge:
confirm values in the product's own documentation before relying on them.
