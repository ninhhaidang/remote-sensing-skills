---
name: rs-setup
description: Create a remote sensing research project — folder skeleton, project profile (.rs/config.yaml), state, journal, experiment ledger, runtime scripts in .rs/bin and the agent rules in AGENTS.md. Use when the user asks to set up, initialise or scaffold an rs project, or wants to start working on a remote sensing study in a folder that has no .rs/ yet.
compatibility: Python 3.8+; scripts use the standard library only (PyYAML and matplotlib are used when installed).
metadata:
  version: "1.5"
  last-reviewed: "2026-12-15"
---

# rs-setup: create the project

Creates the project that every other rs skill works in. The profile written here decides how the
other skills branch, so get it right with the user rather than guessing.

Scripts live in the `scripts/` folder next to this SKILL.md. Below, `INIT` means
`python <this skill's folder>/scripts/rs_init.py`. It copies the runtime scripts from the other
rs skills, so every `rs-*` skill must be installed side by side in the same skills folder
(`npx skills add` and the Claude Code plugin both do that); if one is missing, INIT says which.

## Steps

1. **Is it already a project?** If `.rs/state.yaml` exists in the target folder (default: current
   directory), stop. Tell the user it is set up, show `python .rs/bin/rs_status.py`, and offer:
   edit `.rs/config.yaml` directly. (After the skills are upgraded, `rs_status.py` says
   `.rs/bin is from … but the installed skills are …` and prints the refresh command, `INIT --root . --refresh-bin`;
   the Claude Code plugin's session-start hook runs it itself.) Never re-create a project over an existing one.

2. **Collect the profile.** Read `docs/research/` first if it exists (written by `rs-research`) and
   pre-fill what it settles, and take what the user already said. Needed now: `name` (default:
   the folder name), `sensors`, `task`. Ask only for those that are still unknown, in one short
   question; when the conversation already makes them clear, do not ask at all. Also record `methods`, `goal`, `data_mode`, `temporal`, `has_learning` when the user
   gave or clearly implied them, but do not ask for them now: they are settled in rs-plan, and
   `rs_check` asks for them before the protocol is locked. Fields and their effects are in
   [references/profile.md](references/profile.md). Do not invent values; leave unknown ones out
   (they stay null). A value outside the listed ones is fine when it fits the study better (it
   only gives a warning), and `goal`, `data_mode`, `temporal` take a comma list when several apply.

   **Existing code?** If the folder already holds the user's code (training or processing
   scripts, configs, a package), add `--adopt`: only `.rs/`, `docs/`, `experiments/`, `journal/`
   and `paper/` are added, the code keeps its layout, and AGENTS.md explains running the project's
   own command with `rs_run.py exec` and `{key.path}` placeholders. Find its entry point and
   config (or the options its command takes) and say in the hand-over how the first run will be
   launched. Never move or restructure the user's code.

3. **Create.** Setting up only adds folders and files and never overwrites one, so do it without
   asking. Add `--git` only if the user asked for a repository. Flags (`--dry-run` previews):

   ```
   INIT --root <folder> --name <name> --sensors sar,multispectral --task segmentation \
        [--methods deep-learning] [--goal method] [--data-mode self-prepared] [--temporal series] \
        [--has-learning true] [--crs EPSG:32648] [--primary-metric miou] [--adopt] [--git] \
        [--project-hooks]
   ```

   `--project-hooks` (Claude Code only) writes the guard, session-start and prompt hooks into
   `.claude/settings.json`, so the project has them in Claude Code without the plugin. It copies
   `hooks/` from the plugin install or a clone of the repository, so run INIT from there; from a
   plain skills install it refuses before creating anything. With the plugin installed, its own
   hooks already apply; other harnesses work without hooks.

4. **Verify.** The script ends with `rs_check.py setup`. If anything is `[MISSING]`, fix
   `.rs/config.yaml` with the user and re-run `python .rs/bin/rs_check.py setup`. A warning that
   some fields are not set yet is expected.

5. **Hand over.** Tell the user, in two or three sentences of plain language: where the project
   is, and the ways on, in any order: plan the study, prepare the data, or explore first with a
   few quick runs (those are probes: fine for learning, never cited in the paper). They can just
   say what they want; no command is needed. When a decision has to be fixed (locking the plan,
   amending it, opening the test set) you will ask and a plain yes confirms it. If a sensor or
   method has no knowledge pack yet, say so.

## What gets created

| Path | Purpose | Changed by |
|---|---|---|
| `.rs/config.yaml` | project profile | user, freely |
| `.rs/state.yaml` | stage, protocol lock, test-set status, summary counter | `.rs/bin/rs_state.py` only |
| `.rs/bin/` | runtime scripts copied from the installed skills; `VERSION` and `SOURCE` say from which | `rs_init.py --refresh-bin` |
| `AGENTS.md` | project rules for any agent (appended inside markers if the file exists) | user |
| `CLAUDE.md` | one line, `@AGENTS.md`, so Claude Code reads the same rules | user |
| `journal/` | append-only journal + generated `INDEX.md` | `.rs/bin/rs_journal.py` |
| `experiments/ledger.csv` | generated ledger | `.rs/bin/rs_ledger.py` |
| `configs/`, `src/rsproj/`, `scripts/`, `notebooks/`, `tests/`, `data/`, `products/`, `paper/`, `docs/research/` | project skeleton | user and agent |

`rs_init.py` never overwrites an existing file except `.rs/bin/*` with `--refresh-bin`. It is safe to
re-run to restore missing folders; add `--adopt` again for an adopted project, or the standard
skeleton is created inside its code. If `AGENTS.md` or `CLAUDE.md` already holds the rs block (projects
made with earlier versions have it in `CLAUDE.md`, which agents other than Claude Code do not read),
it is kept; to move it, cut the block from `CLAUDE.md` and re-run INIT (with `--adopt` if adopted). Other harnesses with their own file name (e.g. Gemini CLI's `GEMINI.md`) need one line
importing `AGENTS.md`, or the harness set to read `AGENTS.md`.

## Runtime scripts (installed in `.rs/bin/`)

| Script | Owner skill | Use |
|---|---|---|
| `rs_check.py <step>` | rs-setup | are the files a step needs present and valid? exit 1 if not |
| `rs_state.py` | rs-setup | `show`, `set-stage`; `ask` (request the user's confirmation); `lock-protocol`, `unlock-protocol --reason`, `open-test` (need it) |
| `rs_run.py` | rs-exp | create, execute and close runs |
| `rs_ledger.py` | rs-track | rebuild `ledger.csv`, `REPORT.md`, figures |
| `rs_journal.py` | rs-log | append entries, summaries, index |
| `rs_status.py`, `rs_query.py` | rs-ask | read-only status and questions |
| `rs_accuracy.py` | rs-valid | map accuracy and area estimates from a stratified sample |
| `rs_cite.py` | rs-research | check references against CrossRef (needs network) |

They need only the Python standard library (PyYAML is used when installed; matplotlib for figures).
