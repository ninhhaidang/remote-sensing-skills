# Operating an rs project

Reference for any agent working in a project that has `.rs/`, in any harness. The steps for each
task live in the workflow skills (rs-setup, rs-plan, rs-data, rs-exp, rs-write, rs-log, rs-lock);
this file holds the model behind them, the map of files, and what each script refusal means.
Commands are `python .rs/bin/<script>` from the project root; each prints its usage with `--help`.

## The model

- **Evidence and exploration.** Evidence is a coded run (a plan code such as B1, H2, A1 from a
  locked `docs/protocol.md`), compared with its parent against the noise floor, and in the end one
  test-set evaluation. Everything else is exploration: probes, process runs, data work, drafts.
  Exploration happens in any order and at any time; the rules bite only where results become
  evidence (coded runs, the claims list, the test set).
- **Three decisions are the user's**: locking the plan, amending it, opening the test set
  (rs-lock). Everything else the agent carries forward on its own, stopping only before
  something expensive or irreversible.
- **Numbers come from scripts.** Metrics are written by the project's evaluate step, compared by
  `rs_ledger.py`, read back with `rs_query.py`. The agent quotes them; it never types, rounds or
  averages them.

## What each step needs

| Step | Needs first | Checked by | Skill |
|---|---|---|---|
| research | nothing (works without `.rs/`) | — | rs-research |
| set up | a folder | — | rs-setup |
| probe or process run | the project | nothing | rs-exp |
| prepare data, make the split | the project; a locked plan, if any, decides the split | `rs_check.py setup` | rs-data |
| draft the plan | the project | `rs_check.py plan` | rs-plan |
| lock the plan | protocol with plan codes under its `Plan` heading, full profile, `track.primary_metric`, the user's yes | `rs_state.py ask plan`, `lock-protocol` | rs-lock |
| coded run | locked, unchanged plan; `data/manifest.json`; `docs/data-card.md`; `data/split.json` when `has_learning` | `rs_check.py exp` (`rs_run.py` refuses otherwise) | rs-exp |
| intro, study area, data, methods | nothing | — | rs-write |
| claims and results | finished runs, ledger, `REPORT.md`; products and `docs/accuracy.md` when `goal` is application or data-product | `rs_check.py write` | rs-write |
| test set | a finished coded run, the user's yes, test set not opened before; then one evaluation (rs-exp, run contract) | `rs_state.py ask test NNN`, `open-test` | rs-lock |

`stage` in `.rs/state.yaml` is bookkeeping for the status line; the checks above are what gate.
`rs_check.py all` runs every check that applies plus the integrity checks (test leaks, edited
metrics).

## Where each fact lives

| Fact | Source of truth | Written by |
|---|---|---|
| project profile | `.rs/config.yaml` | user or agent, freely; `track.*` is locked with the plan |
| stage, lock, test set | `.rs/state.yaml` | `rs_state.py` |
| the plan | `docs/protocol.md` | agent drafts; frozen while locked |
| one run | `experiments/NNN-slug/`: `config.yaml` (all settings), `run.json` (lineage, status), `metrics.json`, `log.txt` | `rs_run.py` and the project's evaluate step |
| comparisons, best runs | `experiments/ledger.csv`, `REPORT.md`, `figures/`, each run's `README.md` | `rs_ledger.py report`, rebuilt from the run folders at any time |
| why something was done | `journal/YYYY-MM-DD.md`, `journal/INDEX.md` | `rs_journal.py` (append-only) |
| data and provenance | `data/manifest.json`, `docs/data-card.md`, `data/split.json` | agent (rs-data) |
| map accuracy and areas | `docs/accuracy.md` | `rs_accuracy.py` output (rs-valid) |
| what the paper claims | `paper/claims.md` | agent (rs-write), from `rs_query.py` |

When two places disagree, the run folders win: rebuild the rest with `rs_ledger.py report`.

## A run's life

1. `rs_run.py new --slug … (--parent NNN --change key=value | --from config.yaml) [--code B1] [--kind …] [--why …]`
   creates `experiments/NNN-slug/` with status `planned` (a sweep: `rs_run.py sweep`). No `--code` and
   no `--kind` makes a probe.
2. `rs_run.py exec NNN [--metrics FILE] -- <command>` runs it (`running`), logs to `log.txt`, and
   closes it `done` (exit 0 and metrics present; a `process` run needs none) or `failed`. A run
   launched elsewhere: `rs_run.py start NNN`, later `rs_run.py finish NNN --status done [--metrics FILE]`.
3. `rs_ledger.py report`, then `rs_query.py run NNN` for the value, Δ against the parent, noise
   floor and verdict. Report it as rs-exp, *Report* says.

A closed run is never re-run or edited: make a new run (`--kind repeat --code <its code>` when the
settings are the same). Run kinds and parent rules: rs-exp, `references/run-kinds.md`; what the project's command
must read and write: rs-exp, `references/run-contract.md`.

## With and without hooks

The Claude Code plugin adds three hooks. Every harness gets the same workflow without them; only
who does the step changes.

| Hook (Claude Code plugin) | Without it |
|---|---|
| session start: puts the status in context and refreshes a stale `.rs/bin` | run `rs_status.py --brief`; when `.rs/bin` is stale its first line prints the refresh command |
| prompt: turns the user's yes, or a typed `/rs-lock …`, into a permit | after the user's yes, `rs_state.py permit <step> --quote "<their exact words>"` (rs-lock) |
| guard: blocks direct edits to evidence files | edit them only through their command (the table in the project's `AGENTS.md`); `rs_check.py` catches an edited locked plan, edited metrics of a finished run, and test-set leaks |

## When a script refuses

Each refusal names its fix. Follow it; never write placeholder files, edit evidence or switch to a
probe just to get past a check the user expects to hold.

| The message says | It means | Do |
|---|---|---|
| `not ready for experiments (rs_check exp)` | a coded run needs a locked plan and the data files | no locked plan and the user is exploring: drop `--code` and `--kind` (a probe). Plan locked, data missing: prepare the data (rs-data) |
| `code X is not in docs/protocol.md` | unknown plan code | use a code from the plan, or drop `--code`; evidence for a new idea needs an amendment (rs-plan) |
| `a baseline run needs a B code` | baselines serve B codes | use the B code, or another kind |
| `changes exactly one parameter` | `single` and `sweep` change one key | split it into runs, or `--kind bundle --why "…"` when the changes belong together |
| `does not change anything` | the value equals the parent's | choose another value or parent |
| `key 'x' not found in config` | a typo, or a setting the parent lacks | fix the key; a new setting is `--change +x=value` |
| `holds a value, not a block` | `+a.b` under a key that has a value | choose another key path |
| `already applies the same change to the same parent` | duplicate run | `--kind repeat --code <its B code> --why "…"` for a noise estimate, or `--allow-duplicate` with a reason |
| `--why is required` | bundle, repeat and probe runs carry a reason | add one sentence |
| `only planned runs can start` / `is already 'done'` | the run was started or closed | create a new run |
| `metrics.json is missing` / `wrote no metrics.json` | the evaluate step wrote nothing in the run folder | read `log.txt`; point `--metrics` at the file the command wrote; a run that makes data, not metrics, is `--kind process` |
| `metrics.json is on the test split` | validation and test were mixed | write validation metrics to `metrics.json`; test numbers only after rs-lock opens the test set |
| `no permit` | the user's decision is not recorded | rs-lock: ask, and after their yes record it |
| `set track.primary_metric … before locking` | the plan has no deciding metric | propose one (rs-plan), write it to `.rs/config.yaml`, then ask again |
| `was not written by this run (it predates the start)` | `--metrics` points at an old file | make the command write the file fresh, e.g. under `{run_dir}`; the run is `failed`, so make a new one |
| `has no plan code … the test set is for a coded run` | the test set was asked for a probe or process run | re-run that setup under the plan with a code, then ask for that run |
| `--project-hooks needs the Claude Code plugin install` | INIT runs from a plain skills install | leave `--project-hooks` out; nothing was created |
| `not the user's plain yes` | the quote does not confirm a pending request | ask again (`rs_state.py ask …`) and quote their answer exactly; a non-yes means no |
| `the user approved the test set for run X, not Y` | the permit names another run | open the run the user named, or ask again |
| `changed after it was locked` / `changed after the protocol was locked` | the locked plan or `track.*` was edited | restore it, or make it an amendment the user confirms |
| `metrics.json changed after the run finished` | a finished run's evidence was edited | restore it from the run's own output or re-run as a new run, and tell the user |
| `test-set metrics found outside the approved test run` | a test-set leak | tell the user; remove the evaluation; the test set may be compromised |
| `test set already opened` | it opens once | report the existing test result |
| `is missing: install every rs-* skill side by side` | a partial skills install | install all rs skills into one skills folder |
| `Blocked by remote-sensing-skills guard` | (Claude Code) a direct edit of a protected file | use the command the message names |
| `Not inside an rs project` | no `.rs/state.yaml` above the working folder | run from the project root, or set the project up (rs-setup) |
