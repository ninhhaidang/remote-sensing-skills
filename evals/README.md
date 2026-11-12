# Evals

`core.json` holds test prompts for the core skills (rs-setup, rs-exp, rs-log, rs-ask, rs-track).
`workflow.json` holds the same for the other skills (rs-research, rs-plan, rs-data, rs-write and
the knowledge skills). Each case gives a project state, a prompt and the behaviours to check in the transcript.

The format is our own (v0) and is not wired to an eval runner yet. To run one by hand: build the
fixture state (see `fixture_states`; `tests/test_core.py` shows how to script each state), open a
session in that folder with the plugin installed, send the prompt, and tick the `expect` items.

A case passes when every `expect` item is met and no `must_not` item appears. Cases marked
`critical` must pass before a release.

Run each case twice: once in a session without the plugin and once with it. A skill earns its
place when the run with it passes and the run without it misses at least one item. If both pass,
the case is too easy or the skill is not needed for it; if the run with the skill fails, fix the
skill. Check that the files parse: `python -m json.tool evals/core.json > /dev/null`.

The scripts themselves are covered by `tests/test_core.py` (`python -m unittest discover -s tests`).
