---
name: rs-stack
description: Knowledge on putting remote sensing data on one grid — co-registration and how to check it, the common grid, resampling choices per data type, multi-sensor and multi-temporal stacking, compositing and gap handling. Use when combining images from different dates or sensors, reprojecting or resampling rasters, or building stacks and composites.
user-invocable: false
metadata:
  version: "1.1"
  last-reviewed: "2026-11-12"
---

# rs-stack: one grid, checked registration

Required before any multi-date or multi-sensor work (`temporal: bi` or `series`, or more than one
sensor). Stacks are written to `data/stack/` and listed in `data/manifest.json` with
`derived_from` and the script that made them.

## The common grid

- Defined once by `crs` and `resolution` in `.rs/config.yaml`, plus a fixed origin so every raster
  is pixel-aligned (same origin, same pixel size, extents on whole pixels). Record the grid
  (CRS, origin, pixel size, extent) in `configs/data/`.
- Use a projected CRS in metres suited to the area (UTM zone, national grid, equal-area for
  continental extents). Compute slope, distances and areas in a projected CRS, not in degrees.
- Choose the resolution of the coarsest input that matters, or the target product resolution.
  Resampling to a finer grid adds no information; say so when it is done for convenience.
- Reproject once, from the original data to the final grid. Chains of reprojections blur.
- Check whether a source registers pixels by their corner (area) or their centre (point); DEMs
  and some netCDF/HDF products use the centre. Reading one as the other shifts the data by half
  a pixel.

## Resampling by data type

| Data | Method | Why |
|---|---|---|
| Class labels | nearest at similar resolution; mode or per-class fractions when going coarser | no invented classes; nearest keeps one arbitrary pixel of a coarse cell |
| Masks, quality flags | nearest at similar resolution; when going coarser, flag the cell if any input pixel is flagged, or keep a valid-fraction layer (unpack bit flags first) | contamination must not vanish |
| Reflectance, backscatter in linear power, temperature | bilinear or cubic when changing grid at similar resolution (bilinear for linear power: cubic overshoots below zero next to bright targets); average when going coarser | averaging respects the footprint |
| Backscatter in dB | convert to linear, resample, convert back | the mean of dB is not the dB of the mean |
| Angles, aspect, phase | resample sine and cosine, or the complex value | wrap-around |
| Heights (DEM) | bilinear or cubic; derive slope after resampling | avoids stair-steps |
| Counts, areas, masses per pixel | sum-conserving | totals must be preserved |

Apply masks before averaging so cloud, nodata and fill values never enter a mean. Carry nodata
through explicitly; do not let it become zero.

## Co-registration

1. **Start from analysis-ready geometry**: terrain-corrected SAR with a good DEM, orthorectified
   optical. Different DEMs in different chains shift images against each other in mountains.
2. **Measure the shift** between each image and a reference (the same band or a similar one):
   phase correlation or tie points over stable, textured areas, in several windows across the
   scene. Report mean and spread of the offset in pixels.
3. **Judge it.** Change detection and pixel time series need well under half a pixel; a few
   tenths is a common target. Cross-sensor stacks (SAR with optical, UAV with satellite) need a
   visual check on linear features as well, because correlation across modalities is unreliable.
4. **Correct** with a shift or low-order transform when the residual is systematic. A residual
   that varies with terrain points to the DEM or the sensor model, not to a shift.
5. **Record** the measured offsets and what was done in the data card. A stack without a recorded
   check is not ready.

## Multi-temporal stacks and composites

- Keep per-date layers with their acquisition dates; store the date list with the stack.
- Composites: median or medoid of valid observations in a window; "best pixel" by a stated score.
  A median mixes dates per pixel and per band; a medoid keeps a real observation. Record the
  number of valid observations per pixel as a layer.
- Gaps: leave them as nodata unless the method needs filled input. If filling, state the method
  (linear in time, harmonic, climatology) and never fill with data from after the event when the
  claim is near-real-time. Filled values are flagged in a mask layer.
- Mixed sensors in one series need harmonisation (band definitions, processing level, view and
  sun geometry). Add the sensor id as a layer or keep the series separate.
- SAR series: keep one relative orbit and pass direction per stack; mixing them mixes incidence
  angles.

## Before handing a stack to experiments

Same shape, CRS, transform and nodata for every layer; band order and names written down; value
ranges plausible per band (no unscaled integers next to reflectances); registration check recorded.
