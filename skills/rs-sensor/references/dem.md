# DEM and terrain

Elevation models and what is derived from them: slope, aspect, drainage, illumination. Used as a
predictor, as an auxiliary input (terrain correction, topographic phase) and as a product.

## Products and levels

- **Surface models (DSM)** include canopy and buildings: SRTM (radar, year 2000), Copernicus DEM
  (TanDEM-X radar, early 2010s), ALOS World 3D (optical stereo), ASTER GDEM.
- **Terrain models (DTM)**: airborne lidar DTMs; global "bare-earth" products that remove bias by
  modelling: FABDEM (forest and buildings; check its licence before commercial use) and MERIT
  (tree height and several error components, but not buildings).
- **Polar and regional**: ArcticDEM, REMA, national lidar programmes.
- Global products are about 30 m or 90 m. Each has its own vertical datum, acquisition period,
  coverage limits and void handling. Heights are above a geoid for most (EGM96 for SRTM, ALOS
  World 3D, ASTER GDEM and MERIT; EGM2008 for Copernicus DEM and FABDEM) and above the ellipsoid
  for ArcticDEM and REMA.

## Preprocessing chain

1. Choose DSM or DTM on purpose, and a product whose date suits the study.
2. Mosaic tiles; handle voids (keep the fill mask).
3. Convert the vertical datum when combining with other heights (GNSS, lidar, altimetry).
4. Reproject to the project's projected CRS with bilinear or cubic resampling.
5. Derive slope, aspect, curvature and hydrological indices **after** reprojection, on the final grid.
6. For hydrology: condition the DEM (fill or breach sinks) and record the method.

## Pitfalls

- A DSM used as terrain: canopy and buildings add metres to tens of metres → flood, drainage and
  height-above-ground results are wrong in forests and cities.
- The DEM is older than the imagery → mining, landslides, construction, glacier change and
  subsidence are missing.
- Mixed vertical datums → offsets of decimetres to metres, varying in space.
- Slope computed on a geographic (degree) grid without accounting for unequal x and y spacing →
  reproject to a projected CRS first.
- Copernicus DEM is not posted on one grid: its longitude spacing widens in steps above 50°
  latitude → mosaicking across latitude bands, or assuming square pixels, resamples silently.
- Resampling to a finer grid creates smooth artefacts, not detail; derivatives depend strongly on
  resolution, so slope at 10 m and 30 m are different variables → derive terrain variables at the
  DEM's native resolution and state it.
- Stripes, tile seams, flattened water bodies and void fills are visible in derivatives → inspect
  a hillshade.
- DEM errors propagate into SAR terrain correction, orthorectification and InSAR topographic phase →
  use the same, best available DEM in every step and record which.
- Aspect is circular → encode as sine and cosine when used as a predictor.

## Quality flags

Void and fill masks; height error mask; water body mask; editing mask; source layer per pixel.

## Typical metrics

Vertical RMSE, mean error, LE90, and robust measures (median, NMAD) against lidar DTMs, GNSS or
spaceborne laser altimetry, reported by land cover and slope class.

## Key references

- Farr, T. G. et al. (2007). The Shuttle Radar Topography Mission. *Reviews of Geophysics* 45, RG2004.
  doi:10.1029/2005rg000183
- Rizzoli, P. et al. (2017). Generation and performance assessment of the global TanDEM-X digital
  elevation model. *ISPRS Journal of Photogrammetry and Remote Sensing* 132, 119–139.
  doi:10.1016/j.isprsjprs.2017.08.008
- Yamazaki, D. et al. (2017). A high-accuracy map of global terrain elevations. *Geophysical
  Research Letters* 44, 5844–5853.
  doi:10.1002/2017gl072874
- Hawker, L. et al. (2022). A 30 m global map of elevation with forests and buildings removed.
  *Environmental Research Letters* 17, 024016.
  doi:10.1088/1748-9326/ac4d4f
- Höhle, J. & Höhle, M. (2009). Accuracy assessment of digital elevation models by means of
  robust statistical methods. *ISPRS Journal of Photogrammetry and Remote Sensing* 64, 398–406.
  doi:10.1016/j.isprsjprs.2009.02.003

## Provider documentation

- <https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM>
- <https://www.earthdata.nasa.gov/data/instruments/srtm>

Links resolved on 2026-11-12. Read these for current product versions, flags and scale factors.

## Review status

Reviewed 2026-11-12. References checked against CrossRef with `rs_cite.py`. Only some statements were checked against
provider or published sources. Confirmed against the Earth Engine catalogue and Hawker et al. (2022): the Copernicus DEM vertical datum, FABDEM's CC BY-NC-SA licence, and that MERIT does not remove buildings. Everything else is general knowledge:
confirm values in the product's own documentation before relying on them.
