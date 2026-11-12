# LiDAR

Laser ranging: 3-D structure of terrain, vegetation and buildings. Airborne and UAV scanning give
dense point clouds; spaceborne instruments give sparse footprints or photon tracks.

## Products and levels

- **Airborne / UAV / terrestrial point clouds** (LAS, LAZ): coordinates, intensity, return
  number, classification codes (ground, vegetation, building, noise, water), scan angle.
- **Derived rasters**: terrain model (DTM), surface model (DSM), canopy height model (CHM),
  height percentiles, cover and density metrics.
- **GEDI** (full-waveform, footprints of about 25 m, mid latitudes only): L2A relative height
  metrics, L2B cover and profile, L4A biomass.
- **ICESat-2** (photon counting, tracks): ATL03 photons, ATL08 land and vegetation heights, ATL06
  land ice heights.

## Preprocessing chain

Point clouds:

1. Check CRS, vertical datum, units and point density per tile.
2. Remove noise and outliers.
3. Classify ground (progressive morphological or cloth-simulation filters), or check the
   delivered classification.
4. Interpolate DTM and DSM; CHM = DSM − DTM, with pit filling.
5. Normalise heights to ground; compute metrics per grid cell or plot.

Spaceborne: filter by quality and sensitivity flags, beam type and time of day → reference
heights to the project's vertical datum → intersect with imagery or plots, allowing for
geolocation error.

## Pitfalls

- Ellipsoidal against orthometric heights, or different geoid models → metre-scale offsets.
- Point density and scan angle differing between surveys → metrics are not comparable; thin to
  a common density or use robust metrics.
- Leaf-on against leaf-off acquisitions change canopy penetration and height metrics → record the
  season and do not mix the two in one model.
- Ground classification fails under dense canopy and on steep slopes → canopy heights biased.
- Spaceborne footprints on slopes: terrain relief inside the footprint inflates height metrics →
  filter by slope or apply a slope correction.
- Footprint geolocation error of several metres to over ten metres → do not match to small plots
  or single pixels without aggregation.
- Weak beams and daytime acquisitions are noisier (ICESat-2); low-sensitivity shots miss ground
  under dense canopy (GEDI) → filter by beam type, sun elevation and sensitivity.
- Flight-line overlap doubles density locally; intensity is not calibrated across surveys →
  normalise density before computing metrics, and do not compare raw intensity.
- Rasterised products inherit the acquisition date; forests and cities change → record the
  acquisition date and compare it with the imagery date.

## Quality flags

LAS classification, withheld and overlap flags; GEDI quality, degrade and sensitivity flags;
ICESat-2 photon signal confidence, cloud and terrain flags.

## Typical metrics

RMSE, bias and R² of heights or biomass against field plots; vertical accuracy of DTMs against
survey points (RMSE, and robust measures for non-normal errors); point density and spacing.

## Key references

- Dubayah, R. et al. (2020). The Global Ecosystem Dynamics Investigation: high-resolution laser
  ranging of the Earth's forests and topography. *Science of Remote Sensing* 1, 100002.
  doi:10.1016/j.srs.2020.100002
- Markus, T. et al. (2017). The Ice, Cloud, and land Elevation Satellite-2 (ICESat-2): science
  requirements, concept, and implementation. *Remote Sensing of Environment* 190, 260–273.
  doi:10.1016/j.rse.2016.12.029
- Zhang, W. et al. (2016). An easy-to-use airborne LiDAR data filtering method based on cloth
  simulation. *Remote Sensing* 8, 501.
  doi:10.3390/rs8060501
- Wulder, M. A. et al. (2012). Lidar sampling for large-area forest characterization: a review.
  *Remote Sensing of Environment* 121, 196–209.
  doi:10.1016/j.rse.2012.02.001
- White, J. C. et al. (2013). A best practices guide for generating forest inventory attributes
  from airborne laser scanning data using an area-based approach. *The Forestry Chronicle* 89, 722–723.
  doi:10.5558/tfc2013-132

## Provider documentation

- <https://gedi.umd.edu/>

Links resolved on 2026-11-12. Read these for current product versions, flags and scale factors.

## Review status

Reviewed 2026-11-12. References checked against CrossRef with `rs_cite.py`. No statement in the
sections above was checked against provider documentation. Everything else is general knowledge:
confirm values in the product's own documentation before relying on them.
