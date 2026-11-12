# Reference

## Skills

**Workflow skills** hold what to do, in what order, where to stop and what to write.

| Skill | Use it when | Invoked by | Writes |
|---|---|---|---|
| `rs-research` | You have an idea and need literature, data, methods | You and the agent | `docs/research/` |
| `rs-setup` | Creating the project | You only | `.rs/`, folder skeleton, `CLAUDE.md` |
| `rs-plan` | Writing and locking the research plan | You only | `docs/protocol.md` |
| `rs-data` | Preparing imagery and reference data | You and the agent | `data/manifest.json`, `docs/data-card.md` |
| `rs-exp` | Running an experiment or a processing run | You and the agent | `experiments/NNN-name/`, ledger, report |
| `rs-ask` | Asking about progress, next steps, results, reasons | You and the agent | Nothing (read only) |
| `rs-log` | Notes and periodic summaries | You and the agent | `journal/` |
| `rs-write` | Writing the paper | You only | `paper/claims.md`, `paper/review.md` |

**Knowledge skills** hold how to do it correctly. The agent loads them as needed; they do not appear in the command list.

| Skill | Covers |
|---|---|
| `rs-sensor` | Knowledge per data type, 10 packs |
| `rs-method` | Knowledge per method family, 10 packs |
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

rs-log : every skill writes to journal/ · a summary after every 5–10 runs
rs-ask : any time · start of every session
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
- **Each step writes files; the next step stops if they are missing.** `rs_check.py` does the checking.
- **Numbers come from scripts.** The agent does not compute, round or tabulate them.
- **Each run has a parent and changes one parameter.** Labelled exceptions: `sweep`, `bundle`, `repeat`, `probe`.
- **A difference below the noise floor is not an improvement.** The floor is twice the standard deviation of the difference between two runs, estimated from repeats or from seeds; run at least three repeats of the baseline before tuning.
- **The plan and the primary metric are locked before results exist.** Changing them needs `rs_state.py unlock-protocol --reason`, and the reason goes to the journal.
- **Validation is independent of calibration. The test set opens once, with your approval** (`rs_state.py open-test`).
- **The journal is append-only.**
- **The agent stops and asks before anything expensive or irreversible.**
- **Only sources that were opened are cited**, and each is checked with `rs_cite.py`.
- **Every `rs-ask` answer cites its source** and says whether it is recorded, inferred or general knowledge.

## The guard

The `rs_guard.py` hook blocks the agent from changing these directly:

| File | Valid way to change it |
|---|---|
| Existing files in `data/raw/` | None; new files may be added |
| `journal/` | `rs_journal.py` |
| `.rs/state.yaml` | `rs_state.py` |
| `.rs/bin/` | `rs_init.py --refresh-bin` |
| `run.json`, `metrics.json`, `test_metrics.json` of each run | `rs_run.py` and the project's evaluate script |
| `experiments/ledger.csv`, `REPORT.md`, `figures/` | `rs_ledger.py` |
| `docs/protocol.md` while locked | Unlock with a reason, edit, lock again |

It also blocks removing the folders that hold them (`data/`, `experiments/`, a run folder, `.rs/`). For Bash commands the check is a best-effort parse of the command line, so it is a guard rail against accidents, not a security boundary. Set `RS_GUARD_OFF=1` to disable it.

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
aoi, crs, paths, compute: ...
track:                         # locked together with the protocol
  primary_metric: miou
  higher_is_better: true
  noise: {}
  summary_every: 5
```

For example, `goal: application` makes map production and a map accuracy assessment mandatory, and `data_mode: public-benchmark` requires the official split.

## Project layout

```text
my-project/
├── CLAUDE.md                 # code conventions, reminder to start with /rs-ask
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
│   └── 007-name/             # config.yaml, run.json, metrics.json, log.txt, eval/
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
| Written by | Scripts, from each run's results | Every skill, and you through `/rs-log` |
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
