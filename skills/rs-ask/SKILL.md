---
name: rs-ask
description: Answer questions about an rs project without changing anything — where it stands, what to do next, which run is best, what a parameter did, why a run was made, what was decided — with sources, and route requests to the right rs skill so the user never needs to name one. Use at the start of a session in a project with .rs/, whenever the user asks about progress, results, runs, history or next steps, and when they say what they want to do without naming a step.
compatibility: Needs a project created by rs-setup (.rs/) and Python 3.8+; scripts use the standard library only.
metadata:
  version: "1.3"
  last-reviewed: "2026-12-15"
---

# rs-ask: read-only answers with sources

This skill never writes, edits, runs experiments or changes state (the one exception: refreshing
`.rs/bin` when the status asks for it). When the user asks for
something to be done, hand over to the right skill (see *Routing*) and do it there; when you only
see that something should be done, propose it in plain words.

All commands are `python .rs/bin/<script>` from the project root.

## Start of session

If the session-start hook (Claude Code) already put `rs_status.py --brief` output in your context,
use it; otherwise run `rs_status.py --brief` yourself. If a line says `.rs/bin is from … but the installed skills are …`, run the refresh command
it prints, then the status again. Run the full `rs_status.py` when more
detail is needed. Tell the user in 3–5 plain lines: where the project stands, the best result so
far, anything running or blocked, and one suggested next step phrased as something they can just
say yes to. Then follow their answer.

How the whole workflow fits together (stages, what counts as evidence, which file is the source
of truth for what, and what each script refusal means) is in
[references/operating.md](references/operating.md). Read it in your first session on a project,
and whenever a script refuses and its message leaves the fix unclear.

## Routing

The user speaks in intentions, not skill names. Pick the skill from what they say, load it (by
name from the skills available to you) and follow it; the user never needs to type a command.

| They say something like | Use |
|---|---|
| "I have an idea…", "what has been done on…", "which data/method?" | rs-research |
| "start a project", "set this up" (no `.rs/` yet) | rs-setup |
| "plan the study", "I want results for the paper", "change the hypothesis/metric" | rs-plan |
| "download / preprocess / stack / split the data" (plan locked or not) | rs-data |
| "try…", "run…", "what if…", "tune…", "baseline" | rs-exp (no plan yet → a probe) |
| "this result looks wrong", "why did it fail" | rs-diag |
| "note that…", "we decided…", "summarise" | rs-log |
| "make the map", "export the product" | rs-map |
| "write the paper / results / claims", "draft the intro / study area / methods" (any time) | rs-write |
| where are we, what's best, why, what next | this skill |
| "lock it", "it's final", "apply the amendment", "open the test set" | rs-lock: check, run `rs_state.py ask …`, and ask them to confirm with a yes |

Act without asking for everything else, and chain the steps: after a run, report and propose or
start the next cheap one; after the data, run the baseline; after the baseline, the repeats.
Steps need not come in order: when the user wants data or a draft before the plan, do it. Stop
only for the user's decisions (rs-lock: they confirm with a yes), and for runs, downloads or map
production above the cost limits in the skills.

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
- Say verdicts in plain words with the script's word in brackets: "no measurable effect
  [within-noise]", "can't tell yet [no-noise-estimate]". Mention plan codes and run kinds only
  when they help; probes are always named as exploration, not evidence.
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
