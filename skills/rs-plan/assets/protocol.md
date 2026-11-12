# Protocol — <project name>

<!-- Template used by /rs-plan. Lock with: python .rs/bin/rs_state.py lock-protocol
     Plan codes are defined by lines that START with the code (see "Plan"). -->

## 1. Question

What is being asked, for which area and period, with which data.

## 2. Hypotheses

At most two main hypotheses. For each:

- **Supports it:** the result, in terms of the primary metric and the noise floor.
- **Rejects it:** the result that would make us drop it.
- **Anti-claim:** the simpler explanation to rule out (more parameters, more data, longer
  training, leakage, season), and the plan code that tests it.

## 3. Data and reference

Sensors, dates, AOI, reference data and its source. Link `docs/data-card.md` once it exists.

## 4. Validation design

- Split: how calibration, validation and test data are kept independent (spatial or temporal
  blocks, official benchmark split).
- Test set: opened once, for the final configuration, after user approval.
- Map accuracy assessment (application / data-product goals): sampling design, reference labelling,
  area estimation.

## 5. Metrics

- Primary: <metric> on the validation split (<higher|lower> is better). Same value as
  `track.primary_metric` in `.rs/config.yaml`.
- Secondary: ...
- Noise: how run-to-run noise is estimated (repeats of the baseline, number of seeds).
- Smallest effect that matters: <value in units of the primary metric>, because <reason>. If the
  noise floor turns out larger than this, the plan is revised before tuning starts.

## 6. Plan

- **B1**: <baseline>. (main text)
- **H1**: <hypothesis run(s)> — expected effect and why. (main text)
- **A1**: <ablation> — what is removed, and which anti-claim it rules out. (main text | appendix)

## 7. Compute and stopping rules

Budget, expected time per run, when to stop tuning a line of work.
