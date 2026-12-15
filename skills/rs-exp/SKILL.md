---
name: rs-exp
description: Run one experiment or processing run in an rs project — pick the parent run and the single parameter to change, create the run with rs_run.py, execute it, record metrics, rebuild the ledger and report the verdict against the noise floor. Use when the user wants to run, try, test, tune, ablate, sweep or re-run something in a project that has .rs/.
compatibility: Needs a project created by rs-setup (.rs/) and Python 3.8+; scripts use the standard library only.
metadata:
  version: "1.4"
  last-reviewed: "2026-12-15"
---

# rs-exp: one run, one change

A run is `experiments/NNN-slug/` holding `config.yaml` (full snapshot), `run.json` (lineage and
status), `metrics.json` (written by the project's evaluate step) and `log.txt`. The ledger is
rebuilt from these folders; nothing about a run lives anywhere else.

All commands below are `python .rs/bin/<script>` run from the project root.

## Before anything

1. `rs_check.py exp`. If it prints `READY`, runs can serve plan codes. If it is blocked:
   - **no locked protocol yet** → the run is a `probe`: go ahead, and tell the user in one line
     that it is exploration and will not count as evidence until re-run under a plan code. Do not
     send them to planning unless they want paper-grade results now.
   - **protocol locked, data files missing** → a coded run has nothing valid to read yet. Say
     that preparing the data is the next step and offer to do it (rs-data). Do not make a probe
     to get around this, and do not write data files just to pass the check.
2. Read where things stand: `rs_status.py`, and for the line of work you are extending,
   `rs_query.py lineage <parent>` or `rs_query.py param <key>`. Check the journal for dead ends on
   the same idea: `rs_query.py journal --grep <keyword>` and `journal/INDEX.md`.
3. For what to try and in which order, read the rs-method packs named in `methods`
   (baselines, parameters worth sweeping, failure modes).

## Decide the run

Fill these in before creating anything; tell the user in one or two lines.

| Item | How to choose |
|---|---|
| **code** | the plan code in `docs/protocol.md` this run serves (B1, H2, A1). No code fits, or no protocol yet → leave out both `--code` and `--kind` (or give `--kind probe`) and the run is a `probe`; say so in one line. If the probe is promising, propose amending the protocol so it can be re-run as evidence. |
| **parent** | the run whose config you start from: usually the current best run of the same line, or the baseline. Never a failed run. |
| **change** | exactly one dotted config key and its new value, e.g. `train.lr=3e-4`. A setting the parent config does not have yet: `+train.warmup=5`. |
| **kind** | see [references/run-kinds.md](references/run-kinds.md): `baseline`, `single` (default), `sweep`, `bundle`, `repeat`, `probe`, and `process` for a run that makes data or a product rather than metrics (preprocessing, InSAR processing, map export; no plan needed). |
| **why** | one sentence: what you expect and why. Required for bundle, repeat and probe; always useful. |
| **cost** | expected wall time. If it exceeds `compute.ask_above_hours` in `.rs/config.yaml`, or you cannot estimate it, ask the user first. |

If the thing to try is a code change rather than a config value: for a quick probe, just make
the change and say it in `--why` (note the commit if there is one). For a coded run, first make it
a config option in `src/rsproj/` whose default reproduces the old behaviour, then change the
option in the run. A code change that alters results for existing configs is not a one-parameter
run; say so and make it a `bundle` with a why.

Noise: if the ledger has no noise estimate yet, or one that rests on fewer than three repeats
(`rs_status.py` says so), and the baseline is done: when three repeats fit under
`compute.ask_above_hours` in total, start them yourself right after the baseline and say so in one
line (without them no comparison can say better or worse). When they would cost more, suggest
them once with the cost. Probes do not need this.

### What repeats do not show

Seeds and `repeat` runs on the same data split measure how much training randomness moves the
metric. They are not independent samples of the data: every one of them is scored on the same
validation units. So a `better` verdict says the change helps *on this split*, beyond training
noise. It does not say the change will hold in another region or year; that needs a held-out
region or year, or blocked cross-validation folds (rs-valid). Likewise, many pixels or patches
from a few scenes are not many independent observations.

When comparing alternatives, give them the same parent, seeds, code state and hardware, so the
change under test is the only difference.

## Create

```
rs_run.py new --slug lr-3e-4 --parent 012 --change train.lr=3e-4 --code H1 --why "lower lr should stabilise SAR branch"
rs_run.py new --slug base --kind baseline --from configs/exp/base.yaml --code B1
rs_run.py sweep --slug lr --parent 012 --param train.lr --values 1e-4,3e-4,1e-3 --code H1   # no --code → one probe per value
rs_run.py new --slug rep1 --parent 000 --kind repeat --code B1 --why "noise estimate"
rs_run.py new --slug try-sar --parent 000 --change data.use_sar=true --why "quick look at SAR"   # no code → probe
```

The script refuses: changes to keys that do not exist (unless written `+key=value`), changes that change nothing, more than one
change outside `bundle`, unknown plan codes, a duplicate of an existing run, and any coded run when
`rs_check exp` fails (probes and process runs go ahead). A sweep is checked as a whole first, so leave the parent's current value out
of `--values`. Numbers are written in a form every YAML reader loads as a number (`3e-4` becomes
`0.0003`). Do not work around a refusal; fix the cause or ask the user.

`--seeds 0,1,2` records seeds in `run.json`; the project's run script decides how to use them.

## Execute

```
rs_run.py exec NNN -- python scripts/run.py --run-dir {run_dir}
```

`exec` marks the run running, streams output to `log.txt`, and closes it as `done` when the command
exits 0 and `metrics.json` exists (a `process` run needs none), otherwise `failed` with a note.
`{run_dir}`, `{config}`, `{id}` are substituted, and so is `{key.path}` for any value in the run's
`config.yaml`, so a script with its own options runs unchanged:
`rs_run.py exec 7 --metrics outputs/metrics.json -- python train.py --lr {train.lr} --out {run_dir}`.
`--metrics` copies a metrics file written outside the run folder. `RS_RUN_DIR`, `RS_RUN_ID`,
`RS_CONFIG` are in the environment. See the [run contract](references/run-contract.md).

Long runs: start `exec` in the background and check `log.txt`. Runs launched elsewhere (cluster,
cloud notebook): `rs_run.py start NNN --command "..."`, and when it finishes
`rs_run.py finish NNN --status done --metrics <downloaded metrics file>` (or `failed --note "..."`).

Never re-run a finished or failed run and never edit its `config.yaml`. Create a new run (a
`repeat` if the config is unchanged).

## Report

1. `rs_ledger.py report` rebuilds `ledger.csv`, `REPORT.md` and figures.
2. `rs_query.py run NNN` gives the run's metrics, Δ against the parent, noise floor and verdict.
3. Tell the user in one or two plain sentences: what was changed, the primary metric with ±, Δ vs
   parent, and what the verdict means, with the script's verdict word in brackets. Quote numbers
   from script output; do not compute, round differently or average yourself. Plan codes and run
   kinds are bookkeeping: mention them only when they help the user.
4. Verdict wording:
   - `better` / `worse`: "better (or worse) than <parent>, beyond the noise"; say which noise source
     (config, repeats, seeds) if asked or if it is weak.
   - `within-noise`: "no measurable effect". Never call it an improvement, even if Δ > 0.
   - `no-noise-estimate`: "can't tell yet whether this helps"; suggest repeats or seeds.
   - a probe: add that it is exploration and not evidence.

   Example: *"Adding SAR raised mIoU to 0.7307 (+0.031 over the baseline), beyond the noise
   [better]."*
5. If the result is surprising (large drop, NaN, metric at chance level, failure), check before
   interpreting: `log.txt` errors, the config diff (`rs_run.py diff <parent> NNN`), whether the run
   used the intended data. Then follow the rs-diag checklist and write its `diag.md` before
   proposing a fix.

## Record

The scripts journal every creation and finish automatically. Add your interpretation with
`rs_journal.py add`: an observation as `note`, a choice about what to do next as `decision`, an idea
that is ruled out as `deadend`, something reusable as `lesson`, an open issue as `question` (see
rs-log). If the finish message says a summary is due, write the journal summary (rs-log) at the next pause.

## Never

- open, read or evaluate on the test split (only after the user confirms it, rs-lock);
- write or edit `metrics.json`, `run.json`, `ledger.csv` or `REPORT.md` by hand (the guard blocks it);
- start runs above the compute threshold or delete runs without asking; change the protocol
  (draft an amendment and ask the user to confirm it, rs-plan *Amending*).
