# remote-sensing-skills

[![Tests](https://github.com/ninhhaidang/remote-sensing-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/ninhhaidang/remote-sensing-skills/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[Tiếng Việt](README.vi.md) · [Getting started](docs/guide.md) · [Reference](docs/reference.md) · [Limits](docs/limits.md) · [Development](docs/development.md) · [Changelog](CHANGELOG.md)

## What is this?

17 [Agent Skills](https://agentskills.io) that guide an AI agent (Claude Code, Codex, Cursor, Gemini CLI, Copilot and others) through a remote sensing research project the way a careful researcher works: literature, plan, data, experiments, evaluation, writing.

It is not an image-processing toolbox. Your own code and the usual tools (GDAL, SNAP, Earth Engine, PyTorch…) still do the processing. These skills manage **how the work is done**: which plan was agreed, how each run differs from the last, which results beat the noise, whether validation data leaked, and which numbers may go into the paper.

An agent works fast, so research mistakes arrive fast too: choosing the metric after seeing results, calling a gain inside the noise an "improvement", letting validation data leak into training, typing a number into a table. The skills prevent these with files and scripts rather than reminders.

## Who is it for?

- PhD and master's students and researchers in remote sensing (optical, SAR, hyperspectral, thermal, LiDAR, UAV, InSAR…) who work with an AI coding agent.
- Projects with repeated experiments, where you need to know "what changed, what happened" and want results you can reproduce.
- People producing maps or data products who must report accuracy and area properly.

It is not for a one-off processing of a single scene.

## What skills are there?

You do not need to know them, and there is no command to remember. Say what you want in your own words, in any order: the agent picks the step, does it, and moves on to the next. It asks you only to fix a decision (lock the plan, change it, open the test set), where a plain "yes" confirms, and before something expensive (a long run, a large download, a full-area map).

| You say something like | What happens | Written to |
|---|---|---|
| "I want to map rice with Sentinel-1, what has been done?" | Literature, data and methods; 2–3 options with checked citations | `docs/research/` |
| "Set up a project here" | Folders and profile. Asks only for name, sensors and task. In a folder that already has your code, it keeps your layout and runs your own scripts | `.rs/`, `AGENTS.md` |
| "Try a quick U-Net run" | Runs it. Before a plan exists it is a *probe*: fine for learning, never cited in the paper | `experiments/NNN-name/` |
| "Let's plan this properly" | A full draft: questions, hypotheses, the metric that decides, coded runs, with its own choices marked *(proposed)* | `docs/protocol.md` |
| "Lock it" / "yes" when asked | You fix the plan. The same for changing it later or opening the test set once. Typing `/rs-lock plan`, `/rs-lock amend <reason>` or `/rs-lock test` also works | `.rs/state.yaml`, journal |
| "Prepare the data" (before or after the plan) | Imagery, reference data, the calibration/validation/test split. Preprocessing and map export can be recorded as *process* runs | `data/`, `docs/data-card.md` |
| "Try SAR on top of the baseline" | One run, one change, a verdict against the noise. The baseline's noise repeats run on their own when cheap | experiment folder with its own README, ledger, report |
| "Note that we drop the lr idea" | A journal entry (decision, dead end, lesson…) | `journal/` |
| "Where are we? What next?" | Status and a suggested next step, with sources; changes nothing | — |
| "Draft the study area and methods" | Sections that need no results, any time | `paper/` |
| "Write the results section" | A claims list tied to runs first, then the text, then a self-review | `paper/` |

Behind these are 9 workflow skills and 8 knowledge skills (sensors, methods, reference data, stacking, validation, maps, tracking, diagnosis) that load on their own. The list is in [docs/reference.md](docs/reference.md). Where the agent lets you call a skill by name (`/rs-exp` in Claude Code), that works as a shortcut.

## How to use it

Install all 17 skills together (needs Python 3.8+; the scripts use the standard library only). In Claude Code, as a plugin, which adds the safety hooks:

```text
/plugin marketplace add ninhhaidang/remote-sensing-skills
/plugin install remote-sensing-skills@remote-sensing-skills
```

In any other agent that reads Agent Skills, with the [skills CLI](https://github.com/vercel-labs/skills) (it asks which agents to install for), or by copying every folder in `skills/` into the agent's skills folder:

```text
npx skills add ninhhaidang/remote-sensing-skills
```

Step-by-step instructions, per agent: [docs/guide.md](docs/guide.md).

Then open your agent in your project folder and talk. Each session opens with a short status and a suggested next step. Two ways to start:

- **Explore first.** Set up and try things right away. Every run is recorded, but runs made before a plan are probes and never count as evidence.
- **Plan first.** The agent drafts the plan and asks whether to lock it; you say yes. Then it prepares the data (if not done yet) and runs the baseline and the coded runs. Only these feed the paper.

Most projects do a bit of the first, then the second. Everything it writes is meant to be read by people: the plan and the data card open with a short plain summary, every experiment folder has a README saying what changed, why and what came of it, `experiments/REPORT.md` starts with an *In short* section, and documents are written in your language (`language` in `.rs/config.yaml`). A probe that looks promising is re-run under the plan before it can be claimed. After an upgrade the project's scripts refresh at the next session (in Claude Code by themselves; elsewhere the agent runs the command the status prints).

### What a session looks like

The numbers below come from the repository's test fixture (a fake model with synthetic scores).

```text
> where are we?

  Plan locked, data ready, baseline done with mIoU 0.6993. Noise estimated from 3 repeats.
  Next: test SAR input (H2). Go ahead?

> yes, and also try a slightly higher learning rate

  Adding SAR raised mIoU to 0.7307 (+0.031 over the baseline), beyond the noise [better].
  The higher learning rate gave 0.6989: no measurable effect [within-noise].
```

"No measurable effect" is not an improvement, even when the number went up. The noise floor comes from three repeats of the baseline:

```text
Noise floor for miou: 0.0012 (2 × std of a difference between two runs, from 3 repeat run(s)).
```

## What it enforces

| Risk | How it is handled |
|---|---|
| Changing the question or metric after seeing results | The plan and primary metric are locked when you confirm; only your confirmation can change them, and the reason goes to the journal. With the Claude Code plugin only your own message grants it, so the agent cannot lock, unlock or open the test set itself; in other agents it records your yes in your words, kept in the journal |
| Not knowing which change caused a result | Each run has a parent and changes one parameter |
| Exploration passed off as a result | Runs without a plan code are probes; they never enter the claims list |
| Noise read as improvement | The ledger compares with the noise floor: `better`, `worse` or `within-noise` |
| The agent typing or rounding numbers | Numbers are copied from script output; a finished run's edited `metrics.json` is caught, and in Claude Code a hook blocks the edit |
| Leakage between training, validation and test | Splits by spatial or temporal block; the test set opens once, with your approval |
| Model metrics mistaken for map accuracy | Maps are assessed with a probability sample and area estimates (Olofsson et al. 2014) |
| Lost reasons and dead ends | An append-only journal with an index of open questions, decisions, dead ends |
| Citations that do not exist | Only sources that were opened are cited, each checked against CrossRef |

These are guard rails against accidents, not a security boundary. In Claude Code, hooks also block direct edits to evidence files and record your yes themselves; in other agents the agent follows the same rules from the project's `AGENTS.md`, and the scripts catch what they can after the fact. Details: [docs/reference.md](docs/reference.md), [docs/limits.md](docs/limits.md).

## Status (v0.8.1)

The scripts and hooks have 50 automated tests; CI runs them on Python 3.9 and 3.13. The skills have been used on many real remote sensing projects, in Claude Code and in other agents (Antigravity, Codex, Hermes Agent, OpenClaw, OpenBot…). Some Claude Code behaviours are unconfirmed. The knowledge packs are mostly general knowledge; each pack's *Review status* says what was checked against sources. Read [docs/limits.md](docs/limits.md) before relying on this for a paper.

## Cite and license

Cite as in [CITATION.cff](CITATION.cff). Released under the [MIT license](LICENSE).
