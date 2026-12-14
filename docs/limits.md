# Status and limits

## Status by part

| Part | Status |
|---|---|
| Plugin skeleton, hooks, and the hookless paths (quoted permits, metrics hash, any skills folder) | Covered by automated tests |
| `rs-setup`, `rs-exp`, `rs-track`, `rs-log`, `rs-ask` | Scripts and automated tests |
| `rs-research`, `rs-plan`, `rs-data`, `rs-write` | Workflow and templates; `rs-research` has `rs_cite.py` |
| `rs-valid` | `rs_accuracy.py` and tests; the output matches the example in Olofsson et al. (2014) |
| `rs-ref`, `rs-stack`, `rs-map`, `rs-diag` | Knowledge and checklists, no scripts |
| `rs-sensor`, `rs-method` | 20 packs; references checked against CrossRef |

## What has not been verified

- **No use on a real project.** The scripts pass automated tests, but no skill has been run end to end with an agent on a real remote sensing project.
- **Behaviour in Claude Code.** Checked on Claude Code 2.1.325 (headless `claude -p`, 2026-11-16): the session-start hook puts the project status into context; typing `/rs-lock plan` reaches the UserPromptSubmit hook, which records the permit, and the agent then locks the protocol and the permit is used up; asking to lock in plain words, without `/rs-lock`, was refused at the time. Since then a plain yes to the agent's request (`rs_state.py ask`) also grants the permit; that path is covered by automated tests but not yet checked in a real session. If a future version stops passing the typed text to the hook, grant the permit with `python .rs/bin/rs_state.py permit <plan|amend|test>` in your own terminal. Not confirmed: that the agent routes plain requests to the right skill reliably (rs-ask, *Routing*), that `.rs/bin` is refreshed after a plugin upgrade in a real session, and that workflow skills load the knowledge skills reliably.
- **Other agents.** The skills use only the Agent Skills standard's frontmatter fields, so other agents can load them, and the scripts need only Python. **None has been tried in another agent** (Codex, Cursor, Gemini CLI, Copilot…), or installed with `npx skills add`. Without Claude Code's hooks the protection is weaker, at three points:
  - *Your yes.* The agent records it with `rs_state.py permit --quote`. The script checks that the quote is a plain yes to a pending request (or the typed `/rs-lock` words) and journals it, but it cannot check that you wrote it: an agent that ignores its instructions could quote words you never said.
  - *Protected files.* Nothing blocks a direct edit. `rs_check.py` detects an edited locked protocol or `track.*`, an edited `metrics.json` of a finished run, and test-set leaks; it does not detect edits to the journal, the ledger, `run.json` or `data/raw/`.
  - *Session start.* The status appears only when the agent runs `rs_status.py --brief`, as the project's `AGENTS.md` tells it to; a stale `.rs/bin` is refreshed when the agent runs the command the status prints.
  The project rules live in `AGENTS.md`; an agent that reads another file name (for example Gemini CLI's `GEMINI.md`, unless set to read `AGENTS.md`) needs a line pointing to it.
- **The noise floor is a convention, not a significance test.** With fewer than three repeats the floor itself is rough, and the scripts say so. Comparing the floor with the protocol's "smallest effect that matters" is done by the agent; there is no script.
- **Seeds and repeats measure training noise only**, on one data split. They do not measure variation across regions or years.
- **The knowledge packs were written from general knowledge.** 105 references were checked: 102 match CrossRef, 2 are registered outside CrossRef, 1 has no DOI. That check proves a work exists and is cited correctly, not that the pack's statement is in it. Some facts were checked against provider or published sources (Sentinel-2 offset and reprocessed archive, Sentinel-1B and 1C dates, SMAP and SMOS pass times, overpass times of OCO-2, TROPOMI, IASI and GOME-2, Copernicus DEM datum, FABDEM licence, MERIT scope, Landsat Collection 2 scale factors). The rest, including most v0.5.0 additions, are not; each pack's *Review status* says what was checked.
- **`rs_cite.py` needs network access and CrossRef.** Books, proceedings, datasets and preprints are often missing there and must be checked by hand.
- **`rs_accuracy.py` supports one sampling design:** stratified random sampling with the map classes as strata.
- **Some rules have no script.** For example, that a split unit does not appear in two parts, or that every product has a `.meta.json`; the agent follows the `rs-data`, `rs-stack` and `rs-map` instructions.
- **A yes is recognised from a short word list** (English and Vietnamese: "ok", "yes", "đồng ý", "khóa đi"…), and only as the whole of a short message. A yes in another language, or with extra words, cancels the request instead; type `/rs-lock` then. The permit is only as clear as the agent's question: rs-lock tells it to say plainly what is being fixed, but no script checks the wording.
- **A split made before the plan is locked is not frozen by a script.** The protocol describes it and the skills treat a later change as an amendment, but nothing hashes `data/split.json`.
- **The guard is not a security boundary.** A tool that writes a protected file from inside a program (for example `gdal_translate in.tif data/raw/x.tif`) is not caught.

## Next

Run the whole workflow on a real project, fix what it shows, and check the packs against primary sources.
