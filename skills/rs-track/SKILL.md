---
name: rs-track
description: Knowledge for the experiment ledger of an rs project — how ledger.csv, REPORT.md and per-parameter figures are built from run folders, how the noise floor and verdicts (better, worse, within-noise, no-noise-estimate) are decided, and how to present comparisons. Use whenever reading, rebuilding or explaining experiment results, run comparisons or parameter effects. For choosing metrics, designing splits or assessing a map, use rs-valid.
user-invocable: false
compatibility: Needs a project created by /rs-setup (.rs/) and Python 3.8+; scripts use the standard library only. Figures need matplotlib.
metadata:
  version: "1.1"
  last-reviewed: "2026-11-12"
---

# rs-track: ledger, tables, figures

The run folders `experiments/NNN-slug/` are the only source of truth. Everything here is derived
and can be deleted and rebuilt:

```
python .rs/bin/rs_ledger.py build    # experiments/ledger.csv
python .rs/bin/rs_ledger.py report   # ledger.csv + REPORT.md + experiments/figures/*.png
```

`rs_run.py` rebuilds the ledger after every create and finish. Run `report` when you need the
Markdown report or figures. Never edit these files; the guard blocks it.

## ledger.csv columns

| Column | Meaning |
|---|---|
| `id`, `name`, `parent` | run number, folder name, parent run number |
| `kind`, `code`, `sweep` | run kind, plan code, sweep id (`S004`) when part of a sweep |
| `change`, `param`, `old`, `new`, `n_changes` | what differs from the parent (`old`/`new` only for one change) |
| `status`, `split` | planned / running / done / failed / aborted; split of `metrics.json` |
| `primary`, `value`, `std`, `n_seeds` | primary metric name, mean, seed std (empty if one seed), number of seeds |
| `delta` | value − parent value (only when both are done) |
| `noise`, `noise_source` | noise floor used and where it came from |
| `verdict` | see below |
| `compute_h`, `created`, `finished`, `why` | from `run.json` |
| `m_<metric>` | mean of every metric found in any `metrics.json` |
| `test_<primary>` | only for the run that opened the test set |

## Noise floor and verdict

The noise floor is twice the standard deviation of the difference between two runs that differ
only by chance. For a metric it comes from, in order:

1. `track.noise.<metric>` in `.rs/config.yaml` (`config`), set by the user before the protocol is
   locked;
2. 2 × √2 × the pooled standard deviation over repeat groups, each group being a parent plus its
   `repeat` runs (`repeats`). The √2 is there because a Δ is a difference of two runs, each with
   its own noise;
3. 2 × √(s_a²/n_a + s_b²/n_b) from the seed standard deviations and seed counts of the two runs
   compared, when both have ≥2 seeds (`seeds`).

Verdict of a run against its parent: `|Δ| ≤ noise` → `within-noise`; otherwise `better` or `worse`
according to `track.higher_is_better`. No noise source → `no-noise-estimate`. Root runs →
`no-parent`. Missing metrics or unfinished parent → `n/a`.

With a well-estimated noise level, about 1 comparison in 20 passes this threshold by chance alone.
It is still a convention, not a significance test: with few repeats the estimate itself is noisy
(`REPORT.md` and `rs_status.py` say how many repeat runs it rests on, and flag fewer than 3), and
a sweep makes several comparisons at once, so one `better` among many values is weak evidence.
Say so when a verdict hinges on it, and suggest more repeats rather than a statistical claim.

## REPORT.md sections

Header with noise floor and source · best runs (probes and repeats excluded) · plan coverage per
protocol code · all runs (with `figures/runs.png`) · one table and figure per parameter changed by
single or sweep runs (`figures/param_<key>.png`, log x-axis when values span ≥100×) · lineage tree ·
test-set status · failed runs with notes. Figures need matplotlib; without it the report says so.

## Presenting results

- Copy numbers from `rs_query.py` or `REPORT.md`. Do not recompute, re-round or average by hand.
- Always give the Δ together with the noise floor and the verdict word.
- Compare a run with its parent. For two arbitrary runs use `rs_query.py compare A B`; if more than
  one config key differs, say the difference cannot be attributed to one change.
- Separate validation and test numbers explicitly. Before the test set is opened, every number is a
  validation number.
- For a parameter's effect, point to its section and figure in `REPORT.md` rather than describing
  the curve from memory.
- Bundle runs show what a combination does, not which part caused it.

## Queries

`python .rs/bin/rs_query.py runs [--code H1] [--param train.lr] [--status done] [--sort miou --top 5]`,
`run NNN`, `lineage NNN`, `param KEY`, `code CODE`, `compare A B`. See rs-ask.
