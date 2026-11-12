# Classical machine learning

Random forest, gradient boosting, support vector machines and similar models on per-pixel or
per-object features.

## When to use

- The signal is in spectral, temporal or terrain features of a pixel or object.
- Labels are hundreds to tens of thousands of samples.
- Interpretability, speed and a strong baseline matter. Often the right final method for
  application projects, and a required baseline for learning projects.

## Baselines

- Random forest with default settings on the raw bands.
- A single index with a threshold (the `index-threshold` pack).
- The majority class or the mean value: shows what the metric gives for free.

## Parameters worth sweeping

1. The feature set: bands, indices, texture, temporal statistics, terrain, SAR with optical.
   This matters more than model settings.
2. Training sample size and class balance.
3. Random forest: number of features tried per split, minimum leaf size (number of trees only
   needs to be large enough).
4. Gradient boosting: learning rate with number of trees, depth, subsampling.
5. SVM: kernel, C and gamma, on scaled features.
6. Pixel-based against object-based units.

## Failure modes

- Pixels from the same polygon or neighbourhood in training and validation → near-duplicates;
  split by polygon or block (grouped cross-validation).
- Out-of-bag error and random cross-validation are optimistic under spatial autocorrelation →
  never report them as accuracy.
- Training class proportions shift the mapped proportions: over-sampling a rare class inflates
  its mapped area → check area against the accuracy assessment.
- Importance scores with correlated features are split arbitrarily between them → do not read
  them as physical importance; use grouped or permutation importance with care.
- Prediction outside the feature space of the training data (new region, season, sensor) is
  unconstrained → map the area of applicability or say where the model was not trained.
- Unscaled features for SVM and nearest-neighbour methods → standardise with statistics from the
  training data.
- Tuning hyperparameters and reporting on the same folds → use nested or held-out evaluation.
- Leaky features: coordinates, acquisition ids, or layers derived from the reference map → drop
  them, and check feature importance for a single dominant feature.

## Evaluation specifics

- Grouped or spatially blocked validation; the unit is the polygon, field or block.
- For a produced map, a probability sample and area estimation (rs-valid), not the model's
  validation score.
- Confusion matrix and per-class user's and producer's accuracy.
- Repeat with different random seeds for sampling and model; forests vary less than networks, but
  not zero.

## Key references

- Breiman, L. (2001). Random forests. *Machine Learning* 45, 5–32.
  doi:10.1023/a:1010933404324
- Belgiu, M. & Drăguţ, L. (2016). Random forest in remote sensing: a review of applications and
  future directions. *ISPRS Journal of Photogrammetry and Remote Sensing* 114, 24–31.
  doi:10.1016/j.isprsjprs.2016.01.011
- Maxwell, A. E. et al. (2018). Implementation of machine-learning classification in remote
  sensing: an applied review. *International Journal of Remote Sensing* 39, 2784–2817.
  doi:10.1080/01431161.2018.1433343
- Meyer, H. & Pebesma, E. (2021). Predicting into unknown space? Estimating the area of
  applicability of spatial prediction models. *Methods in Ecology and Evolution* 12, 1620–1633.
  doi:10.1111/2041-210x.13650
- Chen, T. & Guestrin, C. (2016). XGBoost: a scalable tree boosting system. *KDD*.
  doi:10.1145/2939672.2939785

## Review status

Reviewed 2026-11-12. References checked against CrossRef with `rs_cite.py`. No statement in the
sections above was checked against the methods' papers or library documentation: it is general
knowledge, so confirm defaults and model details there before relying on them.
