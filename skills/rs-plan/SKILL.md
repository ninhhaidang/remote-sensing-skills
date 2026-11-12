---
name: rs-plan
description: Write and lock the research protocol docs/protocol.md — questions, hypotheses, validation design, primary metric and the coded plan (B#, H#, A#). Use only when the user asks to plan the study, lock the protocol or amend a locked one.
disable-model-invocation: true
argument-hint: "[amend]"
metadata:
  version: "1.1"
  last-reviewed: "2026-11-12"
---

# rs-plan: write and lock the protocol

The protocol fixes, before any result exists, what will be tested and how it will be judged.
`rs_run.py` refuses plan codes that are not in it, and `rs_check.py data` refuses to go on until it
is locked. All commands are `python .rs/bin/<script>` from the project root.

## Steps

1. **Check.** `rs_check.py plan` must not be `BLOCKED` (fix `.rs/config.yaml` if it is).
   `rs_state.py show`: if `protocol_locked` is true, this is an amendment; go to *Amending*.

2. **Read.** `.rs/config.yaml`, `docs/research/options.md` and the notes it points to. Read the
   rs-valid skill (split design, metrics, map accuracy) and the rs-method packs named in `methods`
   (baselines and parameters worth sweeping). If there are no research notes, say so and ask
   whether to run `/rs-research` first or continue from what the user knows.

3. **Draft `docs/protocol.md`** from [assets/protocol.md](assets/protocol.md), section by section,
   with the user. Ask for decisions; do not fill them in silently.

   | Section | What must be settled |
   |---|---|
   | Question | one or two questions, with area, period and data |
   | Hypotheses | at most two main ones. For each: the result that would support it, the result that would reject it (in terms of the primary metric and the noise floor), and the **anti-claim**: the dull explanation a reviewer will offer instead (more parameters, more data, longer training, a leak, a seasonal effect) and the run that rules it out |
   | Data and reference | sensors, dates, AOI, reference data and its source |
   | Validation design | how calibration, validation and test stay independent; the unit of the split (block, scene, site, year); when the test set opens |
   | Metrics | exactly one primary metric and its direction; secondary metrics; how noise is estimated (repeats of the baseline, or seeds per run); the **smallest effect that matters** in units of the primary metric, and why (a published gap, an operational requirement) |
   | Plan | coded items; expected compute per run |
   | Compute and stopping | budget; when a line of work stops (e.g. two `within-noise` results in a row) |

4. **Apply the profile.**

   | Profile | The protocol must contain |
   |---|---|
   | `has_learning: true` | a split with spatial or temporal blocking and a test set opened once |
   | `has_learning: false` | independent reference data for validation; no split file |
   | `goal: method` | at least one strong baseline (B) a reviewer expects, and ablations (A) for each claimed component |
   | `goal: application` or `data-product` | map accuracy assessment: sampling design, response design, area estimation (rs-valid) |
   | `data_mode: public-benchmark` | the official split and the published numbers to compare with |
   | `temporal: bi` or `series` | whether validation is also independent in time |

5. **Write the plan codes.** One item per line, the line starting with the code:
   `- **B1**: ...`, `- **H1**: ...`, `- **A1**: ...`. B = baseline (a root run), H = a hypothesis
   tested by one changed parameter or one sweep, A = ablation of the full model. A code inside a
   sentence does not count (so band "B8" is safe), and only the section under the "Plan" heading
   is read, so a band table elsewhere in the protocol is safe too. Keep the plan small: every code is a promise to
   run and report it, including when the result is negative. A few strong baselines beat many
   weak ones. Every anti-claim needs a code that tests it (usually an A or a matched B). For each
   code say where it will be reported: main text, appendix, or cut it now.

6. **Set the metric** in `.rs/config.yaml`: `track.primary_metric` (the exact key the evaluate
   step writes to `metrics.json`) and `track.higher_is_better`. Locking records these and
   `track.noise` together with the protocol: changing any of them later blocks `rs_check.py`
   until the protocol is unlocked with a reason and locked again.

7. **Lock.** Show the user the whole protocol and ask for approval. Then
   `rs_state.py lock-protocol` (stage becomes `data`) and `rs_check.py data` must print `READY`.

8. **Hand over.** Name the codes, the primary metric, and the next step: `/rs-data`.

## Can the plan detect what it is looking for?

A difference smaller than the noise floor ends as `within-noise`, so the plan can only answer
the question if the noise floor is below the smallest effect that matters.

- Before any run exists the noise is unknown. Write the smallest effect that matters in the
  protocol anyway, and make the first step after the baseline a noise estimate: at least three
  `repeat` runs of the baseline, more when runs are cheap. Two repeats give a very rough estimate.
- Once `rs_status.py` shows a noise floor, compare it with the smallest effect that matters.
  If the floor is larger, say so before tuning anything. The options are: more seeds per run
  (the mean of several seeds varies less; then estimate noise from repeats of such runs), a
  larger or less clustered validation set, removing sources of randomness that are not part of
  the method, or stating that the question cannot be answered within the budget.
- Do not shrink the smallest effect that matters after seeing results, and do not set
  `track.noise` by hand to make a difference count.

The noise floor is a convention, not a significance test (rs-track). Seeds
and repeats on one split measure training randomness only; see rs-exp, *What repeats do not show*.

## Amending a locked protocol

Only when the user asks or agrees. State what changes and why, then:

```
rs_state.py unlock-protocol --reason "full sentence: what changes and why"
# edit docs/protocol.md
rs_state.py lock-protocol
```

The reason is journalled as a decision. Never drop a code that already has runs; mark it closed in
the protocol text instead. Changing the primary metric or the validation design after results
exist is a serious change: say so plainly, and note that earlier verdicts no longer compare.

## Never

- lock without the user's approval;
- choose the primary metric or the split unit after looking at results;
- edit a locked protocol directly (the guard blocks it).
