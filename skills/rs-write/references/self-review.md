# Self-review before the draft leaves the project

Read the draft as a referee would: start from what the paper claims, find the evidence each claim
rests on, and check only what that claim depends on. Do not run every check on every paper.

## 1. Type each claim

Add the type to each row of `paper/claims.md`.

| Type | The claim says | It depends on |
|---|---|---|
| `method` | a component or method improves a metric | parent run, one change, noise floor, ablations, tuned baseline |
| `validation` | the model reaches accuracy X | independent split, test opened once, metric definition |
| `product` | the map or retrieval has accuracy X, the area is Y | probability sample, response design, confidence intervals |
| `generalisation` | it works in other regions, years or sensors | a held-out region, year or sensor; never a random split |
| `trend` | something increased, decreased or broke over time | consistent products over the period, seasonality and noise separated, autocorrelation |
| `attribution` | X caused the change | a trend shown first, alternatives ruled out, more than co-occurrence |
| `rare-event` | detection of something that is a small share of the area | precision and recall, a sample that contains enough events |
| `novelty` | this was not done before | sources recorded as opened in `docs/research/` |
| `release` | data, code or product is reusable | provenance sidecar, manifest, licence, versions |

## 2. Weigh each check by how much the paper depends on it

| Level | Meaning | Action |
|---|---|---|
| 0 | not relevant to any claim | skip, do not mention |
| 1 | touches a side result | note as a limitation if the text supports it |
| 2 | a result or method depends on it | must be answered in the text |
| 3 | the main contribution depends on it | a gap here blocks the claim: fix it or narrow the claim |

## 3. Checks by claim type

**All types**

- Does every number trace to `paper/claims.md`, `REPORT.md`, a `test_metrics.json` or
  `docs/accuracy.md`?
- Is each claim stated at the scope the evidence covers (this region, these years, this sensor)?
- For each claim: what else could explain the result? Is that alternative ruled out by a run, or
  named as a limitation? (The anti-claims in the protocol are the starting list.)

**method**

- Was the baseline tuned with comparable effort? Same data, split and budget?
- Does the gain exceed the noise floor, with the noise source stated?
- Is each claimed component isolated by an ablation, or only shown in a bundle?
- Could the gain come from more parameters, more data or longer training rather than the idea?

**validation and generalisation**

- What is the split unit, and can a reader see that near-neighbours are not on both sides?
- Were statistics, thresholds and model selection kept off the evaluation data?
- Does the hold-out match the claim (region for "elsewhere", year for "other years")?

**product**

- Is the reference of higher quality than the map, and independent of training data?
- Are areas error-adjusted with intervals, not pixel counts?
- Do the stated conditions of the map (dates, masks, minimum mapping unit) match the assessment?

**remote sensing evidence (apply where the claim depends on the data)**

- Atmospheric correction: described, and would a plausible alternative change the result?
- Masks (cloud, shadow, snow, water): defined, with the share of valid observations reported, and
  the result's sensitivity to the mask threshold?
- Quality screening: did filtering by quality flags remove the difficult cases, so reliability is
  overstated? Report how much was removed, and results by quality class where possible.
- Mixed pixels and scale: does the claimed process occur at or above the sensor's resolution?
- Support mismatch: are predictors, reference and product compared on compatible footprints?
- Compositing and sampling: does observation density vary by season, region or year in a way
  that could create the pattern?
- Match-ups with in situ data: are the space and time windows stated and defensible?

**trend and attribution**

- Is the change larger than seasonal and inter-annual variation, with serial correlation accounted
  for?
- Is the record consistent: one sensor and processing version, or a tested harmonisation?
- Is detection kept separate from attribution in the wording?

## 4. Record

For each concern at level 2 or 3, write in `paper/review.md`: the claim, the evidence, the
alternative explanation, and the **smallest change** that resolves it — a new run, an added
analysis, or a narrower sentence. Do not ask for an experiment because it would be interesting;
say which uncertainty it removes. New runs go through `/rs-exp` with a plan code, which may need a
protocol amendment.
