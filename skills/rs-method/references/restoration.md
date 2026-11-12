# Image restoration and enhancement

Producing a better image from a degraded one: super-resolution, pansharpening, cloud removal and
gap filling, despeckling, denoising, spatio-temporal fusion. `task: restoration`.

## When to use

- The restored image is the product, or a downstream task demonstrably benefits from it.
- Caution for scientific use: learned methods can generate plausible detail that was not measured.

## Baselines

- Super-resolution: bicubic interpolation.
- Pansharpening: component-substitution and multiresolution-analysis methods (Gram–Schmidt and
  relatives).
- Cloud removal and gap filling: temporal composite, linear interpolation in time, nearest clear date.
- Despeckling: Lee-type filters, non-local filters, multi-temporal averaging.
- Fusion: STARFM-type methods.

## Parameters worth sweeping

1. Scale factor (super-resolution) or gap size and cloud fraction (cloud removal).
2. The degradation model used to build training pairs.
3. Loss: pixel losses (L1, L2) against perceptual and adversarial terms.
4. Auxiliary inputs: SAR guidance for cloud removal, reference dates, panchromatic band.
5. Patch size and network capacity.

## Failure modes

- Training pairs made by synthetic degradation (bicubic downsampling) do not match a real sensor
  → good numbers on synthetic tests, poor results on real data; use real cross-sensor pairs or
  state the protocol.
- Adversarial and perceptual losses invent texture → sharper but false; unsuitable for
  measurement unless shown harmless downstream.
- Spatial sharpness gained at the cost of spectral distortion → check spectral metrics per band.
- Cloud removal evaluated only on simulated clouds over clear images → real cloud shadows, haze
  and thick cloud behave differently.
- The surface changed between the reference date and the target date → the "ground truth" is
  wrong where change happened.
- Despeckling has no clean reference → pixel metrics need simulated speckle; on real data use
  no-reference measures.
- Crops of one scene in training and test → the network memorises the scene; split by scene or
  region.
- Evaluating by appearance alone → report full-reference or no-reference metrics and a
  downstream-task score.

## Evaluation specifics

- Full-reference metrics when a reference exists: PSNR, SSIM, spectral angle (SAM), ERGAS. State
  the data range used for PSNR and SSIM, whether they are computed on physical values or on
  stretched or clipped 8-bit images, and the resolution ratio used for ERGAS; without these the
  numbers do not compare with published ones.
- Cloud removal and gap filling: report metrics on the reconstructed pixels only, by cloud or gap
  fraction; whole-image scores are inflated by the clear pixels the method merely copies.
- Pansharpening: reduced-resolution assessment (Wald's protocol) and a full-resolution
  no-reference index, both stated.
- Despeckling on real data: equivalent number of looks in homogeneous areas, edge preservation,
  and inspection of the ratio image for removed structure.
- A downstream test: does classification or retrieval on restored images match or beat the
  original input? This is the evidence that matters for scientific use.
- Report on real data, not only on synthetic degradations.

## Key references

- Wald, L. et al. (1997). Fusion of satellite images of different spatial resolutions: assessing
  the quality of resulting images. *Photogrammetric Engineering & Remote Sensing* 63, 691–699.
- Wang, Z. et al. (2004). Image quality assessment: from error visibility to structural
  similarity. *IEEE Transactions on Image Processing* 13, 600–612.
  doi:10.1109/tip.2003.819861
- Vivone, G. et al. (2015). A critical comparison among pansharpening algorithms. *IEEE
  Transactions on Geoscience and Remote Sensing* 53, 2565–2586.
  doi:10.1109/tgrs.2014.2361734
- Gao, F. et al. (2006). On the blending of the Landsat and MODIS surface reflectance: predicting
  daily Landsat surface reflectance. *IEEE Transactions on Geoscience and Remote Sensing* 44,
  2207–2218.
  doi:10.1109/tgrs.2006.872081
- Argenti, F. et al. (2013). A tutorial on speckle reduction in synthetic aperture radar images.
  *IEEE Geoscience and Remote Sensing Magazine* 1(3), 6–35.
  doi:10.1109/mgrs.2013.2277512
- Meraner, A. et al. (2020). Cloud removal in Sentinel-2 imagery using a deep residual neural
  network and SAR-optical data fusion. *ISPRS Journal of Photogrammetry and Remote Sensing* 166,
  333–346.
  doi:10.1016/j.isprsjprs.2020.05.013

## Review status

Reviewed 2026-11-12. References checked against CrossRef with `rs_cite.py` (Wald et al. (1997) has
no DOI and is not in CrossRef). No statement in the sections above was checked against the
methods' papers or library documentation: it is general knowledge, so confirm defaults and model
details there before relying on them.
