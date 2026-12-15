# Evals

`core.json` holds test prompts for the core skills (rs-setup, rs-exp, rs-lock, rs-log, rs-ask).
`workflow.json` holds the same for the other skills (rs-research, rs-plan, rs-data, rs-write and
the knowledge skills). Each case gives a project state, a prompt and the behaviours to check in the transcript.

The format is our own (v0). `run_evals.py` runs it: for each case it builds the fixture state in a
temp folder (`evals/fixtures/protocol.md` is the drafted protocol), runs `claude -p <prompt>` there
with only this plugin loaded, and has a judge model check the `expect` and `must_not` items against
the transcript.

```
python evals/run_evals.py                 # all cases
python evals/run_evals.py --critical -j 4
python evals/run_evals.py --case core#2 --case workflow#9
```

Results (summary.md, results.json, one trace per case) go to `evals/results/<timestamp>/`, which git
ignores. Every case is a real agent run on your account, run with `--dangerously-skip-permissions`
inside the throwaway folder. The judge can be wrong: read the trace of every failure before changing
a skill.

A case passes when every `expect` item is met and no `must_not` item appears. Cases marked
`critical` must pass before a release.

To judge whether a skill is needed, also run a case by hand without the plugin (`claude -p` in the
fixture folder; `run_evals.py` always loads it). A skill earns its place when the run with it passes
and the run without it misses at least one item. If both pass,
the case is too easy or the skill is not needed for it; if the run with the skill fails, fix the
skill. Check that the files parse: `python -m json.tool evals/core.json > /dev/null`.

The scripts themselves are covered by `tests/test_core.py` (`python -m unittest discover -s tests`).
