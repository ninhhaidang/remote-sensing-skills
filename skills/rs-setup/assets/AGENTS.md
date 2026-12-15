<!-- rs-skills:begin -->
# __NAME__ — remote sensing research project

This project uses the remote-sensing-skills workflow: a set of `rs-*` agent skills plus scripts in
`.rs/bin/`. Profile: `.rs/config.yaml`. State (stage, protocol lock, test set): `.rs/state.yaml`.
Every command below runs from the project root; every `.rs/bin` script prints its usage with `--help`.

## Start of a session

1. Unless a status from the session-start hook is already in your context, run
   `python .rs/bin/rs_status.py --brief`. If a line says `.rs/bin is from … but the installed skills are …`,
   run the refresh command it prints, then the status again.
2. Tell the user in 3–5 plain lines where the project stands and one next step they can say yes to.

## Working with the user

The user speaks in intentions, not commands. Pick the rs skill from what they ask (the rs-ask
skill's *Routing* table), load it, and carry the work forward without asking. Steps need not come
in order: data can be prepared and paper sections drafted before the plan is locked, and quick
runs before a plan are probes. The rules bite where results become evidence.
Write records yourself, without asking: journal entries, `diag.md`, drafts, the amendment draft.
Some requests need a specific skill even when they sound like something else:

- a result that looks surprising (a big jump, too good to be true, a failure) → rs-diag first,
  before interpreting it or writing it up;
- a change to a locked plan (metric, hypothesis, split) → draft it in `docs/protocol-amendment.md`
  (rs-plan, *Amending*), then ask the user to confirm it;
- area estimates or map accuracy → rs-valid.

Cite only sources you have opened (`docs/research/`, or fetched now); otherwise say it is general
knowledge. Report results in plain words with the script's verdict word in brackets. Write documents in the
user's language (`language` in `.rs/config.yaml`), each starting with a short plain summary.

## The user's decisions

Locking the plan, amending it and opening the test set are the user's alone. Each needs a permit
that records the user's own words, and `rs_state.py` refuses the step without one:

1. Ask: `python .rs/bin/rs_state.py ask plan` (or `ask amend "<reason>"`, `ask test NNN`), then one
   plain question saying what the step fixes and that a yes confirms it.
2. After their yes, run the step (rs-lock). If a hook recorded the permit, it goes through.
3. If the step says there is no permit (this harness runs no hook), record their answer:
   `python .rs/bin/rs_state.py permit <plan|amend|test> --quote "<their exact words>"`, then run
   the step again. Quote only the message that answered your question; the quote goes to the
   journal. Any answer other than a plain yes means: no. `permit` without `--quote` is for the
   user alone, in their own terminal.

## Files that change only through their command

Edit these only through the command named; their contents are evidence. In Claude Code a guard
hook blocks direct edits; elsewhere the scripts catch some changes (a locked protocol or a
finished run's metrics changed) and refuse to go on.

| File | Changed by |
|---|---|
| existing files in `data/raw/` | nothing: add new files, write derived data to `data/proc/` |
| `journal/` | `.rs/bin/rs_journal.py add` (append-only) |
| `.rs/state.yaml`, `.rs/permit.json` | `.rs/bin/rs_state.py` |
| `.rs/bin/` | the refresh command `rs_status.py` prints (`rs_init.py --refresh-bin`) |
| `experiments/*/run.json`, `metrics.json` | `.rs/bin/rs_run.py` and the project's evaluate step |
| `experiments/*/test_metrics.json` | the one test evaluation after the user opens the test set (rs-lock) |
| `experiments/ledger.csv`, `REPORT.md`, `figures/`, `experiments/*/README.md` | `.rs/bin/rs_ledger.py report` |
| `docs/protocol.md` while locked | an amendment the user confirms (rs-lock) |

Folders that hold them (`data/`, `experiments/`, a run folder, `.rs/`) are removed only by the user.

## Rules

- Numbers come from scripts. Quote script output; never type, compute or round metrics by hand.
- Every run is created with `python .rs/bin/rs_run.py new ...` (a sweep with `rs_run.py sweep`): it has
  a parent and changes one parameter, unless it is labelled `baseline`, `sweep`, `bundle`, `repeat`, `probe`
  or `process`. A run without a plan
  code is a probe: fine for exploring, never evidence in the paper. A `process` run makes data or a product
  and needs no metrics.
- A difference smaller than the noise floor is not an improvement. The ledger marks it `within-noise`.
- Validation data stays independent of calibration/training data. The test set is opened once, when the
  user confirms it.
- Stop and ask before anything expensive (more than `compute.ask_above_hours`) or irreversible
  (deleting data, overwriting products).
- When a script refuses, its message names the fix: follow it rather than work around it. If the fix is
  unclear, read the rs-ask skill's `references/operating.md`.

<!-- if:standard -->
## Code layout

- Every parameter lives in `configs/` (data/, method/, exp/). No magic numbers or absolute paths in `src/` or `scripts/`.
- `src/rsproj/` — importable code: `data/`, `methods/`, `validation/`, `viz/`.
- `scripts/` — entry points: preprocess, run, evaluate, predict. Each takes a config path or run directory.
- `scripts/run.py --run-dir experiments/NNN-name` must read `config.yaml` from that directory and the
  evaluate step must write `metrics.json` there (format: see the rs-exp skill, run contract).
- `notebooks/explore/` for throwaway exploration; results that matter become scripts.
- `tests/` — tests for `src/rsproj`.
<!-- end -->
<!-- if:adopt -->
## Code layout

This project keeps its own layout and commands; the rs workflow only adds `.rs/`, `docs/`,
`experiments/`, `journal/` and `paper/`. Leave existing code where it is.

- Every run starts from a YAML file of its settings: the project's own config, or one written once
  that lists the options its command takes (`rs_run.py new --from <file>`). The run folder keeps a
  copy as `config.yaml`, the single record of what the run used.
- Run the project's own command through `rs_run.py exec NNN -- <command>`, passing settings with
  placeholders, e.g. `python train.py --lr {train.lr} --out {run_dir}`.
- If the command writes its metrics elsewhere, add `--metrics <that file>` to `exec` (format: rs-exp,
  run contract). Preprocessing or map export that yields no metrics is a `process` run.
- Data stays where the project keeps it; `data/manifest.json` records where every file came from.
<!-- end -->
<!-- rs-skills:end -->
