---
name: rs-lock
description: The user's decisions in an rs project — lock the research plan, amend a locked plan, or open the test set for the final run. Use when the user says to lock, finalise, amend or open the test set, or types /rs-lock plan, /rs-lock amend <reason> or /rs-lock test [run]; also right after the user answered yes to a request made with rs_state.py ask. The scripts refuse without the user's own confirmation.
argument-hint: "plan | amend <reason> | test [run]"
compatibility: Needs a project created by rs-setup (.rs/) and the plugin's UserPromptSubmit hook, which records the user's confirmation.
metadata:
  version: "1.1"
  last-reviewed: "2026-12-14"
---

# rs-lock: the user decides

Everything else in an rs project runs on its own. Three steps do not, because they decide what
the results will mean: locking the plan, changing a locked plan, and opening the test set. The
user takes them by confirming, and only their own message can do that: the UserPromptSubmit
hook then records a permit in `.rs/permit.json` (valid 30 minutes) and `rs_state.py` accepts the
step. Without it the script refuses, and the guard stops the agent from writing a permit itself.

All commands are `python .rs/bin/<script>` from the project root.

## How the user confirms

Either way works; the user never has to remember a command.

1. **You ask, they say yes.** Run `rs_state.py ask plan` (or `ask amend "<reason in their
   words>"`, `ask test NNN`). It checks the step can be taken and records the request. Then ask
   in one message: what the step fixes, in plain words, and that a plain yes confirms it, e.g.
   *"Khóa kế hoạch này nhé? Sau khi khóa, câu hỏi, metric mIoU và các mã B1–A1 không đổi nữa
   trừ khi sửa đổi có lý do. Trả lời "đồng ý" để khóa."* Their next message decides: a short yes
   ("ok", "đồng ý", "yes, lock it") grants the permit; anything else cancels the request, so ask
   again when it is settled. Ask only when the user wants the step or the work cannot go on
   without it, never inside a question about something else.
2. **They type it.** `/rs-lock plan`, `/rs-lock amend <reason>` or `/rs-lock test [run]` grants
   the permit directly.

The hook tells you when a permit was recorded; then do the step below. If a script says there
is no permit although the user confirmed, the hook did not run: tell them they can grant it from
their own terminal with `python .rs/bin/rs_state.py permit <plan|amend|test> [arg]`. Never run
`permit` yourself.

## Lock the plan

1. `rs_check.py plan` and read `docs/protocol.md`. If something required is missing (profile
   fields, plan codes, primary metric), say what in plain words, fix what you can without
   changing the user's decisions, and ask again.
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
3. Evaluate that run on the test split exactly once (rs-valid), writing
   `experiments/NNN-name/test_metrics.json` with `"split": "test"`, then `rs_ledger.py report`.
4. Report the test number as the final result, next to its validation number, and note that the
   test set is now spent: no further test evaluations, whatever the result.
