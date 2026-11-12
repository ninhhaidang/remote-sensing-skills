# Changelog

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
