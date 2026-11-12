<!-- rs-skills:begin -->
# __NAME__ — remote sensing research project

This project uses the remote-sensing-skills workflow. Project profile: `.rs/config.yaml`.
State (stage, protocol lock, test set): `.rs/state.yaml`, changed only by `.rs/bin/rs_state.py`.

## Start of every session

Run `/rs-ask` (or `python .rs/bin/rs_status.py`) before other work, and say where the project stands.

## Rules

- Every parameter lives in `configs/` (data/, method/, exp/). No magic numbers or absolute paths in `src/` or `scripts/`.
- `data/raw/` is add-only. Derived data goes to `data/proc/` and `data/stack/`.
- Numbers come from scripts. Never type, compute or round metrics by hand; quote script output.
- Every run is created with `python .rs/bin/rs_run.py new ...`: it has a parent and changes one parameter,
  unless it is labelled `baseline`, `sweep`, `bundle`, `repeat` or `probe`.
- A difference smaller than the noise floor is not an improvement. The ledger marks it `within-noise`.
- Validation data stays independent of calibration/training data. The test set is opened once, by the user,
  with `rs_state.py open-test`.
- The locked protocol (`docs/protocol.md`) changes only after `rs_state.py unlock-protocol --reason`.
- The journal is append-only: `python .rs/bin/rs_journal.py add --kind <kind> --text "..."`.
- Stop and ask before anything expensive (more than `compute.ask_above_hours`) or irreversible
  (deleting data, overwriting products, opening the test set, changing the protocol).

## Code layout

- `src/rsproj/` — importable code: `data/`, `methods/`, `validation/`, `viz/`.
- `scripts/` — entry points: preprocess, run, evaluate, predict. Each takes a config path or run directory.
- `scripts/run.py --run-dir experiments/NNN-name` must read `config.yaml` from that directory and the
  evaluate step must write `metrics.json` there (format: see the rs-exp skill, run contract).
- `notebooks/explore/` for throwaway exploration; results that matter become scripts.
- `tests/` — tests for `src/rsproj`.
<!-- rs-skills:end -->
