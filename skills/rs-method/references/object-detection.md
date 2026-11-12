# Object detection

Locating and counting discrete objects: ships, vehicles, aircraft, buildings, trees, tanks.

## When to use

- The target is countable objects with extent of at least several pixels.
- For objects of a pixel or less, or dense crowds, consider point or density estimation instead;
  for objects that need outlines, instance segmentation.

Method families: two-stage detectors (Faster R-CNN), one-stage detectors (RetinaNet, YOLO
family), oriented-box detectors for rotated elongated objects, transformer detectors; constant
false alarm rate detectors for bright targets in SAR.

## Baselines

- A standard horizontal-box detector with a pretrained backbone and default settings.
- A classical detector where one exists: constant false alarm rate for ships in SAR; threshold
  and connected components for high-contrast targets.

## Parameters worth sweeping

1. Input ground sampling distance and tile size (how many pixels an object spans).
2. Tile overlap at inference.
3. Anchor sizes and aspect ratios, or the equivalent scale settings.
4. Confidence threshold and non-maximum-suppression IoU threshold.
5. Horizontal against oriented boxes.
6. Share of empty background tiles in training; rotation and scale augmentation.

## Failure modes

- Objects cut by tile borders → missed or duplicated; tile with overlap and merge detections
  across tiles with non-maximum suppression in map coordinates.
- Tiny objects against the network's stride → never detected; raise input resolution or use
  finer feature levels.
- Resolution at deployment differs from training → object size in pixels changes and detection
  collapses; resample to the training resolution.
- Dense or touching objects suppressed by non-maximum suppression; elongated rotated objects in
  horizontal boxes overlap heavily → oriented boxes.
- Incomplete annotation: unlabelled true objects count as false positives in training and
  evaluation → audit a sample of images.
- Tiles of one scene in both training and test → leakage; split by scene or area.
- Training only on tiles that contain objects → many false alarms over empty land or sea.
- Look-alikes by sensor: ship wakes, sea clutter and azimuth ambiguities in SAR; roofs, shadows
  and containers in optical → add them as hard negatives and report false alarms per type.

## Evaluation specifics

- Mean average precision with the IoU threshold, box type and AP protocol stated (at 0.5, and
  averaged over thresholds; 11-point, all-point and 101-point interpolation give different
  numbers on the same detections); precision and recall at the operating confidence threshold.
- For very small objects, IoU is unstable → centre-distance matching, stated explicitly.
- When the goal is counting: count error per scene or area.
- Evaluate on whole scenes after tiling and merging, the way the detector will be used.
- Report by object size class.

## Key references

- Xia, G.-S. et al. (2018). DOTA: a large-scale dataset for object detection in aerial images.
  *CVPR*.
  doi:10.1109/cvpr.2018.00418
- Li, K. et al. (2020). Object detection in optical remote sensing images: a survey and a new
  benchmark. *ISPRS Journal of Photogrammetry and Remote Sensing* 159, 296–307.
  doi:10.1016/j.isprsjprs.2019.11.023
- Ren, S. et al. (2017). Faster R-CNN: towards real-time object detection with region proposal
  networks. *IEEE Transactions on Pattern Analysis and Machine Intelligence* 39, 1137–1149.
  doi:10.1109/tpami.2016.2577031
- Lin, T.-Y. et al. (2017). Focal loss for dense object detection. *ICCV*.
  doi:10.1109/iccv.2017.324
- Ding, J. et al. (2019). Learning RoI transformer for oriented object detection in aerial
  images. *CVPR*.
  doi:10.1109/cvpr.2019.00296

## Review status

Reviewed 2026-11-12. References checked against CrossRef with `rs_cite.py`. No statement in the
sections above was checked against the methods' papers or library documentation: it is general
knowledge, so confirm defaults and model details there before relying on them.
