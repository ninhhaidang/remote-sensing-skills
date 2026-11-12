# Deep learning

Convolutional and transformer networks trained on labelled image patches: segmentation,
classification, regression of maps.

## When to use

- Spatial context carries the signal (shape, texture, neighbourhood), and there are enough labels:
  thousands of patches, or strong pretraining.
- Not the first choice when the signal is per-pixel spectral and labels are few; a random forest
  or an index is then hard to beat and far cheaper.

## Baselines

- A non-deep baseline on the same split: random forest on bands and indices, or an index
  threshold. Always a B code.
- A standard architecture with default settings: U-Net with a ResNet encoder for segmentation,
  a ResNet for scene classification.
- For a new component: the same network without it (the A codes).

## Parameters worth sweeping

1. Learning rate (and schedule) — the largest effect; sweep on a log scale.
2. Input: which bands and sensors, normalisation scheme, patch size (context).
3. Loss and imbalance handling: cross-entropy, Dice, focal, class weights, sampling of rare classes.
4. Encoder and pretraining: from scratch, ImageNet, remote-sensing pretraining.
5. Augmentation: flips and 90° rotations are safe for nadir optical inputs without directional
   channels; radiometric augmentation needs care.
6. Batch size, weight decay, epochs and early-stopping patience.

## Failure modes

- Overlapping or adjacent patches in training and validation → inflated scores; split by block.
- Normalisation statistics computed on all data, or per patch → fit on training data, apply the
  same values everywhere.
- Pretrained RGB weights with more or different bands → the first layer must be adapted; band
  order and scaling must match the pretraining.
- Nodata fed as zeros and counted in the loss → mask it with an ignore index.
- Severe class imbalance → the network predicts background everywhere while accuracy looks high.
- Batch normalisation with very small batches → unstable; use group normalisation or larger batches.
- Checkpoint or hyperparameters selected on the test split → the test number is no longer a test.
- Augmentation that breaks the physics: arbitrary scaling of SAR intensity, band shuffling,
  colour jitter on calibrated reflectance; flips and rotations of SAR (layover and shadow have a
  fixed direction relative to the look direction) or of stacks with a directional channel
  (aspect, flow direction, sun or incidence azimuth) → transform the channel values with the
  geometry, or test the augmentation as a parameter.
- High run-to-run variance with small datasets → one run proves nothing; use seeds and repeats.
- Good patch metrics, poor maps → seams and edge effects at inference (rs-map).

## Evaluation specifics

- Mean and standard deviation over at least three seeds; the difference must exceed the noise floor.
- Model selection on validation only; test once.
- Per-class metrics and a confusion matrix; evaluate on whole held-out blocks, not on sampled patches.
- State training cost (GPU hours) next to accuracy; it is part of the comparison.

## Key references

- Zhu, X. X. et al. (2017). Deep learning in remote sensing: a comprehensive review and list of
  resources. *IEEE Geoscience and Remote Sensing Magazine* 5(4), 8–36.
  doi:10.1109/mgrs.2017.2762307
- Ma, L. et al. (2019). Deep learning in remote sensing applications: a meta-analysis and review.
  *ISPRS Journal of Photogrammetry and Remote Sensing* 152, 166–177.
  doi:10.1016/j.isprsjprs.2019.04.015
- Ronneberger, O. et al. (2015). U-Net: convolutional networks for biomedical image segmentation.
  *MICCAI*.
  doi:10.1007/978-3-319-24574-4_28
- He, K. et al. (2016). Deep residual learning for image recognition. *CVPR*.
  doi:10.1109/cvpr.2016.90

## Review status

Reviewed 2026-11-12. References checked against CrossRef with `rs_cite.py`. No statement in the
sections above was checked against the methods' papers or library documentation: it is general
knowledge, so confirm defaults and model details there before relying on them.
