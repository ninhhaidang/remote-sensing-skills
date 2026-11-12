# Altimetry

Range from a satellite to the surface along its ground track: sea level, lake and river stage,
ice-sheet and sea-ice elevation, significant wave height.

## Products and levels

- **Radar altimeters**: the reference ocean series (TOPEX/Poseidon, Jason, Sentinel-6),
  Sentinel-3 (delay-Doppler, finer along-track footprint), CryoSat-2 (interferometric mode over
  ice margins), SWOT (wide-swath interferometry: 2-D water surface elevation).
- **Laser altimeters**: ICESat-2 (see the `lidar` pack).
- Level 1B: waveforms. Level 2: along-track heights with corrections. Level 3/4: gridded sea
  level anomalies; inland-water time series from dedicated databases.

## Preprocessing chain

1. Choose the product and retracker suited to the surface: ocean retrackers for open sea,
   empirical or dedicated retrackers for coast, inland water and ice.
2. Apply range corrections: dry and wet troposphere, ionosphere, sea state bias (ocean).
3. Apply geophysical corrections as the application needs: tides, atmospheric loading.
4. Reference heights to one ellipsoid and, for water levels, one geoid or mean surface.
5. Filter outliers along track; for rivers and lakes select points inside a water mask
   (a "virtual station") and take a robust statistic per pass.
6. Remove inter-mission biases when joining missions.

## Pitfalls

- Land in the footprint near coasts and on small water bodies corrupts waveforms → use coastal or
  inland retracking and discard poor fits.
- Off-nadir bright water ("hooking") gives parabolic height errors along track on rivers → detect
  and correct the parabola, or drop the affected measurements.
- The onboard radiometer's wet-troposphere correction is invalid near land → use the model
  correction.
- Reference ellipsoids differ between missions by decimetres → convert before combining.
- Radar penetrates dry snow; laser does not → elevation differences between them are not all
  surface change.
- Tides and seasonal signals alias into apparent trends for some orbit repeat periods → check the
  aliasing period of the mission before fitting a trend.
- Gridded products interpolate between tracks and smooth small features → use along-track data for
  small targets.
- Geoid error and slope across a lake or along a river bias water levels between tracks → work with
  anomalies per track or virtual station.

## Quality flags

Retracking quality and fit error; surface type; ice and rain flags; backscatter and significant
wave height (outlier screening); number of valid high-rate measurements; orbit quality.

## Typical metrics

RMSE and correlation of water level anomalies against tide gauges or river and lake gauges
(comparing anomalies avoids datum differences); crossover differences; trend uncertainty.

## Key references

- Fu, L.-L. & Cazenave, A. (eds.) (2001). *Satellite Altimetry and Earth Sciences*. Academic Press.
  doi:10.1016/s0074-6142(01)x8144-8
- Vignudelli, S. et al. (eds.) (2011). *Coastal Altimetry*. Springer.
  doi:10.1007/978-3-642-12796-0
- Donlon, C. J. et al. (2021). The Copernicus Sentinel-6 mission: enhanced continuity of
  satellite sea level measurements from space. *Remote Sensing of Environment* 258, 112395.
  doi:10.1016/j.rse.2021.112395
- Biancamaria, S. et al. (2016). The SWOT mission and its capabilities for land hydrology.
  *Surveys in Geophysics* 37, 307–337.
  doi:10.1007/s10712-015-9346-y

## Provider documentation

- <https://www.aviso.altimetry.fr/>
- <https://sentiwiki.copernicus.eu/web/s3-altimetry-instruments>
- <https://swot.jpl.nasa.gov/>

Links resolved on 2026-11-12. Read these for current product versions, flags and scale factors.

## Review status

Reviewed 2026-11-12. References checked against CrossRef with `rs_cite.py`. No statement in the
sections above was checked against provider documentation. Everything else is general knowledge:
confirm values in the product's own documentation before relying on them.
