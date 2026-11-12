# UAV and aerial imagery

Centimetre to decimetre imagery from drones and aircraft, processed by photogrammetry into
orthomosaics, surface models and point clouds. RGB, multispectral or thermal cameras.

## Products and levels

- Raw frames with EXIF position and orientation.
- Structure-from-motion products: sparse and dense point cloud, DSM, orthomosaic.
- Multispectral cameras: per-band frames that need radiometric calibration to reflectance.
- Georeferencing by ground control points (GCPs), or by RTK/PPK positioning, ideally both.

## Preprocessing chain

1. Flight plan: high forward and side overlap, constant height above ground, stable light. Add
   cross lines or oblique images to stabilise camera calibration.
2. Survey GCPs and **independent check points** that are not used in the adjustment.
3. Radiometric calibration for multispectral: reference panel images before and after, and the
   downwelling light sensor when present.
4. Align images, optimise cameras, add GCPs, build dense cloud, DSM and orthomosaic.
5. Report check-point errors in x, y and z.
6. Bring to the project grid; co-register dates to each other (rs-stack).

## Pitfalls

- No independent check points → geometric accuracy is unknown; GCP residuals are not accuracy.
- Systematic doming or bowl-shaped DSM error from weak self-calibration with parallel nadir
  lines only → add cross or oblique lines and well-distributed control.
- Light changing during the flight (passing cloud) → brightness patches in the mosaic that are
  not surface change.
- Mosaic blending and seam lines alter radiometry → for quantitative work use calibrated
  reflectance mosaics and record the blending mode.
- Wind moves vegetation and water between frames → matching fails, canopy is smeared.
- Tiles cut from one mosaic placed in both training and test → near-duplicates; split by flight,
  field or site (rs-valid).
- Ground sampling distance varies with terrain height under constant altitude flights → fly
  terrain-following, or report the range of ground sampling distance.
- Multi-date comparison needs centimetre-level co-registration; RTK alone may not suffice → use
  common ground control points or co-register the dates to each other.
- View-angle effects and hot spot across each frame, strong at low sun → fly near solar noon with
  high overlap and use the central part of each frame.
- Height products are in the survey's vertical datum; check before differencing with other DEMs.

## Quality flags

Reprojection error; check-point RMSE; image overlap count per pixel; calibration panel readings;
sun elevation and sky condition notes per flight.

## Typical metrics

Check-point RMSE in x, y and z; ground sampling distance; task metrics. For reflectance:
agreement with ground spectrometer targets.

## Key references

- Westoby, M. J. et al. (2012). 'Structure-from-Motion' photogrammetry: a low-cost, effective
  tool for geoscience applications. *Geomorphology* 179, 300–314.
  doi:10.1016/j.geomorph.2012.08.021
- James, M. R. & Robson, S. (2014). Mitigating systematic error in topographic models derived
  from UAV and ground-based image networks. *Earth Surface Processes and Landforms* 39, 1413–1420.
  doi:10.1002/esp.3609
- Aasen, H. et al. (2018). Quantitative remote sensing at ultra-high resolution with UAV
  spectroscopy: a review of sensor technology, measurement procedures, and data correction
  workflows. *Remote Sensing* 10, 1091.
  doi:10.3390/rs10071091
- Tmušić, G. et al. (2020). Current practices in UAS-based environmental monitoring. *Remote
  Sensing* 12, 1001.
  doi:10.3390/rs12061001

## Provider documentation

No single provider. Use the camera's and the photogrammetry software's manuals.

## Review status

Reviewed 2026-11-12. References checked against CrossRef with `rs_cite.py`. No statement in the
sections above was checked against provider documentation. Everything else is general knowledge:
confirm values in the product's own documentation before relying on them.
