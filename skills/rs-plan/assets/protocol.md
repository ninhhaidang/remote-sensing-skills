# Protocol — <project name>

<!-- Template used by rs-plan. The user confirms the lock (rs-lock).
     Plan codes are defined by lines that START with the code (see "Plan").
     Keep the word "Plan" in that heading when translating: the scripts look for it. -->

## In short

Three to five plain sentences for a reader who reads nothing else: what is tested, on which data,
how it is judged (the one metric that decides), and what result would count as success.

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

Each line is one promised run or set of runs. B = baseline (what we compare against),
H = a hypothesis test (one change), A = ablation (remove one part of the full model). Every code
is reported, including negative results.

- **B1**: <baseline>. (main text)
- **H1**: <hypothesis run(s)> — expected effect and why. (main text)
- **A1**: <ablation> — what is removed, and which anti-claim it rules out. (main text | appendix)

## 7. Compute and stopping rules

Budget, expected time per run, when to stop tuning a line of work.
