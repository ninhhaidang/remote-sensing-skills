# Changelog

## 0.8.1 — 2026-12-15

Fixes from a review of every document against the scripts.

- A finished run's metrics stay as they were: `rs_run.py finish --metrics` on a closed run no longer copies the file before refusing, and `exec --metrics` refuses a file older than the run's start (an earlier run's output).
- Locking the plan needs `track.primary_metric` (before, setting it after the lock forced an amendment).
- The test set opens only for a coded run, not a probe or process run.
- `rs_init.py --project-hooks` from a plain skills install refuses before creating anything.
- Docs for agents: how to write `test_metrics.json` (run contract); keep the word `Plan` in the plan heading when translating, or band names become plan codes; a probe needs neither `--code` nor `--kind`; `--slug` and `--code` added where commands lacked them; quote only the answer to the question asked; `$rs-lock` in Codex; the `error` result of `rs_cite.py`; rs-valid and rs-lock agree on who opens the test set.
- Docs for people: without the plugin's hooks the agent records your yes itself (README, guide, limits); Gemini CLI needs a line pointing to `AGENTS.md`; plan codes explained; re-running `rs_init.py` on an adopted project needs `--adopt`; Vietnamese wording.
- Tests: 50.

## 0.8.0 — 2026-12-15

Works in any agent that reads Agent Skills, not only Claude Code; clearer instructions for the agent and a getting-started guide for people.

- **Any agent.** Frontmatter keeps only the Agent Skills standard's fields (`argument-hint` and `user-invocable` removed). Skills name each other by name, not slash command. Install with `npx skills add ninhhaidang/remote-sensing-skills` or by copying `skills/` into the agent's skills folder; the Claude Code plugin still works as before and adds the hooks.
- **Confirmation without hooks.** After the user's plain yes to `rs_state.py ask`, an agent without the prompt hook records it with `rs_state.py permit <step> --quote "<their words>"`. The script accepts only a plain yes to a pending request, or the typed `/rs-lock` words, and the journal entry of the lock, amendment or test opening keeps the quote. In Claude Code the guard still blocks the agent from recording a permit, so there the hook stays the only path.
- **Checks that do not need the guard.** A finished run's `metrics.json` is hashed when it closes; `rs_check.py` reports it if it changes later.
- **`AGENTS.md`.** `rs-setup` writes the project rules to `AGENTS.md`, read by most agents, and a `CLAUDE.md` holding `@AGENTS.md`. The rules now cover session start, the confirmation steps, and which command changes each protected file. Projects whose `CLAUDE.md` already has the rules keep them.
- **Any skills folder.** `rs_init.py` copies the runtime scripts from the sibling skill folders, so it works from `.agents/skills/`, `~/.claude/skills/` and the like, and writes `.rs/bin/SOURCE`. `rs_status.py` then says when the installed skills are newer than `.rs/bin` and prints the refresh command (the session-start hook still refreshes it by itself in Claude Code).
- **Docs.** New `docs/guide.md` and `docs/guide.vi.md`: install per agent, first session, what to say, decisions, where to look, FAQ. New `skills/rs-ask/references/operating.md` for agents: the model, what each step needs, where each fact lives, a run's life, hook vs. no hook, and what every script refusal means and what to do. README, reference and limits updated.
- Tests: 46 (quoted confirmation, edited metrics, skills installed in any folder, `rslib.VERSION` agrees with the plugin).

## 0.7.0 — 2026-12-14

More flexible and easier to use: steps in any order, a plain "yes" instead of a command, the
user's own codebase as it is. The rules still apply where results become evidence.

- **A plain yes confirms a decision.** The agent runs `rs_state.py ask plan | amend "<reason>" |
  test NNN` (which checks the step can be taken) and asks; when the user's next message is a short
  yes ("ok", "đồng ý", "yes, lock it"), the UserPromptSubmit hook records the permit. Any other
  answer cancels the request. `/rs-lock` still works. rs-lock can now be loaded by the agent (its
  scripts still refuse without the user's permit), and its steps run after either kind of
  confirmation.
- **Steps in any order.** rs-data runs before the plan is locked (the split is designed with
  rs-valid and becomes part of the plan at the lock); rs-write drafts introduction, study area,
  data and methods at any time, and only claims and results wait for `rs_check.py write`.
- **Existing codebases.** `rs_init.py --adopt` adds only `.rs/`, `docs/`, `experiments/`,
  `journal/` and `paper/`, and writes a CLAUDE.md section on running the project's own command.
  `rs_run.py exec` fills `{key.path}` placeholders from the run's `config.yaml`
  (`python train.py --lr {train.lr}`), and `exec`/`finish --metrics <file>` copies metrics written
  elsewhere into the run folder (also fixes `finish` for runs made elsewhere, whose metrics the
  guard kept the agent from copying in).
- **`process` runs** for preprocessing, InSAR processing and map export: done without
  `metrics.json`, no plan needed, never compared; shown as *processing* in the report.
- **Sweeps before a plan:** `rs_run.py sweep` without `--code` makes one probe per value.
- **Quieter probes:** creating a probe before the plan prints one line instead of every missing item.
- **New config keys in a run:** `--change +train.warmup=5` adds a setting the parent config does
  not have; a plain `--change` to a missing key is still refused (typo guard) and suggests the `+`.
- **Open profile values.** `task`, `goal`, `data_mode` and `temporal` accept other values with a
  warning instead of blocking, and `goal`, `data_mode`, `temporal` can be lists
  (`data_mode: [cloud, self-prepared]`); every matching rule applies.
- Existing projects keep their CLAUDE.md, whose rs section still says to type `/rs-lock` (which
  still works). To get the new text, delete the block between the `rs-skills` markers and re-run
  `rs_init.py --root .` (with `--adopt` for an adopted project, or the standard skeleton is created
  inside its code).

- **Evals run with a real agent.** `python evals/run_evals.py` builds each case's fixture state,
  runs `claude -p` with only this plugin loaded and has a judge model grade `expect` / `must_not`.
  `evals/fixtures/protocol.md` is a complete drafted protocol for the fixtures.
- **Fewer stops to ask** (found by the evals). rs-plan drafts the protocol even when the area or
  reference data are unknown, marking them *(to confirm)*; the project CLAUDE.md tells the agent
  to write records itself, to route surprising results to rs-diag, to draft amendments in
  `docs/protocol-amendment.md` before `/rs-lock amend`, and to cite only sources it opened.
  rs-research hands over in plain words and does not use numbers from search snippets.
- `/rs-lock` checked in a real Claude Code session (docs/limits.md). CI pinned to ubuntu-24.04
  for Python 3.9.

## 0.6.0 — 2026-11-16

Simpler to use: say what you want, explore before planning, rigour where it matters (the paper).
Existing projects need nothing: `.rs/bin` refreshes itself at the next session.

- **No commands to remember.** rs-ask routes plain requests to the right skill; rs-setup,
  rs-plan and rs-write can now be started by the agent (approval is still required to lock the
  protocol, open the test set, or do anything expensive or irreversible). The session-start
  message no longer asks for `/rs-ask` first.
- **Explore first.** A run created without `--code` (and without `--kind`) is a probe. Before a
  protocol is locked, rs-exp goes ahead with probes instead of sending the user to `/rs-plan`.
  Probes stay out of comparisons and are never evidence in rs-write; a promising one is re-run
  under a plan code. A locked protocol with missing data still stops coded runs.
- **Lighter setup.** Only `name`, `sensors` and `task` are needed at setup. `methods`, `goal`,
  `data_mode`, `temporal` and `has_learning` stay null until known; `rs_check.py data` and
  `rs_state.py lock-protocol` require them. New projects no longer get template defaults for
  fields the user did not give.
- **Fewer chores.** The session-start hook refreshes `.rs/bin` when the plugin version changed.
  The journal summary is offered at a pause and never blocks the next run. Noise repeats are
  suggested once, not insisted on.
- **The user decides with one command, `/rs-lock`.** New user-only skill rs-lock:
  `/rs-lock plan` locks the protocol, `/rs-lock amend <reason>` changes it, `/rs-lock test [run]`
  opens the test set. A new UserPromptSubmit hook (`hooks/rs_prompt.py`) records a 30-minute
  permit in `.rs/permit.json` when the user types it; `lock-protocol`, `unlock-protocol` and
  `open-test` refuse without one, and the guard blocks the agent from writing a permit.
  `open-test --approved-by` is now optional. rs-plan drafts the whole protocol (own choices marked
  *(proposed)*) and amendments go to `docs/protocol-amendment.md`.
- **More automatic.** Setup no longer waits for a dry-run approval; rs-research asks at most one
  question; small free downloads start without asking; baseline noise repeats start on their own
  when cheap; the journal summary is written at a pause; rs-write picks the story itself.
- **Plain-language reports.** Results are said in plain words with the script's verdict word in
  brackets; plan codes and run kinds are mentioned only when they help.
- **Readable outputs.** Every run folder gets a generated `README.md` (what changed, why, result
  in plain words); `REPORT.md` opens with an *In short* section and a verdict legend; the protocol
  and data card templates open with a plain summary; new optional `language` in the profile for
  documents written to the user.
- README (en, vi) rewritten around what you say and what happens; the full skill tables moved to
  `docs/reference.md`.

## 0.5.0 — 2026-11-12

Whole-repository review: script and guard fixes, a stricter noise floor, pack corrections.
Projects created with an earlier version: run `rs_init.py --root . --refresh-bin`.

- **Noise floor redefined** as 2 × the standard deviation of the difference between two runs:
  2 × √2 × pooled std for repeats, 2 × √(s_a²/n_a + s_b²/n_b) for seeds. The repeat-based floor
  is 1.41 times larger than before, so some earlier `better`/`worse` verdicts become
  `within-noise`. `REPORT.md` and `rs_status.py` say how many repeats the floor rests on and
  ask for at least three; rs-exp and rs-plan now agree on that number.
- **Metric locked with the protocol**: `lock-protocol` records `track.primary_metric`,
  `higher_is_better` and `noise`; changing them afterwards blocks `rs_check.py` until an
  `unlock-protocol --reason` and a new lock. Projects locked before 0.5.0 are not checked
  until they are locked again.
- `rs_run.py`: a half-written `metrics.json` no longer leaves a run stuck in `running`; a sweep
  is checked as a whole before any run is created; floats are written so that PyYAML also reads
  a number (`3e-4` → `0.0003`); parent ids are correct beyond run 999.
- Plan codes are read only from the protocol's "Plan" section when it has one, so a band table
  (`| B8 | NIR |`) no longer defines codes.
- Guard: copying or moving a new file into `data/raw/` is allowed; removing `data/`,
  `experiments/`, a run folder or `.rs/` is blocked; `cd` is followed; `.rs/bin/` can no longer
  be overwritten from the shell; `curl -o` / `wget -O` onto a protected file is blocked.
- The session-start hook says when `.rs/bin` was copied from another plugin version.
- Sensor packs: Sentinel-2 offset decided by processing baseline, not sensing date (reprocessed
  archive scenes carry it too); GRD speckle filtering before terrain correction; Sentinel-1B
  gap; OCO-2/3 measure CO2 only; overpass times, units and negative columns for trace gases;
  SMAP/SMOS morning pass directions; MERIT, vertical datums and Copernicus DEM grid; fire is
  mid-wave infrared; nodata before scaling and band numbering across sensors.
- Method packs and knowledge skills: augmentation by flips and rotations scoped to inputs
  without a direction; offsets, integer wrap-around and the MNDWI/NDSI identity for indices;
  PSNR/SSIM/ERGAS conventions and masked scoring for gap filling; GNSS referencing and sign
  convention for InSAR; AP protocol for detection; resampling of labels and masks when going
  coarser, cubic on linear power, pixel registration (rs-stack); tile overlap and border weight
  (rs-map); boundary exclusion limited to training data and the two valid ways to obtain an
  accuracy sample (rs-ref).
- README rewritten around a real session (output of the test fixture), in English with a
  Vietnamese edition `README.vi.md`; reference, limits and development notes moved to `docs/`.
  The link test now covers `docs/` and `README.vi.md`.
- Checked against ESA documents (SentiWiki): the Sentinel-2 offset in reprocessed archive scenes,
  the Sentinel-1B failure and the Sentinel-1C dates. The GRD speckle-filter order is a
  convention (filtered before geocoding in the SNAP workflow, after it in some operational
  chains), so the pack now says to choose one and record it. The other pack statements come from
  the review and general knowledge, except the SMAP/SMOS pass times, the overpass times of OCO-2,
  TROPOMI, IASI and GOME-2, the Copernicus DEM datum, the FABDEM licence and MERIT's scope, which
  were checked against NASA, ESA and published sources; the rest are not checked.

## 0.4.0 — 2026-11-12

Repository discipline, after reading k-dense-ai/scientific-agent-skills.

- CI: `.github/workflows/tests.yml` runs the test suite on push and pull request.
- `tests/test_contract.py`: frontmatter of every skill (name matches directory, allowed fields,
  version, review date, length), standard directories only, local links, no personal paths,
  scripts parse and are installed, every known pack exists, JSON and CSV examples in the docs
  work, versions agree across plugin.json, marketplace.json, CHANGELOG, README and CITATION.cff.
- Every skill has `metadata.version` and `metadata.last-reviewed`; script-bearing skills state
  `compatibility`. Bump a skill's version when its instructions change.
- rs-plan: the smallest effect that matters is written in the protocol and compared with the
  noise floor before tuning. rs-exp: what seeds and repeats on one split do not show.
- Skill descriptions name the neighbouring skill for rs-valid/rs-track and rs-diag/rs-exp.
- README no longer claims Agent Skills conformance: three Claude Code frontmatter fields are
  kept on purpose. `CITATION.cff` added.

## 0.3.0 — 2026-11-12

Verification pass, and ideas taken from other published remote sensing skills.

- New runtime script `rs_cite.py` (rs-research): checks references in Markdown against CrossRef
  (`verified`, `mismatch`, `not_found`); used by rs-research and rs-write. Test: tests/test_cite.py.
- All 105 pack references checked: shortened titles corrected, one citation moved to its journal
  version, DOIs added. 102 match CrossRef, 2 are registered elsewhere, 1 has no DOI.
- Every pack now ends with *Review status* (date, what was checked); sensor packs also list
  *Provider documentation* links. Confirmed against provider pages and written into the packs:
  Sentinel-2 baseline 04.00 offset and harmonised collections, Landsat Collection 2 scale factors,
  power scale for SAR statistics.
- rs-plan: at most two main hypotheses, each with an anti-claim and the code that rules it out.
- rs-write: claim types, `references/self-review.md` (checks chosen by claim type), `paper/review.md`.
- rs-data: manifest records `item_id`, `processing_baseline`, `valid_fraction`; mask before
  indices and composites. rs-valid: effect of quality screening on reported accuracy.
- Evals: `must_not` and `critical` on cases; with/without-skill procedure in evals/README.md.

## 0.2.0 — 2026-11-12

All skills written.

- Workflow skills: rs-research (note template), rs-plan (protocol template, amendment path),
  rs-data (manifest and split formats, data-card template), rs-write (claims list).
- Knowledge skills: rs-valid (split design, metrics, map accuracy reference), rs-ref, rs-stack,
  rs-map (tiling, COG, provenance sidecar), rs-diag (ordered checklist, diag.md).
- Knowledge packs: 10 sensor packs in rs-sensor and 10 method packs in rs-method, plus templates.
  Written from general knowledge; not yet checked against provider documentation.
- New runtime script `rs_accuracy.py` (rs-valid): stratified accuracy and area estimators after
  Olofsson et al. 2014, installed in `.rs/bin`. Test: tests/test_accuracy.py (the paper's example).
- rs-exp points to rs-diag and the method packs; rs-ask lists docs/accuracy.md.
- Evals: evals/workflow.json (prompts for the new skills, not automated). Root .gitignore.

## 0.1.0 — 2026-11-12

First skeleton and core.

- Plugin manifest, marketplace entry, hooks (SessionStart status, PreToolUse guard).
- Core skills written: rs-setup, rs-exp, rs-track, rs-log, rs-ask.
- Runtime scripts (stdlib only): rslib, rs_init, rs_check, rs_state, rs_run, rs_ledger,
  rs_journal, rs_status, rs_query.
- Planned skills present as scope + contract stubs: rs-research, rs-plan (with interim protocol
  template), rs-data, rs-write, rs-sensor, rs-method, rs-ref, rs-stack, rs-valid, rs-map, rs-diag.
- Tests: tests/test_core.py (20 end-to-end tests). Evals: evals/core.json (prompts, not automated).
