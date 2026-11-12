# SAR (intensity and polarimetry)

Active microwave imaging: backscatter depends on surface roughness, moisture, structure and
geometry; works through cloud and at night. Interferometry is in the rs-method `insar` pack.

## Products and levels

- **SLC**: complex, slant range. Needed for interferometry, coherence and polarimetric
  decomposition.
- **GRD**: detected, multilooked, ground range. Intensity work only; phase is lost.
- **RTC / analysis-ready backscatter**: terrain-corrected and radiometrically flattened (gamma0).
  Ready-made for some missions; check which radiometric convention and DEM were used.
- Bands: X (short, surface and fine detail), C (Sentinel-1, RADARSAT), L (ALOS, NISAR; penetrates
  vegetation more). Longer wavelength, more penetration and better coherence over vegetation.
- Sentinel-1 over land is mostly IW mode with VV+VH. Dual-pol is not full polarimetry.

## Preprocessing chain

Intensity from GRD:

1. Apply precise orbit file.
2. Remove thermal noise, then border noise.
3. Radiometric calibration (to beta0 when terrain flattening follows).
4. Terrain flattening to gamma0 in sloping terrain.
5. Range-Doppler terrain correction with a DEM, onto the project grid.
6. Speckle filtering only if the method needs it; prefer multi-temporal filters for series.
7. Convert to dB last, and only for display or as model input.

Polarimetry from SLC: calibrate → covariance or coherency matrix → speckle filter →
decomposition → geocode.

## Pitfalls

- Averaging, resampling or filtering in dB → do arithmetic in linear power.
- Mixing sigma0, gamma0 and beta0, or products flattened with different DEMs → one convention
  per project, written in the data card.
- Mixing ascending and descending passes or different relative orbits → incidence angle and look
  direction change the backscatter; keep one orbit per series or model the angle.
- Layover, shadow and foreshortening in mountains → mask them; they are not fixable.
- Speckle is multiplicative noise: single pixels are unreliable labels and features → multilook
  or aggregate; do not expect optical-like sharpness.
- Speckle filtering before coherence or statistics-based methods → filter after, or not at all.
- Cross-pol (VH) close to the noise floor over water and smooth surfaces → values are noise.
- Environmental confounders: wind on water, rain cells, wet snow, frozen soil, dew, soil moisture
  after rain → check weather for dates that look odd.
- Double bounce in flooded vegetation and urban areas raises backscatter where open water lowers it.

## Quality flags

Layover and shadow mask from the DEM; local incidence angle layer; noise-equivalent sigma zero;
relative orbit and pass direction; acquisition time; border-noise mask.

## Typical metrics

Task metrics (rs-valid). For speckle filtering: equivalent number of looks in homogeneous areas,
edge preservation, the ratio image. For calibration: stability over corner reflectors or rainforest.

## Key references

- Torres, R. et al. (2012). GMES Sentinel-1 mission. *Remote Sensing of Environment* 120, 9–24.
- Small, D. (2011). Flattening gamma: radiometric terrain correction for SAR imagery. *IEEE
  Transactions on Geoscience and Remote Sensing* 49, 3081–3093.
- Lee, J.-S. & Pottier, E. (2009). *Polarimetric Radar Imaging: From Basics to Applications*. CRC Press.
- Flores-Anderson, A. I. et al. (eds.) (2019). *The SAR Handbook*. NASA SERVIR.
- Woodhouse, I. H. (2006). *Introduction to Microwave Remote Sensing*. CRC Press.
