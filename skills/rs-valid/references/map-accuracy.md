# Map accuracy assessment and area estimation

For categorical maps (land cover, change, flood extent). The procedure follows the good-practice
recommendations of Olofsson et al. (2014); read the paper before relying on details beyond this page.

## 1. Sampling design

- Use a **probability sample** of the mapped region, drawn after the map is final. Training and
  validation data are not a probability sample and cannot be reused here.
- **Stratified random sampling with the map classes as strata** is the default: it guarantees
  samples in rare classes (change, water). `rs_accuracy.py` implements this design only.
- Sample size: decide from the target standard error of overall accuracy and the expected user's
  accuracies (Olofsson et al. 2014, eq. 13, after Cochran 1977). Allocate between proportional and
  equal: give rare classes a fixed minimum (commonly 50–100) and spread the rest in proportion
  to area.
- For change maps, add a buffer stratum around mapped change so omission errors near change are
  sampled with a small weight instead of a large one.
- The sampling unit is usually a pixel; say so, and keep it the same in the response design.

## 2. Response design

- Reference labels come from a source of **higher quality than the map**: field visits, finer
  imagery, time series interpreted by trained people.
- Label each unit without seeing the map label. Record interpreter, source image and date, and a
  confidence. Have a second interpreter label a subset and report agreement.
- The reference must describe the same date as the map. State the minimum mapping unit and how
  mixed units were labelled.

## 3. Analysis

Input file for the script, one row per map class (stratum), counts of reference labels in the
columns, and the mapped area of the class in the last column:

```csv
map,deforestation,forest gain,stable forest,stable non-forest,area
deforestation,66,0,5,4,18000
forest gain,0,55,8,12,13500
stable forest,1,0,153,11,288000
stable non-forest,2,1,9,313,580500
```

`python .rs/bin/rs_accuracy.py samples.csv --unit ha` prints:

- the error matrix as estimated area proportions (sample counts weighted by stratum area);
- overall accuracy, and user's and producer's accuracy per class, each with a 95 % confidence
  interval;
- the **error-adjusted area** of each class with a 95 % confidence interval, next to the mapped
  (pixel-counted) area.

Report these, the sample counts, and the design. Do not report kappa as the summary
(Pontius & Millones 2011), and do not report mapped area as the area estimate: pixel counting is
biased by classification error.

## 4. What to write in `docs/accuracy.md`

1. The map assessed: product file, run id, date.
2. Sampling design: strata, sample size and allocation, how units were drawn (seed, script).
3. Response design: reference source, labelling protocol, interpreters, agreement.
4. The script's tables, pasted unchanged.
5. Limitations: reference data quality, classes with few samples (wide intervals), areas excluded.

## Continuous maps

For a mapped quantity (biomass, soil moisture, height), assess against independent in situ or
higher-quality reference at probability-sampled or at least spatially independent sites: RMSE,
bias, and residuals against the conditions that matter (land cover, slope, magnitude). State the
support mismatch between a point measurement and a pixel.

## References

- Olofsson, P. et al. (2014). Good practices for estimating area and assessing accuracy of land
  change. *Remote Sensing of Environment* 148, 42–57.
  doi:10.1016/j.rse.2014.02.015
- Stehman, S. V. & Foody, G. M. (2019). Key issues in rigorous accuracy assessment of land cover
  products. *Remote Sensing of Environment* 231, 111199.
  doi:10.1016/j.rse.2019.05.018
- Pontius, R. G. & Millones, M. (2011). Death to Kappa: birth of quantity disagreement and
  allocation disagreement for accuracy assessment. *International Journal of Remote Sensing* 32,
  4407–4429.
  doi:10.1080/01431161.2011.552923
- Roberts, D. R. et al. (2017). Cross-validation strategies for data with temporal, spatial,
  hierarchical, or phylogenetic structure. *Ecography* 40, 913–929.
  doi:10.1111/ecog.02881
- Ploton, P. et al. (2020). Spatial validation reveals poor predictive performance of large-scale
  ecological mapping models. *Nature Communications* 11, 4540.
  doi:10.1038/s41467-020-18321-y
