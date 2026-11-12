# Foundation models

Large encoders pretrained on unlabelled Earth observation data (masked autoencoding, contrastive
learning), then adapted to a task with few labels. Examples: Prithvi, SatMAE, Scale-MAE, Clay,
DOFA, models pretrained on SSL4EO-S12, and Presto for pixel time series. The field moves fast;
check what is current.

## When to use

- Few labels, or a need to transfer across regions and sensors.
- The task's inputs match what a model was pretrained on (sensor, bands, level, resolution).
- Not automatically better than a tuned supervised model when labels are plentiful.

## Baselines

- A supervised model of ordinary size (U-Net with a ResNet encoder), tuned with the same effort,
  on the same labels and split.
- The same architecture from random initialisation, and with ImageNet weights.
- Frozen features with a linear probe or k-nearest-neighbour classifier: the cheapest test of
  whether the features help.
- A random forest on bands and indices.

## Parameters worth sweeping

1. Adaptation mode: frozen encoder, full fine-tuning, or low-rank adapters.
2. Learning rate, separately for encoder and head (or layer-wise decay).
3. Decoder or head: linear, light convolutional, pyramid decoders.
4. Number of labels: a label-fraction curve is usually the main result.
5. Input size, and which bands and time steps are fed.
6. Which encoder layer(s) the features come from.

## Failure modes

- Input mismatch with pretraining: band set and order, normalisation statistics, processing level
  (top-of-atmosphere against surface reflectance), ground sampling distance, patch size, temporal
  format → reproduce the pretraining input exactly, from the model card.
- Pretraining data overlapping the evaluation region or benchmark → not a clean test; check and
  state it.
- Comparing a large pretrained model with an untuned small baseline → the gain is an artefact of
  effort.
- Transformer patch size of 16 pixels at 10–30 m erases small objects and thin features.
- Full fine-tuning with few labels forgets the pretraining; frozen or adapter modes may win.
- Compute and memory far above the baseline for a difference inside the noise floor.
- Embedding products delivered by a provider are fixed features: their dates, sensors and
  resolution decide what they can represent.

## Evaluation specifics

- Report against the tuned supervised baseline at each label fraction, with seeds.
- Test geographic generalisation on held-out regions when that is the claim.
- State the model version, weights source, and what was frozen.
- Standard benchmark suites exist for comparing these models (GEO-Bench, PANGAEA); a project's
  own data still needs its own split.

## Key references

- Jakubik, J. et al. (2023). Foundation models for generalist geospatial artificial intelligence.
  *arXiv:2310.18660*.
- Cong, Y. et al. (2022). SatMAE: pre-training transformers for temporal and multi-spectral
  satellite imagery. *NeurIPS*.
- Reed, C. J. et al. (2023). Scale-MAE: a scale-aware masked autoencoder for multiscale
  geospatial representation learning. *ICCV*.
- Wang, Y. et al. (2023). SSL4EO-S12: a large-scale multimodal, multitemporal dataset for
  self-supervised learning in Earth observation. *IEEE Geoscience and Remote Sensing Magazine* 11(3).
- Lacoste, A. et al. (2023). GEO-Bench: toward foundation models for Earth monitoring. *NeurIPS*.
