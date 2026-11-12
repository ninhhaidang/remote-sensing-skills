# Protocol — fixture project

## Question

Does adding the SAR band improve flood segmentation over optical-only input?

## Metrics

- Primary: mIoU on the validation split (higher is better).
- Secondary: F1 of the flood class.

## Plan

- **B1**: optical-only U-Net baseline.
- **H1**: learning rate matters less than input bands; tune lr around the baseline.
- **H2**: adding SAR VV/VH improves mIoU by more than the noise floor.
- **A1**: ablation — remove data augmentation.
