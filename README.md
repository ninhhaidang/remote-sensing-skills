# remote-sensing-skills

**Claude Code skills that keep a remote sensing research project honest, from idea to paper.**

[![Tests](https://github.com/ninhhaidang/remote-sensing-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/ninhhaidang/remote-sensing-skills/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[Tiếng Việt](README.vi.md) · [Reference](docs/reference.md) · [Limits](docs/limits.md) · [Development](docs/development.md) · [Changelog](CHANGELOG.md)

An agent can run experiments faster than you can read them, and that is the risk: it picks the metric after seeing the results, calls a gain inside the noise an "improvement", lets validation data leak into training, or types a number into a table. These skills make the agent work the way a careful researcher does, with files and scripts rather than reminders.

## What a session looks like

You plan once and lock the plan. After that, every change is one run, and the ledger says whether it beat the noise.

```text
> /rs-exp try SAR input on top of the baseline

  Created 004-sar (single, H2) from 000-base: data.use_sar: false → true.
  Why: SAR should help under cloud
  Finished 004-sar: done; miou 0.7307 (Δ +0.03133 vs 000, better)

> /rs-exp and a slightly higher learning rate

  Finished 005-lr: done; miou 0.6989 (Δ -0.00041 vs 000, within-noise)
```

The agent reports `within-noise` as "no measurable effect", not as a gain. The noise floor comes from three repeats of the baseline, and `REPORT.md` says so:

```text
Noise floor for miou: 0.0012 (2 × std of a difference between two runs, from 3 repeat run(s)).
```

The agent cannot write the numbers itself. A hook stops it:

```text
Blocked by remote-sensing-skills guard:
- experiments/004-sar/metrics.json: run.json and metrics files are written by scripts only
  (rs_run.py and the project's evaluate script). Numbers must come from scripts, not from the agent.
```

It also cannot change two things at once without saying so:

```text
error: a single run changes exactly one parameter (got 2). Use --kind bundle with --why for several changes
```

And every new session starts from the recorded state, not from memory:

```text
[recorded] stage exp; protocol locked 2026-11-12T23:00:18+07:00; test set not opened (.rs/state.yaml)
[recorded] best miou (validation): 004-sar = 0.7307 ± 0.0015, code H2 (experiments/004-sar/metrics.json)
[inferred] next: /rs-exp: plan codes without a finished run: A1
```

> These outputs come from the repository's test fixture, which trains a fake model with synthetic scores. They show what the tooling prints, not a real remote sensing result.

## What it enforces

| Risk | How it is handled |
|---|---|
| Changing the question or the metric after seeing results | The protocol and the primary metric are locked; changing them needs an unlock with a reason, written to the journal |
| Not knowing which change caused a result | Each run has a parent and changes one parameter; exceptions carry a label (`sweep`, `bundle`, `repeat`, `probe`) |
| Noise read as improvement | The ledger compares each change with a noise floor and prints `better`, `worse` or `within-noise` |
| Numbers typed or rounded by the agent | Metrics, ledger and report are written by scripts; the guard blocks direct edits |
| Leakage between training, validation and test | Splits by spatial or temporal block; the test set opens once, with your approval |
| Model metrics mistaken for map accuracy | Map accuracy and area estimates from a probability sample (Olofsson et al. 2014) |
| Lost reasons and dead ends | An append-only journal with an index of open questions, decisions, dead ends and lessons |
| Citations that do not exist | Only sources opened in the session are cited, and each is checked against CrossRef |

## Install

Needs Claude Code and Python 3.8 or later. The scripts use the standard library; PyYAML and matplotlib are used when installed.

```text
/plugin marketplace add ninhhaidang/remote-sensing-skills
/plugin install remote-sensing-skills@remote-sensing-skills
```

Then, in your project folder:

| Step | Command | Result |
|---|---|---|
| 1 | `/rs-research <idea>` | Cited notes and 2–3 candidate approaches (optional) |
| 2 | `/rs-setup` | Project skeleton, profile, scripts in `.rs/bin/` |
| 3 | `/rs-plan` | `docs/protocol.md` with coded plan (B1, H1, A1), then locked |
| 4 | `/rs-data` | Processed data, manifest, split, data card |
| 5 | `/rs-exp baseline B1` | First run, ledger and report |
| 6 | `/rs-exp <change>` | One change, one run, one verdict against the noise floor |
| 7 | `/rs-write` | `paper/claims.md` built from the ledger, then the draft |

Start every session with `/rs-ask`: it says where the project stands and what to do next.

After upgrading the plugin, refresh the scripts in each project: `python <plugin>/skills/rs-setup/scripts/rs_init.py --root . --refresh-bin`. The session-start hook reminds you when they are out of date.

## What is inside

Sixteen skills in two layers. Workflow skills hold the order of work (`rs-research`, `rs-setup`, `rs-plan`, `rs-data`, `rs-exp`, `rs-ask`, `rs-log`, `rs-write`). Knowledge skills hold how to do it correctly (`rs-valid`, `rs-ref`, `rs-stack`, `rs-map`, `rs-track`, `rs-diag`) and two sets of packs loaded only when named in the project profile:

- **Sensors (10):** SAR, multispectral, hyperspectral, thermal, LiDAR, UAV, DEM, passive microwave, altimetry, atmosphere.
- **Methods (10):** deep learning, foundation models, classical ML, indices and thresholds, physical models, time series, change detection, object detection, InSAR, restoration.

Every pack ends with a *Review status* that says what was checked against provider documents and what is general knowledge. Details, project layout and the guard rules are in [docs/reference.md](docs/reference.md).

## Status (v0.5.0)

The scripts and hooks are covered by 35 automated tests, and CI runs them on Python 3.9 and 3.13. **No skill has yet been used with an agent on a real project**, and several Claude Code behaviours are unconfirmed. Read [docs/limits.md](docs/limits.md) before relying on it for a paper.

## Cite and license

Cite as in [CITATION.cff](CITATION.cff). Released under the [MIT license](LICENSE).
