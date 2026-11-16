# Status and limits

## Status by part

| Part | Status |
|---|---|
| Plugin skeleton and hooks | Covered by automated tests |
| `rs-setup`, `rs-exp`, `rs-track`, `rs-log`, `rs-ask` | Scripts and automated tests |
| `rs-research`, `rs-plan`, `rs-data`, `rs-write` | Workflow and templates; `rs-research` has `rs_cite.py` |
| `rs-valid` | `rs_accuracy.py` and tests; the output matches the example in Olofsson et al. (2014) |
| `rs-ref`, `rs-stack`, `rs-map`, `rs-diag` | Knowledge and checklists, no scripts |
| `rs-sensor`, `rs-method` | 20 packs; references checked against CrossRef |

## What has not been verified

- **No use on a real project.** The scripts pass automated tests, but no skill has been run end to end with an agent on a real remote sensing project.
- **Behaviour in Claude Code.** Not confirmed: that `user-invocable: false` hides the knowledge skills from the command list, that the agent routes plain requests to the right skill reliably (rs-ask, *Routing*), that the session-start hook puts the status into context and refreshes `.rs/bin` as intended, that the UserPromptSubmit hook receives `/rs-lock …` as typed (if it does not, `/rs-lock` cannot record a permit and you grant it with `python .rs/bin/rs_state.py permit <plan|amend|test>` in your own terminal), and that workflow skills load the knowledge skills reliably.
- **Other agents.** The `SKILL.md` content is readable under the Agent Skills standard, but this repository uses two Claude Code frontmatter fields (`argument-hint`, `user-invocable`) and plugin hooks, so it does not pass the standard's validator and those constraints only hold in Claude Code.
- **The noise floor is a convention, not a significance test.** With fewer than three repeats the floor itself is rough, and the scripts say so. Comparing the floor with the protocol's "smallest effect that matters" is done by the agent; there is no script.
- **Seeds and repeats measure training noise only**, on one data split. They do not measure variation across regions or years.
- **The knowledge packs were written from general knowledge.** 105 references were checked: 102 match CrossRef, 2 are registered outside CrossRef, 1 has no DOI. That check proves a work exists and is cited correctly, not that the pack's statement is in it. Some facts were checked against provider or published sources (Sentinel-2 offset and reprocessed archive, Sentinel-1B and 1C dates, SMAP and SMOS pass times, overpass times of OCO-2, TROPOMI, IASI and GOME-2, Copernicus DEM datum, FABDEM licence, MERIT scope, Landsat Collection 2 scale factors). The rest, including most v0.5.0 additions, are not; each pack's *Review status* says what was checked.
- **`rs_cite.py` needs network access and CrossRef.** Books, proceedings, datasets and preprints are often missing there and must be checked by hand.
- **`rs_accuracy.py` supports one sampling design:** stratified random sampling with the map classes as strata.
- **Some rules have no script.** For example, that a split unit does not appear in two parts, or that every product has a `.meta.json`; the agent follows the `rs-data`, `rs-stack` and `rs-map` instructions.
- **The guard is not a security boundary.** A tool that writes a protected file from inside a program (for example `gdal_translate in.tif data/raw/x.tif`) is not caught.

## Next

Run the whole workflow on a real project, fix what it shows, and check the packs against primary sources.
