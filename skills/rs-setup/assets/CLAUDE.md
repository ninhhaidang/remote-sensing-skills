<!-- rs-skills:begin -->
# __NAME__ — remote sensing research project

This project uses the remote-sensing-skills workflow. Project profile: `.rs/config.yaml`.
State (stage, protocol lock, test set): `.rs/state.yaml`, changed only by `.rs/bin/rs_state.py`.

## Working with the user

At the start of a session, say in a few plain lines where the project stands (the session-start
hook shows the status) and suggest one next step. The user does not need to type commands: pick
the rs skill from what they ask (rs-ask, *Routing*) and carry the work forward without asking.
Steps need not come in order: data can be prepared and paper sections drafted before the plan is
locked, and quick runs before a plan are probes. The rules bite where results become evidence.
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

Three steps are the user's alone: locking the plan, amending it and opening the test set. To ask,
run `python .rs/bin/rs_state.py ask plan` (or `ask amend "<reason>"`, `ask test NNN`) and put the
question to the user in one message; a plain yes from them confirms it (or they type `/rs-lock`).
Then carry the step out (rs-lock). Never take these steps without that; `rs_state.py` refuses.

## Rules

- `data/raw/` is add-only. Derived data goes to `data/proc/` and `data/stack/`.
- Numbers come from scripts. Never type, compute or round metrics by hand; quote script output.
- Every run is created with `python .rs/bin/rs_run.py new ...`: it has a parent and changes one parameter,
  unless it is labelled `baseline`, `sweep`, `bundle`, `repeat`, `probe` or `process`. A run without a plan
  code is a probe: fine for exploring, never evidence in the paper. A `process` run makes data or a product
  and needs no metrics.
- A difference smaller than the noise floor is not an improvement. The ledger marks it `within-noise`.
- Validation data stays independent of calibration/training data. The test set is opened once, when the
  user confirms it.
- The locked protocol (`docs/protocol.md`) changes only through an amendment the user confirms.
- The journal is append-only: `python .rs/bin/rs_journal.py add --kind <kind> --text "..."`.
- Stop and ask before anything expensive (more than `compute.ask_above_hours`) or irreversible
  (deleting data, overwriting products).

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
`experiments/`, `journal/` and `paper/`. Do not move or restructure existing code for it.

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
