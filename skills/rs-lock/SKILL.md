---
name: rs-lock
description: The user's decisions in an rs project — lock the research plan, amend a locked plan, or open the test set for the final run. Use when the user says to lock, finalise, amend or open the test set, or types /rs-lock plan, /rs-lock amend <reason> or /rs-lock test [run]; also right after the user answered yes to a request made with rs_state.py ask. The scripts refuse without the user's own confirmation.
compatibility: Needs a project created by rs-setup (.rs/) and Python 3.8+. Works in any harness; where the plugin's UserPromptSubmit hook runs (Claude Code), it records the user's confirmation itself.
metadata:
  version: "1.2"
  last-reviewed: "2026-12-15"
---

# rs-lock: the user decides

Everything else in an rs project runs on its own. Three steps do not, because they decide what
the results will mean: locking the plan, changing a locked plan, and opening the test set. Each
needs a permit in `.rs/permit.json` (valid 30 minutes) that records how the user confirmed;
`rs_state.py` refuses the step without one, and the journal keeps the user's words.

All commands are `python .rs/bin/<script>` from the project root.

## How the user confirms

The user never has to remember a command. Two ways in:

- **You ask, they say yes.** Ask only when the user wants the step or the work cannot go on
  without it, and as its own question, never folded into a question about something else.
  1. `rs_state.py ask plan` (or `ask amend "<reason in their words>"`, `ask test NNN`). It checks
     the step can be taken (and says what is missing if not) and records the request.
  2. Ask in one message what the step fixes, in plain words, and that a plain yes confirms it,
     e.g. *"Khóa kế hoạch này nhé? Sau khi khóa, câu hỏi, metric mIoU và các mã B1–A1 không đổi
     nữa trừ khi sửa đổi có lý do. Trả lời "đồng ý" để khóa."*
  3. Their next message decides. A short yes ("ok", "đồng ý", "yes, lock it") confirms; anything
     else (a question, "ok but…") means not now: answer it, and ask again once it is settled.
     The scripts know a yes in English and Vietnamese only; if the user writes another language,
     ask them to answer `ok`, or to type the `/rs-lock` words below.
- **They type it.** `/rs-lock plan`, `/rs-lock amend <reason>` or `/rs-lock test [run]` (or
  `$rs-lock …` where skills are called with `$`, as in Codex) is itself the confirmation. Other
  forms do not count: then ask, and take their yes.

Then record the permit, if the harness has not:

1. Run the step below. Where the plugin's hooks run (Claude Code), the hook has already recorded
   the permit from the user's own message and the step goes through.
2. If the step stops with `no permit`, this harness runs no hook. Record the user's answer with
   `rs_state.py permit <plan|amend|test> [arg] --quote "<their exact words>"` and run the step
   again. Quote only the message that answered your question; if their next message was about
   something else, the request is over: `ask` again before asking them. The script accepts only a
   plain yes to a pending request for that step, or the typed `/rs-lock …` words, and writes the
   quote to the journal. `permit` without `--quote` is for the user in their own terminal.
3. If recording is blocked (the guard: in that harness only the hook may record it), the hook
   missed the answer: ask the user to type `/rs-lock <step>`. They can also always run
   `python .rs/bin/rs_state.py permit <step> [arg]` in their own terminal.

## Lock the plan

1. Read `docs/protocol.md`; `rs_state.py ask plan` (step 1 above) has already checked the plan
   codes, the profile fields and `track.primary_metric`. If something was missing, say what in
   plain words, fix what you can without changing the user's decisions, and ask again.
2. `rs_state.py lock-protocol`, then `rs_check.py data`.
3. Tell the user in two or three plain sentences what is now fixed (the question, the metric
   that decides, what will be tested), and carry on with the next step without waiting: the data
   if it is not ready, otherwise the baseline. If data and splits were prepared before the lock,
   say that they are now part of the plan, and changing them is an amendment.

## Amend the plan

The change is drafted in `docs/protocol-amendment.md` (rs-plan, *Amending*). If that file does
not exist, write it now from what the user asked, show it, and ask them to confirm.

1. `rs_state.py unlock-protocol --reason "<the user's reason, in their words>"`.
2. Apply the amendment to `docs/protocol.md`; never drop a code that already has runs (mark it
   closed instead).
3. `rs_state.py lock-protocol`. Delete `docs/protocol-amendment.md`.
4. Say what changed and, if the primary metric or validation design changed after results exist,
   that earlier verdicts no longer compare.

The permit covers one unlock and the lock that follows, within 30 minutes.

## Open the test set

1. The run is the one the user named, or else the final run proposed earlier (best coded run on
   validation, chosen before any test number exists). Name it before going on.
2. `rs_state.py open-test --run NNN`. If `rs_check` blocks, explain in plain words and stop.
3. Evaluate that run on the test split exactly once, as the run contract says (rs-exp,
   `references/run-contract.md`, *test_metrics.json*), with the metrics rs-valid prescribes;
   then `rs_ledger.py report`.
4. Report the test number as the final result, next to its validation number, and note that the
   test set is now spent: no further test evaluations, whatever the result.
