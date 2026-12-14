# Development

## Repository layout

```text
remote-sensing-skills/
├── .claude-plugin/           # plugin.json, marketplace.json
├── hooks/                    # hooks.json, rs_guard.py, session_start.py, rs_prompt.py
├── skills/
│   ├── rs-research/  rs-setup/  rs-plan/  rs-data/
│   ├── rs-exp/       rs-ask/    rs-log/   rs-write/  rs-lock/
│   ├── rs-sensor/    rs-method/ rs-ref/   rs-stack/
│   └── rs-valid/     rs-map/    rs-track/ rs-diag/
│       └── each skill: SKILL.md · references/ · scripts/ · assets/
├── docs/                     # reference.md, limits.md, development.md
├── evals/                    # cases: core.json, workflow.json; run_evals.py runs them
├── .github/workflows/        # tests.yml: runs the tests on push and pull request
├── tests/                    # test_core.py, test_accuracy.py, test_cite.py, test_contract.py, fixtures/
└── README.md · README.vi.md · LICENSE · CHANGELOG.md · CITATION.cff
```

Scripts that run inside a project live in the `scripts/` folder of the skill that owns them; `rs_init.py` copies them to the project's `.rs/bin/`.

## Tests

```text
python -m unittest discover -s tests
```

The 43 tests cover the scripts and hooks on a temporary project, a structural contract for every skill (`tests/test_contract.py`), and the examples in the documentation. GitHub Actions runs them on Python 3.9 and 3.13 on every push to `main` and every pull request.

## Changing a skill

- Bump the skill's `metadata.version` when its instructions change, and update `last-reviewed`.
- Add an entry to `CHANGELOG.md`.
- Keep the version equal in `plugin.json`, `marketplace.json`, `CITATION.cff` and the status line of `README.md`; a test fails if they differ.
- `SKILL.md` files are written in English.
- Behavioural cases for the agent are in [evals/](../evals/README.md); `python evals/run_evals.py` runs them with a real agent.
