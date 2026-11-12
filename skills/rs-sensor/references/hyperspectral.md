# Hyperspectral (imaging spectroscopy)

Hundreds of narrow contiguous bands: material identification, mineral mapping, vegetation
chemistry, water quality, spectral unmixing.

## Products and levels

- Airborne: AVIRIS, AVIRIS-NG, HySpex, APEX; metre-scale, flight lines.
- Spaceborne: PRISMA, EnMAP, EMIT, DESIS; about 30 m (EMIT about 60 m), narrow swaths, tasked or
  sparse coverage. Hyperion is the historical archive.
- Level 1: at-sensor radiance. Level 2: surface reflectance. Check spectral range (VNIR only, or
  VNIR and SWIR), band centres and widths per product; they are part of the data.

## Preprocessing chain

1. Start from surface reflectance, or run atmospheric correction on radiance.
2. Remove bad bands: strong water-vapour absorption (around 1.4 and 1.9 µm), detector overlap
   regions and noisy band edges. Record the list of kept bands.
3. Mask cloud, shadow and bad pixels.
4. Optional spectral smoothing (Savitzky–Golay); optional continuum removal for absorption features.
5. Resample spectra to common wavelengths when combining scenes or sensors.
6. Reduce dimensionality when labels are few (PCA, MNF), fitted on training data only.
7. Geocode to the project grid last; resampling mixes spectra.

## Pitfalls

- Few labels against hundreds of correlated bands → overfitting; use dimensionality reduction,
  regularisation, and honest splits.
- Classic single-scene benchmarks (Indian Pines, Pavia, Salinas) with random pixel splits and
  patch inputs → training patches overlap test pixels; published numbers are optimistic. Use
  spatially disjoint splits.
- Band centres shift between sensors, scenes and across the track (smile) → match by wavelength,
  not by band index.
- Low signal-to-noise in SWIR and over dark targets (water) → noisy features dominate.
- Mixed pixels at 30 m → hard labels are wrong for many pixels; consider unmixing or fractions.
- Airborne mosaics: brightness gradients across flight lines from view geometry → normalise or
  keep lines separate in the split.
- Per-scene normalisation removes absolute reflectance and blocks transfer between scenes →
  normalise with fixed statistics, or state that the model is scene-specific.
- Residual atmospheric features look like absorption features of materials → exclude or flag the
  water-vapour and oxygen bands before spectral matching.

## Quality flags

Per-band signal-to-noise and bad-band lists; bad-pixel and saturation masks; cloud, cirrus and
shadow masks; water-vapour and aerosol retrieval quality.

## Typical metrics

Classification: overall accuracy, average accuracy and kappa are conventional in this literature;
report per-class accuracy as well and prefer a class-balanced primary metric. Unmixing and
reconstruction: spectral angle, RMSE of abundances or spectra.

## Key references

- Green, A. A. et al. (1988). A transformation for ordering multispectral data in terms of image
  quality with implications for noise removal. *IEEE Transactions on Geoscience and Remote
  Sensing* 26, 65–74.
  doi:10.1109/36.3001
- Kruse, F. A. et al. (1993). The spectral image processing system (SIPS) — interactive
  visualization and analysis of imaging spectrometer data. *Remote Sensing of Environment* 44,
  145–163.
  doi:10.1016/0034-4257(93)90013-n
- Bioucas-Dias, J. M. et al. (2012). Hyperspectral unmixing overview: geometrical, statistical,
  and sparse regression-based approaches. *IEEE Journal of Selected Topics in Applied Earth
  Observations and Remote Sensing* 5, 354–379.
  doi:10.1109/jstars.2012.2194696
- Guanter, L. et al. (2015). The EnMAP spaceborne imaging spectroscopy mission for Earth
  observation. *Remote Sensing* 7, 8830–8857.
  doi:10.3390/rs70708830
- Nalepa, J. et al. (2019). Validating hyperspectral image segmentation. *IEEE Geoscience and
  Remote Sensing Letters* 16, 1264–1268.
  doi:10.1109/lgrs.2019.2895697

## Provider documentation

- <https://www.enmap.org/>
- <https://earth.jpl.nasa.gov/emit/>
- <https://www.asi.it/en/earth-science/prisma/>

Links resolved on 2026-11-12. Read these for current product versions, flags and scale factors.

## Review status

Reviewed 2026-11-12. References checked against CrossRef with `rs_cite.py`. No statement in the
sections above was checked against provider documentation. Everything else is general knowledge:
confirm values in the product's own documentation before relying on them.
