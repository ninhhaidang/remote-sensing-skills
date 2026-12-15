# Reference

## Skills

You do not need to call these by name: say what you want and the agent picks one (routing is in rs-ask). Steps need not come in order. `rs-lock` holds the three decisions that are yours: the agent asks and your plain yes confirms, or you type `/rs-lock`.

**Workflow skills** hold what to do, in what order, where to stop and what to write.

| Skill | Use it when | Writes |
|---|---|---|
| `rs-research` | You have an idea and need literature, data, methods | `docs/research/` |
| `rs-setup` | Creating the project (asks only for name, sensors, task) | `.rs/`, folder skeleton, `AGENTS.md` (and a `CLAUDE.md` that imports it) |
| `rs-plan` | Writing and locking the research plan; settles the rest of the profile | `docs/protocol.md` |
| `rs-data` | Preparing imagery and reference data, before or after the plan | `data/manifest.json`, `docs/data-card.md` |
| `rs-exp` | Running an experiment (a probe when there is no plan code) or a processing run that makes data or a product | `experiments/NNN-name/`, ledger, report |
| `rs-ask` | Asking about progress, next steps, results, reasons; routes requests to the right skill | Nothing (read only) |
| `rs-log` | Notes and periodic summaries (offered at a pause, never blocking) | `journal/` |
| `rs-write` | Writing the paper: early sections any time, results from the claims list | `paper/claims.md`, `paper/review.md` |
| `rs-lock` | **Your decisions:** lock the plan, amend it, open the test set once. The agent asks, you answer yes (or type `/rs-lock plan`, `/rs-lock amend <reason>`, `/rs-lock test [run]`) | `.rs/state.yaml`, journal |

**Knowledge skills** hold how to do it correctly. The agent loads them as needed.

| Skill | Covers |
|---|---|
| `rs-sensor` | 10 data types: SAR, multispectral, hyperspectral, thermal, LiDAR, UAV, DEM, passive microwave, altimetry, atmosphere. Products, preprocessing chain, common pitfalls |
| `rs-method` | 10 method families: deep learning, foundation models, classical ML, indices and thresholds, physical models, time series, change detection, object detection, InSAR, restoration. Baselines, parameters worth sweeping, failure modes |
| `rs-ref` | Reference data: field measurements, labels, existing maps, sampling |
| `rs-stack` | Co-registration, common grid, multi-sensor and multi-temporal stacking |
| `rs-valid` | Independent splits, metrics, map accuracy and area |
| `rs-map` | Large-area products: tiling, mosaicking, formats, metadata |
| `rs-track` | Ledger, noise floor, tables and per-parameter figures |
| `rs-diag` | Diagnosing unexpected results before changing anything |

### How they fit together

```text
idea
  │
rs-research ─► rs-setup ─► rs-plan ─► rs-data ─► ┌─ rs-exp ◄──► rs-diag ─┐ ─► rs-write
(options)     (project)   (locked     (data)      └──────── loop ─────────┘
                           plan)                          │
                                              ledger + tables + figures

rs-log : every skill writes to journal/ · a summary after every `summary_every` runs (default 5)
rs-ask : any time · routes what you say to the right skill
any order: rs-data and early rs-write sections need no locked plan
probes: rs-exp before a locked plan · recorded, never evidence
process runs: preprocessing, map export · recorded, no metrics
```

```text
rs-research ─► rs-sensor · rs-method
rs-data     ─► rs-sensor · rs-ref · rs-stack · rs-valid
rs-exp      ─► rs-method · rs-track · rs-valid · rs-map · rs-diag
rs-ask      ─► rs-track · rs-diag
rs-write    ─► rs-valid · rs-map
```

## Principles

- **Workflow and knowledge are separate.** Each piece of knowledge lives in one place.
- **Rules apply where results become evidence, not at every step.** Data, drafts of early sections and probes can come before the plan. Coded runs need a locked plan and data; claims and results need finished runs. `rs_check.py` does the checking.
- **Numbers come from scripts.** The agent does not compute, round or tabulate them.
- **Each run has a parent and changes one parameter.** Labelled exceptions: `sweep`, `bundle`, `repeat`, `probe`, `process`.
- **A difference below the noise floor is not an improvement.** The floor is twice the standard deviation of the difference between two runs, estimated from repeats or from seeds; one repeat of the baseline (or seeds) already gives verdicts, but they should rest on at least three.
- **The plan and the primary metric are locked before results exist, by you.** `lock-protocol`, `unlock-protocol` and `open-test` need a permit that records your own words: a plain yes to the request the agent just made (`rs_state.py ask`), or `/rs-lock …`. In Claude Code the UserPromptSubmit hook writes it from your message and the guard stops the agent from writing one. In other agents the agent records it with `rs_state.py permit … --quote "<your words>"`, which accepts only a plain yes to a pending request or the typed `/rs-lock` words. Any other answer means no. Your words and the reason for a change go to the journal.
- **Validation is independent of calibration. The test set opens once, when you confirm it.**
- **The journal is append-only.**
- **The agent carries the work forward on its own** and stops only for your decisions (rs-lock) and before anything expensive or irreversible.
- **Everything written is for people to read:** plain summaries at the top of the plan, data card and report; a README in every run folder; documents in your language.
- **Only sources that were opened are cited**, and each is checked with `rs_cite.py`.
- **Every `rs-ask` answer cites its source** and says whether it is recorded, inferred or general knowledge.

## Protected files

These change only through their command. In Claude Code the `rs_guard.py` hook blocks the agent from changing them directly; in other agents the project's `AGENTS.md` lists them, and `rs_check.py` catches an edited locked protocol, an edited `metrics.json` of a finished run (its sha256 is stored when the run closes) and test-set leaks.

| File | Valid way to change it |
|---|---|
| Existing files in `data/raw/` | None; new files may be added |
| `journal/` | `rs_journal.py` |
| `.rs/state.yaml` | `rs_state.py` |
| `.rs/bin/` | `rs_init.py --refresh-bin` |
| `run.json`, `metrics.json`, `test_metrics.json` of each run | `rs_run.py` and the project's evaluate script |
| `experiments/ledger.csv`, `REPORT.md`, `figures/`, each run's `README.md` | `rs_ledger.py` |
| `docs/protocol.md` while locked | An amendment you confirm (rs-lock) |
| `.rs/permit.json` (and, in Claude Code, running `rs_state.py permit` or `rs_prompt.py`) | Only you: a yes to the agent's request, `/rs-lock`, or `rs_state.py permit` in your own terminal; in other agents, the agent quoting your yes |

The guard also blocks removing the folders that hold them (`data/`, `experiments/`, a run folder, `.rs/`). For Bash commands the check is a best-effort parse of the command line, so it is a guard rail against accidents, not a security boundary. Set `RS_GUARD_OFF=1` to disable it.

## The project profile

Skills branch on `.rs/config.yaml`. Values are in English so the scripts can check them; the full definition is in [skills/rs-setup/references/profile.md](../skills/rs-setup/references/profile.md).

```yaml
sensors:      [sar, multispectral]
methods:      [deep-learning]
task:         segmentation     # classification | segmentation | detection | change | regression | deformation | restoration | retrieval | other
goal:         method           # method | application | data-product
data_mode:    self-prepared    # self-prepared | public-benchmark | cloud
temporal:     series           # single | bi | series
has_learning: true
language:     vi               # documents and reports; null = the language you write in
aoi, crs, paths, compute: ...
track:                         # locked together with the protocol
  primary_metric: miou
  higher_is_better: true
  noise: {}
  summary_every: 5
```

For example, `goal: application` makes map production and a map accuracy assessment mandatory, and `data_mode: public-benchmark` requires the official split. Other values are allowed (with a warning), and `goal`, `data_mode` and `temporal` can be lists, e.g. `data_mode: [cloud, self-prepared]`.

In a folder that already holds code, setup (`rs_init.py --adopt`) adds only `.rs/`, `docs/`, `experiments/`, `journal/` and `paper/`. Runs then call the project's own command with the run's values filled in: `rs_run.py exec 7 --metrics out/metrics.json -- python train.py --lr {train.lr} --out {run_dir}`.

## Project layout

The standard layout (an adopted codebase keeps its own and gets only the rs folders):

```text
my-project/
├── AGENTS.md                 # rules for any agent: session start, confirmations, protected files, code layout
├── CLAUDE.md                 # one line, @AGENTS.md, for Claude Code
├── .rs/
│   ├── config.yaml           # project profile
│   ├── state.yaml            # stage, protocol lock, test set opened or not
│   └── bin/                  # rs_check, rs_state, rs_run, rs_ledger, rs_journal, rs_status, rs_query, rs_accuracy, rs_cite
├── docs/
│   ├── research/             # ideas, literature, options
│   ├── protocol.md           # questions, metric, coded plan (H1, B1, A1)
│   ├── data-card.md
│   └── accuracy.md           # map accuracy assessment (goal application or data-product)
├── configs/                  # data/ · method/ · exp/ (every parameter lives here)
├── src/rsproj/               # data/ · methods/ · validation/ · viz/
├── scripts/                  # preprocess, run, evaluate, predict
├── notebooks/                # explore/ · analysis/ · figures/
├── tests/
├── data/
│   ├── raw/                  # add only, never modified
│   ├── proc/ · stack/ · ref/
│   ├── manifest.json
│   └── split.json
├── experiments/
│   ├── ledger.csv            # rebuilt from the run folders
│   ├── REPORT.md             # tables and per-parameter figures
│   ├── figures/
│   └── 007-name/             # config.yaml, run.json, metrics.json, log.txt, README.md, eval/
├── products/                 # maps and outputs, each with a <name>.meta.json
├── journal/
│   ├── INDEX.md              # open questions, decisions, dead ends, lessons (generated)
│   └── 2026-11-12.md
└── paper/                    # claims.md, review.md, figures/
```

## Ledger and journal

| | Experiment ledger | Research journal |
|---|---|---|
| Answers | What changed and what happened | Why it was tried and what was learned |
| Form | Tables, figures | Dated text |
| Written by | Scripts, from each run's results | Every skill, and you by asking (rs-log) |
| Holds | Parent run, changed parameter, old and new value, metric, difference, noise floor, verdict, compute hours | What was done, observed, decided, and what is next |

The run folders are the only source of truth. `ledger.csv`, `REPORT.md` and the figures can be deleted and rebuilt at any time with `rs_ledger.py report`.

## Knowledge packs

Each pack is one file in the `references/` folder of `rs-sensor` or `rs-method`, with the same structure, and is loaded only when named in the profile.

| `rs-sensor` | `rs-method` |
|---|---|
| SAR (intensity, polarimetry, interferometry) | Deep learning |
| Multispectral | Foundation models |
| Hyperspectral | Classical ML |
| Thermal | Indices and thresholds |
| LiDAR | Physical and semi-empirical models |
| UAV and aerial | Time series |
| DEM and terrain | Change detection |
| Passive microwave | Object detection |
| Altimetry | InSAR |
| Atmosphere | Image restoration |

To add a sensor or a method, copy `_template.md` in the matching `references/` folder, then add the pack name to `KNOWN_SENSORS` or `KNOWN_METHODS` in `skills/rs-setup/scripts/rslib.py` and to the table in that skill's `SKILL.md`. A test fails if they disagree.
