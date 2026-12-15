---
name: rs-plan
description: Write and lock the research protocol docs/protocol.md — questions, hypotheses, validation design, primary metric and the coded plan (B#, H#, A#). Use when the user asks to plan the study, revise the draft protocol or draft an amendment to a locked one (locking itself is rs-lock), or when they want results that can go into the paper and no protocol is locked yet.
metadata:
  version: "1.5"
  last-reviewed: "2026-12-15"
---

# rs-plan: write and lock the protocol

The protocol fixes, before any result that counts exists, what will be tested and how it will be
judged. `rs_run.py` refuses plan codes that are not in it, and coded runs wait until it is locked.
Nothing else waits for it: data can be prepared, probes run and paper sections drafted before
and while it is written. All commands are `python .rs/bin/<script>` from the project root.

Runs made before the protocol (probes) are fine and useful for picking the plan, but they are
never evidence: a finding from a probe enters the paper only after it is re-run under a plan code.
Say this when probes exist, and use them to inform the plan, not to replace it.

## Steps

1. **Check.** `rs_check.py plan` must not be `BLOCKED` (fix `.rs/config.yaml` if it is).
   `rs_state.py show`: if `protocol_locked` is true, this is an amendment; go to *Amending*.
   If `docs/protocol.md` already exists and is not locked, revise that draft rather than start
   over; if the user only asked to lock it, hand over to rs-lock.
   If `rs_check.py setup` warns that profile fields are not set yet (`methods`, `goal`,
   `data_mode`, `temporal`, `has_learning`), propose values from what is known, write them to
   `.rs/config.yaml` and list them as *(proposed)* in the hand-over: the protocol's required
   content depends on them, and locking refuses without them. Do not stop to ask first.

2. **Read.** `.rs/config.yaml`, `docs/research/options.md` and the notes it points to. Read the
   rs-valid skill (split design, metrics, map accuracy) and the rs-method packs named in `methods`
   (baselines and parameters worth sweeping). If there are no research notes, draft anyway and
   offer rs-research in the hand-over; do not wait for it. If data was already prepared
   (`docs/data-card.md`, `data/split.json`), build the data and validation sections on it and say
   so; if the split does not meet rs-valid, propose the change now, before the lock.

3. **Draft the whole of `docs/protocol.md`** from [assets/protocol.md](assets/protocol.md) in one
   go, from the research notes, the profile, the probes so far and the method packs. Do not
   interview the user section by section. Where you had to choose (the metric, the split unit,
   the smallest effect that matters, the codes), write the choice and a one-line reason and mark
   it *(proposed)*; the user sees every such choice before locking. Where nothing reasonable can
   be assumed (the area, the period, the reference data), still draft: write *(to confirm: …)* in
   its place and ask about all of them together in the hand-over, after the draft exists. Start the file with the *In short* paragraph: what is tested, how
   it is judged, what would count as success, in plain words a reader outside the project gets.
   Write prose in the user's language (`language` in `.rs/config.yaml`, else the language they
   write in); keep codes, file names and metric keys as they are, and keep the English word
   `Plan` in the plan's heading (e.g. `## 6. Plan (Kế hoạch)`): the scripts find the plan codes
   under it, and without it they read the whole file, so band names such as B8 become codes.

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

7. **Hand over for locking.** Locking is the user's decision and only they can confirm it. Give
   them the *In short* paragraph, the list of *(proposed)* choices and any *(to confirm)* gaps,
   and say they can change anything by just telling you. When nothing is left to confirm, run
   `rs_state.py ask plan` and end with one plain question: lock it now? (a yes confirms; see
   rs-lock). Never run `lock-protocol` before they confirm; the script refuses without their
   permit. After the lock, carry on with rs-lock's next step.

## Can the plan detect what it is looking for?

A difference smaller than the noise floor ends as `within-noise`, so the plan can only answer
the question if the noise floor is below the smallest effect that matters.

- Before any run exists the noise is unknown. Write the smallest effect that matters in the
  protocol anyway, and make the first step after the baseline a noise estimate: at least three
  `repeat` runs of the baseline, more when runs are cheap. Two repeats give a very rough estimate.
- Once `experiments/REPORT.md` (`rs_ledger.py report`) states a noise floor for the primary
  metric, compare it with the smallest effect that matters.
  If the floor is larger, say so before tuning anything. The options are: more seeds per run
  (the mean of several seeds varies less; then estimate noise from repeats of such runs), a
  larger or less clustered validation set, removing sources of randomness that are not part of
  the method, or stating that the question cannot be answered within the budget.
- Do not shrink the smallest effect that matters after seeing results, and do not set
  `track.noise` by hand to make a difference count.

The noise floor is a convention, not a significance test (rs-track). Seeds
and repeats on one split measure training randomness only; see rs-exp, *What repeats do not show*.

## Amending a locked protocol

When the user asks for a change, or results show the plan cannot answer its question, write the
change to `docs/protocol-amendment.md`: what changes, why, and what it does to earlier results.
Tell the user in two sentences, run `rs_state.py ask amend "<reason>"` and ask whether to apply
it; their yes lets rs-lock unlock, edit and lock again. The reason is journalled as a decision. Never drop a code that already has runs; mark it closed in
the protocol text instead. Changing the primary metric or the validation design after results
exist is a serious change: say so plainly, and note that earlier verdicts no longer compare.

## Never

- lock, unlock or amend the protocol without the user's confirmation (rs-lock);
- choose the primary metric or the split unit after looking at results;
- edit a locked protocol directly (the guard blocks it).
