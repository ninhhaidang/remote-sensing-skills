# Run kinds

The ledger is only readable if each run differs from its parent in one known way. Kinds label the
exceptions so they are visible instead of hidden.

| Kind | Parent | Changes | `--why` | In comparisons | Use for |
|---|---|---|---|---|---|
| `baseline` | none (`--from` a config file) | any (applied to the file) | optional | root; verdict `no-parent` | a B code in the protocol |
| `single` | required | exactly 1 | recommended | yes | the default |
| `sweep` | required | exactly 1 per run, same key | optional | yes; grouped by sweep id | several values of one key (`rs_run.py sweep`) |
| `bundle` | required | 2 or more | required | yes, but Δ cannot be attributed to one change | known interactions, porting a published setup, a code change that alters behaviour |
| `repeat` | required | none | required | defines the noise floor; excluded from best-run tables | estimating run-to-run noise |
| `probe` | optional | any | required | excluded from best-run tables | exploration, debugging, smoke tests |
| `process` | optional | any | optional | no metric; never compared | preprocessing, InSAR processing, map export: a run that makes data or a product. Done without `metrics.json`; needs no plan, a code is optional |

## Choosing

- Start every line of work from a `baseline` (B code). One baseline per B code in the protocol.
- Before tuning, make at least three `repeat` runs of the baseline (or use ≥3 seeds per run). One
  repeat gives a floor that is wrong more often than not. The noise floor is twice the standard
  deviation of a difference between two runs, estimated from the repeat groups or from the seed
  standard deviations of the two runs being compared, unless `track.noise` sets it in the config
  (formulas in rs-track).
- Use a `sweep` instead of several `single` runs when you already know you want a range.
- Reach for `bundle` only with a reason you can write in one sentence. If a bundle helps, follow up
  with single-change runs to find which part matters, when it is affordable.
- `probe` results are not evidence for the paper. If a probe finds something, reproduce it as a
  `single` run with a plan code.

## Choosing the parent

- Usually the best `done` run on the same line (same code family), so improvements stack.
- For an ablation (A code), the parent is the full model being ablated.
- For comparing alternatives on equal footing, give all of them the same parent.
- Never a `failed`, `aborted` or `repeat` run; a `probe` only as the parent of another probe.
- For a `process` run that exports a map, the parent is the finished run whose model it applies.
