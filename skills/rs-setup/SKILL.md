---
name: rs-setup
description: Create a remote sensing research project — folder skeleton, project profile (.rs/config.yaml), state, journal, experiment ledger, runtime scripts in .rs/bin and CLAUDE.md. Use only when the user asks to set up, initialise or scaffold an rs project.
disable-model-invocation: true
argument-hint: "[project folder]"
compatibility: Python 3.8+; scripts use the standard library only (PyYAML and matplotlib are used when installed).
metadata:
  version: "1.1"
  last-reviewed: "2026-11-12"
---

# rs-setup: create the project

Creates the project that every other rs skill works in. The profile written here decides how the
other skills branch, so get it right with the user rather than guessing.

Scripts live in this skill's `scripts/` directory (the "base directory" shown when the skill loads).
Below, `INIT` means `python <base>/scripts/rs_init.py`.

## Steps

1. **Is it already a project?** If `.rs/state.yaml` exists in the target folder (default: current
   directory), stop. Tell the user it is set up, show `python .rs/bin/rs_status.py`, and offer:
   edit `.rs/config.yaml` directly, or `INIT --root . --refresh-bin` to update `.rs/bin` after a
   plugin upgrade. Never re-create a project over an existing one.

2. **Collect the profile.** Read `docs/research/` first if it exists (written by `rs-research`) and
   pre-fill what it settles. Then ask the user for everything that is still open, in one round
   (use the question tool when available). Fields and their effects are in
   [references/profile.md](references/profile.md). Required: `name`, `sensors`, `methods`, `task`,
   `goal`, `data_mode`, `temporal`, `has_learning`. Optional now: `crs`, `primary metric` (usually
   fixed in `/rs-plan`), AOI. Do not invent values the user did not give or imply; leave optional
   ones null.

3. **Show the plan.** Run `INIT --root <folder> <flags> --dry-run` and show the user the profile
   values and the folders that will be created. Ask before writing. Ask also whether to
   `git init` (`--git`) when the folder is not a repository.

4. **Create.** Run the same command without `--dry-run`. Flags:

   ```
   INIT --root <folder> --name <name> --sensors sar,multispectral --methods deep-learning \
        --task segmentation --goal method --data-mode self-prepared --temporal series \
        --has-learning true [--crs EPSG:32648] [--primary-metric miou] [--git] [--project-hooks]
   ```

   `--project-hooks` writes the guard and session-start hooks into `.claude/settings.json`. Use it
   only when the project will be used without this plugin installed; with the plugin, its own hooks
   already apply and the project hooks would run twice.

5. **Verify.** The script ends with `rs_check.py setup`. If anything is `[MISSING]`, fix
   `.rs/config.yaml` with the user and re-run `python .rs/bin/rs_check.py setup`.

6. **Hand over.** Tell the user, in two or three sentences: where the project is, that every
   session starts with `/rs-ask`, and that the next step is `/rs-plan` (write and lock
   `docs/protocol.md`). If a sensor or method has no knowledge pack yet, say so.

## What gets created

| Path | Purpose | Changed by |
|---|---|---|
| `.rs/config.yaml` | project profile | user, freely |
| `.rs/state.yaml` | stage, protocol lock, test-set status, summary counter | `.rs/bin/rs_state.py` only |
| `.rs/bin/` | runtime scripts copied from the plugin | `rs_init.py --refresh-bin` |
| `CLAUDE.md` | project rules for the agent (appended inside markers if the file exists) | user |
| `journal/` | append-only journal + generated `INDEX.md` | `.rs/bin/rs_journal.py` |
| `experiments/ledger.csv` | generated ledger | `.rs/bin/rs_ledger.py` |
| `configs/`, `src/rsproj/`, `scripts/`, `notebooks/`, `tests/`, `data/`, `products/`, `paper/`, `docs/research/` | project skeleton | user and agent |

`rs_init.py` never overwrites an existing file except `.rs/bin/*` with `--refresh-bin`. It is safe to
re-run to restore missing folders. `.rs/bin/VERSION` names the plugin version the scripts were
copied from; the session-start hook says when it differs from the installed plugin, and
`INIT --root . --refresh-bin` brings the project up to date.

## Runtime scripts (installed in `.rs/bin/`)

| Script | Owner skill | Use |
|---|---|---|
| `rs_check.py <step>` | rs-setup | are the files a step needs present and valid? exit 1 if not |
| `rs_state.py` | rs-setup | `show`, `set-stage`, `lock-protocol`, `unlock-protocol --reason`, `open-test` |
| `rs_run.py` | rs-exp | create, execute and close runs |
| `rs_ledger.py` | rs-track | rebuild `ledger.csv`, `REPORT.md`, figures |
| `rs_journal.py` | rs-log | append entries, summaries, index |
| `rs_status.py`, `rs_query.py` | rs-ask | read-only status and questions |
| `rs_accuracy.py` | rs-valid | map accuracy and area estimates from a stratified sample |
| `rs_cite.py` | rs-research | check references against CrossRef (needs network) |

They need only the Python standard library (PyYAML is used when installed; matplotlib for figures).
