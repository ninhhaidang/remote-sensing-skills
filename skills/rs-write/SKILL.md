---
name: rs-write
description: Write the paper — sections that need no results (introduction, study area, data, methods) at any time, and from recorded results a claims list where every claim is tied to run ids, verdicts, the test result or map accuracy, then results tables, figures and text. Use when the user asks to write or draft the paper, a section of it or the claims list.
argument-hint: "[claims | section name]"
metadata:
  version: "1.2"
  last-reviewed: "2026-12-14"
---

# rs-write: claims first, then text

Nothing enters the paper that the records do not support. The claims list is built first and the
results are written from it. All commands are `python .rs/bin/<script>` from the project root.

## Drafting early

Introduction, study area, data and methods do not depend on results: draft them whenever the
user asks, from `docs/research/`, `docs/protocol.md` (or its draft), `docs/data-card.md` and the
configs, in `paper/`. Mark anything not settled yet as *(to confirm: …)* and anything taken from
a plan that is not locked as *(draft plan)*. Put no result numbers in them; the steps below
bring those in.

## Before results

1. `rs_check.py write` must print `READY` before claims and results. If it is blocked, name the
   missing step in plain words and offer the early sections meanwhile. A warning that the test
   set is not opened means every number is still a validation number: tell the user which run
   you propose as final and why, and ask whether to open the test set for it (rs-lock:
   `rs_state.py ask test NNN`, once). Meanwhile write with validation numbers, labelled as such.
2. `rs_ledger.py report`, so `experiments/REPORT.md` is current.
3. Read `docs/protocol.md`, `experiments/REPORT.md`, `journal/INDEX.md`, and `docs/accuracy.md`
   when it exists. Read rs-valid for how to report accuracy, and rs-map when a product is described.

## Steps

1. **Build `paper/claims.md`.** One row per protocol code, in protocol order, then any extra claim
   the user wants. Use `rs_query.py code <CODE>` for each.

   ```markdown
   | # | Claim | Type | Status | Evidence | Number |
   |---|---|---|---|---|---|
   | C1 | Adding SAR improves flood mIoU over optical only (H2) | method | supported | 002-sar vs 000-base, verdict better, noise from repeats | Δ +0.0307 val |
   | C2 | Learning rate tuning helps (H1) | method | not supported | sweep S004, all worse | — |
   | C3 | Attention module contributes (A1) | method | inconclusive | 009, within-noise | — |
   ```

   - **supported**: verdict `better` (or `worse` for a claimed degradation) against the right parent.
   - **not supported**: the opposite verdict.
   - **inconclusive**: `within-noise` or `no-noise-estimate`. Not an improvement, not a "trend".
   - Evidence names run ids, the verdict word and the noise source. Numbers are copied from
     `rs_query.py` or `REPORT.md`, with the split named (val or test).
   - A code with no finished run is listed as *not run*. `probe` runs are not evidence: a
     finding seen only in a probe must be re-run under a plan code (amend the protocol if no code
     covers it) before it can be claimed. Say which probes look worth that.
   - Map claims (area, accuracy) cite `docs/accuracy.md` and give the confidence interval.
   - Type is one of `method`, `validation`, `product`, `generalisation`, `trend`, `attribution`,
     `rare-event`, `novelty`, `release` (defined in [references/self-review.md](references/self-review.md)).

2. **Choose the story yourself** from the claims: which claims carry the paper, which negative
   results are reported (all protocol codes are, at least in a table). Write it at the top of
   `paper/claims.md` in three plain sentences and go on; the user redirects you if they disagree.

3. **Tables and figures.** Copy from script output: `REPORT.md` tables, `experiments/figures/`,
   `rs_accuracy.py` tables, product maps. Put figure files in `paper/figures/` with a line in
   `paper/figures/README.md` naming the script or run that produced each. Do not redraw a figure by
   hand or retype a table from memory.

4. **Write the sections** the user asks for, in `paper/`:
   - *Data*: from `docs/data-card.md`.
   - *Methods*: from the protocol and the config of the final run (`experiments/NNN/config.yaml`),
     including the validation design and how noise was estimated.
   - *Results*: one paragraph per claim, in claims order, each number traceable to the claims list.
   - *Discussion and limitations*: dead ends and lessons from `journal/INDEX.md`, known data issues,
     where the method was not tested (other regions, sensors, seasons).

5. **Check the draft against the claims.** Every number in the text appears in `paper/claims.md`,
   `REPORT.md`, a `test_metrics.json` or `docs/accuracy.md`. Remove or flag any that does not.

6. **Check the references.** `rs_cite.py <reference list or draft>.md` looks each one up in
   CrossRef. Fix every `mismatch`; confirm every `not_found` by hand or remove it.

7. **Self-review** with [references/self-review.md](references/self-review.md): type each claim,
   apply only the checks that claim depends on, and write the concerns that matter to
   `paper/review.md` with the smallest change that resolves each. Show them to the user; do not
   start new runs yourself.

8. `rs_state.py set-stage write` and journal what was written.

## Wording

- Final headline numbers are test numbers, reported once. Validation numbers are named as such.
- "Improves" needs a `better` verdict. `within-noise` is "no measurable difference".
- Give ± (seed standard deviation) or the noise floor with every comparison.
- Pixel counts from a map are not area estimates; areas come from the accuracy assessment (rs-valid).
- Cite only sources recorded in `docs/research/` as opened; anything else is a lead to check first.

## Never

- open the test set without the user's confirmation (rs-lock), re-evaluate on it, or pick the final run after seeing test numbers;
- drop a protocol code from the paper because its result was negative;
- compute, average or round numbers yourself.
