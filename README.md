# remote-sensing-skills

[![Tests](https://github.com/ninhhaidang/remote-sensing-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/ninhhaidang/remote-sensing-skills/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[Tiếng Việt](README.vi.md) · [Reference](docs/reference.md) · [Limits](docs/limits.md) · [Development](docs/development.md) · [Changelog](CHANGELOG.md)

## What is this?

A plugin for [Claude Code](https://claude.com/claude-code) with 16 skills that guide an agent through a remote sensing research project the way a careful researcher works: literature, plan, data, experiments, evaluation, writing.

It is not an image-processing toolbox. Your own code and the usual tools (GDAL, SNAP, Earth Engine, PyTorch…) still do the processing. These skills manage **how the work is done**: which plan was agreed, how each run differs from the last, which results beat the noise, whether validation data leaked, and which numbers may go into the paper.

An agent works fast, so research mistakes arrive fast too: choosing the metric after seeing results, calling a gain inside the noise an "improvement", letting validation data leak into training, typing a number into a table. The skills prevent these with files and scripts rather than reminders.

## Who is it for?

- PhD and master's students and researchers in remote sensing (optical, SAR, hyperspectral, thermal, LiDAR, UAV, InSAR…) who work with Claude Code.
- Projects with repeated experiments, where you need to know "what changed, what happened" and want results you can reproduce.
- People producing maps or data products who must report accuracy and area properly.

It is not for a one-off processing of a single scene, or if you do not use Claude Code.

## What skills are there?

**Eight workflow skills.** Each is one step, writes files, and stops if the previous step is not done.

| Skill | What it does | Writes |
|---|---|---|
| `rs-research` | From an idea, finds literature, data and methods; proposes 2–3 options; checks citations against CrossRef | `docs/research/` |
| `rs-setup` | Creates the project: folders, profile, scripts | `.rs/`, `CLAUDE.md` |
| `rs-plan` | Writes and locks the plan: questions, hypotheses, primary metric, coded runs (B1, H1, A1) | `docs/protocol.md` |
| `rs-data` | Prepares imagery and reference data; splits calibration, validation and test | `data/manifest.json`, `data/split.json`, `docs/data-card.md` |
| `rs-exp` | Runs one experiment: one run, one change, one verdict against the noise | `experiments/NNN-name/`, ledger, report |
| `rs-log` | Keeps the journal (notes, decisions, dead ends, lessons) and writes periodic summaries | `journal/` |
| `rs-ask` | Answers "where are we, what is best, what next" with sources; changes nothing | nothing |
| `rs-write` | Builds the list of claims from the ledger, then writes; reviews itself | `paper/claims.md`, `paper/review.md` |

**Eight knowledge skills.** The agent loads them when needed; you do not call them.

| Skill | Holds knowledge about |
|---|---|
| `rs-sensor` | 10 data types: SAR, multispectral, hyperspectral, thermal, LiDAR, UAV, DEM, passive microwave, altimetry, atmosphere. Products, preprocessing chain, common pitfalls |
| `rs-method` | 10 method families: deep learning, foundation models, classical ML, indices and thresholds, physical models, time series, change detection, object detection, InSAR, restoration. Baselines, parameters worth sweeping, failure modes |
| `rs-ref` | Reference data: field measurements, labels, existing maps, sampling design |
| `rs-stack` | Co-registration, common grid, resampling by data type, multi-sensor and multi-temporal stacking |
| `rs-valid` | Independent splits, metrics, map accuracy and area estimation |
| `rs-map` | Large-area maps: tiling, mosaicking, formats, metadata |
| `rs-track` | How the ledger, noise floor and verdicts are computed; how to present comparisons |
| `rs-diag` | Checklist for unexpected results, to use before fixing anything |

Sensor and method packs are loaded only when named in the project profile, so the agent does not read what it does not need.

## How to use it

Install (needs Claude Code and Python 3.8+; the scripts use the standard library only):

```text
/plugin marketplace add ninhhaidang/remote-sensing-skills
/plugin install remote-sensing-skills@remote-sensing-skills
```

Then, in your project folder, go in this order:

```text
rs-research ─► rs-setup ─► rs-plan ─► rs-data ─► ┌─ rs-exp ◄──► rs-diag ─┐ ─► rs-write
 (options)     (project)   (locked     (data)      └──────── loop ─────────┘     (paper)
                            plan)
```

| Step | Command | You get | To move on |
|---|---|---|---|
| 1 | `/rs-research <idea>` | Cited notes, 2–3 options (can be skipped) | |
| 2 | `/rs-setup` | Project skeleton and `.rs/config.yaml` | Valid profile |
| 3 | `/rs-plan` | `docs/protocol.md` with plan codes | You approve; the plan is locked |
| 4 | `/rs-data` | Data, manifest, split, data card | Files an experiment needs exist |
| 5 | `/rs-exp baseline B1` | Root run, ledger | A validation metric exists |
| 6 | `/rs-exp <change>`, repeat | Each time: one change, one verdict | |
| 7 | `/rs-write` | `paper/claims.md`, then the draft | Test set opened exactly once |

Start every session with `/rs-ask`. Along the way use `/rs-log` to record decisions and reasons; after 5–10 runs it prompts you for a summary.

After upgrading the plugin, refresh the scripts in each project with `python <plugin>/skills/rs-setup/scripts/rs_init.py --root . --refresh-bin`; the session-start hook reminds you.

### What the experiment loop looks like

The example below comes from the repository's test fixture (a fake model with synthetic scores). It only shows what the tooling prints.

```text
> /rs-exp try SAR input on top of the baseline

  Created 004-sar (single, H2) from 000-base: data.use_sar: false → true.
  Finished 004-sar: done; miou 0.7307 (Δ +0.03133 vs 000, better)

> /rs-exp and a slightly higher learning rate

  Finished 005-lr: done; miou 0.6989 (Δ -0.00041 vs 000, within-noise)
```

`within-noise` means "no measurable effect", not an improvement. The noise floor comes from three repeats of the baseline:

```text
Noise floor for miou: 0.0012 (2 × std of a difference between two runs, from 3 repeat run(s)).
```

## What it enforces

| Risk | How it is handled |
|---|---|
| Changing the question or metric after seeing results | The plan and primary metric are locked; changing them needs an unlock with a reason, written to the journal |
| Not knowing which change caused a result | Each run has a parent and changes one parameter |
| Noise read as improvement | The ledger compares with the noise floor: `better`, `worse` or `within-noise` |
| The agent typing or rounding numbers | A hook blocks edits to `metrics.json`, ledger and report; numbers are copied from script output |
| Leakage between training, validation and test | Splits by spatial or temporal block; the test set opens once, with your approval |
| Model metrics mistaken for map accuracy | Maps are assessed with a probability sample and area estimates (Olofsson et al. 2014) |
| Lost reasons and dead ends | An append-only journal with an index of open questions, decisions, dead ends |
| Citations that do not exist | Only sources that were opened are cited, each checked against CrossRef |

The hook is a guard rail against accidents, not a security boundary. Details: [docs/reference.md](docs/reference.md).

## Status (v0.5.0)

The scripts and hooks have 35 automated tests; CI runs them on Python 3.9 and 3.13. **No skill has been used with an agent on a real project yet**, and some Claude Code behaviours are unconfirmed. The knowledge packs are mostly general knowledge; each pack's *Review status* says what was checked against sources. Read [docs/limits.md](docs/limits.md) before relying on this for a paper.

## Cite and license

Cite as in [CITATION.cff](CITATION.cff). Released under the [MIT license](LICENSE).
