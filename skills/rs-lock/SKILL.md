---
name: rs-lock
description: The user's decisions in an rs project — lock the research plan, amend a locked plan, or open the test set for the final run. Typed by the user as /rs-lock plan, /rs-lock amend <reason> or /rs-lock test [run]; the agent never starts it and never takes these steps on its own.
disable-model-invocation: true
argument-hint: "plan | amend <reason> | test [run]"
compatibility: Needs a project created by rs-setup (.rs/) and the plugin's UserPromptSubmit hook, which records the user's permit.
metadata:
  version: "1.0"
  last-reviewed: "2026-11-16"
---

# rs-lock: the user decides

Everything else in an rs project runs on its own. Three steps do not, because they decide what
the results will mean: locking the plan, changing a locked plan, and opening the test set. The
user takes them by typing this command. When they do, the UserPromptSubmit hook records a permit
in `.rs/permit.json` (valid 30 minutes) and `rs_state.py` accepts the step; without it the script
refuses, and the guard stops the agent from writing a permit itself.

All commands are `python .rs/bin/<script>` from the project root. If a script says there is no
permit, the hook did not run: tell the user they can grant it from their own terminal with
`python .rs/bin/rs_state.py permit <plan|amend|test> [arg]`, then retry. Never run that yourself.

## `/rs-lock plan`

1. `rs_check.py plan` and read `docs/protocol.md`. If something required is missing (profile
   fields, plan codes, primary metric), say what in plain words, fix what you can without
   changing the user's decisions, and ask them to type `/rs-lock plan` again.
2. `rs_state.py lock-protocol`, then `rs_check.py data`.
3. Tell the user in two or three plain sentences what is now fixed (the question, the metric
   that decides, what will be tested), and carry on with the next step (preparing the data)
   without waiting.

## `/rs-lock amend <reason>`

The change was drafted beforehand in `docs/protocol-amendment.md` (rs-plan, *Amending*). If that
file does not exist, write it now from what the user asked, show it, and ask them to confirm.

1. `rs_state.py unlock-protocol --reason "<the user's reason, in their words>"`.
2. Apply the amendment to `docs/protocol.md`; never drop a code that already has runs (mark it
   closed instead).
3. `rs_state.py lock-protocol`. Delete `docs/protocol-amendment.md`.
4. Say what changed and, if the primary metric or validation design changed after results exist,
   that earlier verdicts no longer compare.

## `/rs-lock test [run]`

1. The run is the one the user named, or else the final run proposed earlier (best coded run on
   validation, chosen before any test number exists). Name it before going on.
2. `rs_state.py open-test --run NNN`. If `rs_check` blocks, explain in plain words and stop.
3. Evaluate that run on the test split exactly once (rs-valid), writing
   `experiments/NNN-name/test_metrics.json` with `"split": "test"`, then `rs_ledger.py report`.
4. Report the test number as the final result, next to its validation number, and note that the
   test set is now spent: no further test evaluations, whatever the result.
