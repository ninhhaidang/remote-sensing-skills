# Indices and thresholds

A band combination with a physical meaning, turned into a map by a threshold. Transparent, cheap,
and the baseline every learned method must beat.

## When to use

- The target has a strong, known contrast: water, vegetation, snow, burned area, built-up surface.
- No or few labels; a need for a method that can be explained in one sentence.
- As the B code in a learning project.

## Baselines

- The standard index for the target with a threshold from the literature.
- The same index with a threshold chosen automatically per scene.
- A single band threshold (for SAR water mapping: backscatter of one polarisation).

## Parameters worth sweeping

1. The index. Common ones: NDVI and EVI (vegetation), NDWI (green–NIR, open water), MNDWI
   (green–SWIR, water in built-up areas), NDMI (NIR–SWIR, vegetation water), NBR (burn), NDBI
   (built-up), NDSI (snow; the same green–SWIR formula as MNDWI). For SAR: single-polarisation backscatter, polarisation ratio.
2. The threshold value: sweep it and plot the metric against it.
3. The thresholding rule: fixed; Otsu or minimum-error on the histogram; the same on tiles or
   sub-regions selected for bimodality; per scene against one global value.
4. Post-processing: minimum mapping unit, morphological filter.
5. Auxiliary masks: slope, height above drainage, permanent water, cloud and shadow.

## Failure modes

- Name collisions: "NDWI" is used for both the green–NIR and the NIR–SWIR index → write the formula.
- Automatic thresholds on histograms that are not bimodal (the target covers a few percent of
  the scene) → threshold lands in the wrong place; use tiled or region-selected thresholding.
- A threshold tuned on one scene and applied to other dates, sensors or regions → illumination,
  atmosphere and calibration shift the index; evaluate transfer on independent scenes.
- Index computed on integers that still carry an additive offset, or on top-of-atmosphere
  against surface reflectance → the numbers differ; a literature threshold applies only to the
  level it was derived on. A pure scale factor cancels in a normalised difference; an offset
  (Sentinel-2 baseline 04.00 and later, Landsat Collection 2; see the multispectral pack) does
  not, and indices with constants (EVI, SAVI) need reflectance.
- `a − b` on unsigned integers wraps around instead of going negative → convert to float first.
- Confusers with the same index value: cloud and terrain shadow as water; snow and ice as water
  in MNDWI (it is the snow index); dark roofs and asphalt;
  wind-roughened or vegetated water in SAR; irrigated crops as forest → add the auxiliary mask that
  separates them, and report errors per confuser.
- Saturation: NDVI flattens over dense vegetation → use an index that keeps responding (EVI, a
  red-edge index).
- Mixed pixels at edges: the threshold decides the area, so report sensitivity.

## Evaluation specifics

- Choose the threshold on calibration scenes; report on independent scenes and dates.
- Show the sensitivity curve (metric against threshold) rather than only the best point.
- Compare with the reference at the same minimum mapping unit.
- Report precision and recall separately: thresholds trade one for the other.
- `has_learning: false` projects still need independent reference data (rs-valid).

## Key references

- Tucker, C. J. (1979). Red and photographic infrared linear combinations for monitoring
  vegetation. *Remote Sensing of Environment* 8, 127–150.
  doi:10.1016/0034-4257(79)90013-0
- McFeeters, S. K. (1996). The use of the Normalized Difference Water Index (NDWI) in the
  delineation of open water features. *International Journal of Remote Sensing* 17, 1425–1432.
  doi:10.1080/01431169608948714
- Gao, B.-C. (1996). NDWI — a normalized difference water index for remote sensing of vegetation
  liquid water from space. *Remote Sensing of Environment* 58, 257–266.
  doi:10.1016/s0034-4257(96)00067-3
- Xu, H. (2006). Modification of normalised difference water index (NDWI) to enhance open water
  features in remotely sensed imagery. *International Journal of Remote Sensing* 27, 3025–3033.
  doi:10.1080/01431160600589179
- Huete, A. et al. (2002). Overview of the radiometric and biophysical performance of the MODIS
  vegetation indices. *Remote Sensing of Environment* 83, 195–213.
  doi:10.1016/s0034-4257(02)00096-2
- Otsu, N. (1979). A threshold selection method from gray-level histograms. *IEEE Transactions on
  Systems, Man, and Cybernetics* 9, 62–66.
  doi:10.1109/tsmc.1979.4310076

## Review status

Reviewed 2026-11-12. References checked against CrossRef with `rs_cite.py`. No statement in the
sections above was checked against the methods' papers or library documentation: it is general
knowledge, so confirm defaults and model details there before relying on them.
