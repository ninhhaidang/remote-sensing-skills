# Run contract

What the project's own scripts must do so `rs_run.py` and the ledger can work with them.

## Input

The run command receives the run directory, e.g. `python scripts/run.py --run-dir {run_dir}`.

- Read every parameter from `<run_dir>/config.yaml`. Do not read `configs/exp/*.yaml` directly
  during a run, and do not take parameters from the command line that are not in the config.
- A script with its own command-line options (an existing codebase) does not need changing: pass
  the run's values with placeholders, e.g.
  `rs_run.py exec 7 -- python train.py --lr {train.lr} --epochs {train.epochs} --out {run_dir}`.
  `{key.path}` is any value in `<run_dir>/config.yaml` (lists and booleans are written as JSON:
  `[1, 2]`, `true`); text that is not a config key is left as it is. The config then lists exactly
  the options the command takes, so it stays the record of the run.
- Paths to data come from the config or from `.rs/config.yaml` `paths.*`; no absolute paths in code.
- The environment also has `RS_RUN_DIR`, `RS_RUN_ID`, `RS_CONFIG`.
- Seeds come from the config (e.g. `train.seed`) or from `run.json` `seeds`.

## Output

Write everything inside `<run_dir>/`:

| File | Required | Content |
|---|---|---|
| `metrics.json` | yes, for `done` (not for a `process` run) | validation metrics, format below. A command that writes them elsewhere: add `--metrics <file>` to `exec` or `finish` and the file is copied here |
| `log.txt` | written by `rs_run.py exec` | stdout and stderr |
| `eval/` | optional | confusion matrices, per-class or per-region tables, plots |
| `checkpoints/`, `preds/` | optional | large files; ignored by git by default |

### `metrics.json`

One of:

```json
{"split": "val", "metrics": {"miou": 0.712, "f1_flood": 0.803}}
```

```json
{"split": "val", "seeds": {"0": {"miou": 0.711}, "1": {"miou": 0.715}, "2": {"miou": 0.709}}}
```

```json
{"miou": 0.712, "f1_flood": 0.803}
```

- With `seeds`, the ledger uses the mean and the sample standard deviation across seeds.
- Optional `"compute_hours": 1.7` overrides the wall-clock time recorded by `rs_run.py`.
- Metric names must be stable across runs; the primary metric name must match
  `track.primary_metric`.
- `split` must not be `test`. `rs_run.py finish` refuses it.

### `test_metrics.json`

Written only for the single run the user opened the test set for (rs-lock), with
`"split": "test"`. `rs_check.py` flags test metrics anywhere else as leakage.

`rs_run.py` does not write it: the run is already closed. After `rs_state.py open-test --run NNN`,
run the project's evaluate step once, directly, on the test split of that run's model, writing
`experiments/NNN-name/test_metrics.json` (for example
`python scripts/evaluate.py --run-dir experiments/NNN-name --split test`). The evaluate step must
therefore take the split as an option; an adopted project uses its own command, then the file it
writes is copied there once (`cp <its output> experiments/NNN-name/test_metrics.json`, adding
`"split": "test"` if missing).

## Exit code

0 on success. Anything else marks the run `failed`. Exiting 0 without `metrics.json` also marks it
`failed`, except for a `process` run.
