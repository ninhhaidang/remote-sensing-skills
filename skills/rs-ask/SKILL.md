---
name: rs-ask
description: Answer questions about an rs project without changing anything — where it stands, what to do next, which run is best, what a parameter did, why a run was made, what was decided — always with sources and labelled as recorded, inferred or general knowledge. Use at the start of every session in a project with .rs/, and whenever the user asks about progress, results, runs, history or next steps.
argument-hint: "[question]"
compatibility: Needs a project created by /rs-setup (.rs/) and Python 3.8+; scripts use the standard library only.
metadata:
  version: "1.0"
  last-reviewed: "2026-11-12"
---

# rs-ask: read-only answers with sources

This skill never writes, edits, runs experiments or changes state. If answering reveals that
something should be done, propose it and name the skill (`/rs-exp`, `/rs-log`, …); do not do it.

All commands are `python .rs/bin/<script>` from the project root.

## Start of session

Run `rs_status.py` (the SessionStart hook may already have shown `--brief`). Tell the user in 3–6
lines: stage, best result so far, what is running or blocked, open questions, and the suggested
next step. Then wait for their question or instruction.

## Where to look

| Question | Command / file |
|---|---|
| Where are we? What next? | `rs_status.py` |
| Is step X possible yet? What is missing? | `rs_check.py <plan\|data\|exp\|write>` |
| Best runs, all runs, filters | `rs_query.py runs [--code] [--param] [--status] [--sort METRIC --top N]` |
| Everything about run 007 | `rs_query.py run 7` |
| How did we get to 007? What came after? | `rs_query.py lineage 7` |
| What did parameter X do? | `rs_query.py param X`, `experiments/REPORT.md` section + figure |
| What happened with H2? Plan coverage | `rs_query.py code H2`, REPORT.md "Plan coverage" |
| Compare two runs | `rs_query.py compare A B` |
| Why was 007 made? What did we decide/learn? | `rs_query.py run 7` (journal part), `rs_query.py journal --grep ...`, `journal/INDEX.md` |
| What is the plan / metric / hypothesis? | `docs/protocol.md` |
| Data, AOI, sensors | `docs/data-card.md`, `data/manifest.json`, `.rs/config.yaml` |
| Test result | `.rs/state.yaml`, REPORT.md "Test set" |
| Map accuracy, areas, products | `docs/accuracy.md`, `products/*.meta.json` |

Read the smallest thing that answers the question. If the ledger may be stale (a run finished
outside `rs_run.py`), `rs_query.py` rebuilds rows in memory from the run folders anyway.

## Answer format

Lead with the answer in one or two sentences, then the support. Label every claim:

- **[recorded]** read from a file — give the file or command, e.g. *(experiments/007-sar/metrics.json)*.
- **[inferred]** your reasoning from recorded facts — say which facts.
- **[general knowledge]** from outside the project (literature, sensor physics, common practice) —
  say so, and do not present it as a project finding.

Rules:

- Numbers only from script output or files, copied exactly, with ± and the verdict when it is a
  comparison. Validation and test numbers are always named as such.
- `within-noise` means "no measurable effect"; `no-noise-estimate` means "unknown direction".
- If the records do not contain the answer, say "not recorded" and suggest how to find out
  (a run, a journal question) instead of guessing.
- When the user asks for an opinion on what to do next, give it as [inferred], tied to the protocol
  codes still open, the noise situation and the journal's dead ends.

Example:

> SAR input is the only change so far that beats the noise floor. **[recorded]** 002-sar reaches
> mIoU 0.7300 ± 0.0020 vs 0.6993 for the baseline, Δ +0.03067, noise floor 0.0014 from repeats,
> verdict *better* *(rs_query.py run 2)*. **[recorded]** All four lr values were *worse*
> *(REPORT.md, train.lr)*. **[inferred]** The next run should build on 002 (A1 ablation is the
> only open plan code).
