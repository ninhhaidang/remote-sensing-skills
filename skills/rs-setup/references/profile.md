# Project profile (`.rs/config.yaml`)

Every rs skill reads the profile and branches on it. This file is the single definition of the
fields and their effects. `rs_check.py setup` validates the required fields and warns about values
the skills do not branch on.

## Required fields

`name`, `sensors` and `task` are needed at setup. The other five stay null until known; they must
be set before the protocol is locked (`rs_check.py data` and `rs_state.py lock-protocol` refuse
without them), because the protocol's required content depends on them.

| Field | Values | Meaning |
|---|---|---|
| `name` | text | short project name |
| `sensors` | list of pack names: `sar`, `multispectral`, `hyperspectral`, `thermal`, `lidar`, `uav`, `dem`, `passive-microwave`, `altimetry`, `atmosphere` | data types used; selects `rs-sensor` packs |
| `methods` | list of pack names: `deep-learning`, `foundation-model`, `classical-ml`, `index-threshold`, `physical-model`, `time-series`, `change-detection`, `object-detection`, `insar`, `restoration` | method families; selects `rs-method` packs |
| `task` | `classification`, `segmentation`, `detection`, `change`, `regression`, `deformation`, `restoration`, `retrieval`, `other` | what is predicted |
| `goal` | `method`, `application`, `data-product` | what the paper/project contributes |
| `data_mode` | `self-prepared`, `public-benchmark`, `cloud` | where the data comes from |
| `temporal` | `single`, `bi`, `series` | one date, two dates, or a time series |
| `has_learning` | `true`, `false` | whether a model is fitted on reference data |

The values listed are the ones the skills branch on; any other value is allowed and produces a
warning (no knowledge pack loads for an unknown sensor or method; no row of *Effects* applies to an
unknown `task`, `goal`, `data_mode` or `temporal`, so follow the closest one with judgement).
`goal`, `data_mode` and `temporal` may be lists when more than one applies, e.g.
`data_mode: [cloud, self-prepared]` or `goal: [method, application]`: every matching row of
*Effects* applies.

## Optional fields

`language` (documents and reports are written in it; null means the language the user writes in),
`aoi` (`name`, `file`, `bbox`), `crs`, `resolution`, `paths.*`, `compute.device`,
`compute.budget_hours`, `compute.ask_above_hours` (default 1: the agent asks before any run expected
to take longer), and the `track` block:

| Field | Default | Meaning |
|---|---|---|
| `track.primary_metric` | null | the one metric used for verdicts and best-run tables; required from the `data` step on |
| `track.higher_is_better` | true | direction of the primary metric |
| `track.noise` | `{}` | per-metric noise floor, e.g. `{miou: 0.004}`; overrides estimates |
| `track.summary_every` | 5 | finished runs between journal summaries |

`track.primary_metric`, `track.higher_is_better` and `track.noise` are recorded when the protocol
is locked. Changing one afterwards makes `rs_check.py` report the protocol as changed until
the user confirms an amendment (rs-lock).

## Effects on the workflow

| Profile value | Effect |
|---|---|
| `goal: method` | final numbers need the test set opened once (rs-lock); ablations (A codes) expected in the protocol |
| `goal: application` or `data-product` | map production and map accuracy assessment become mandatory: `rs_check.py write` requires files in `products/` and `docs/accuracy.md` |
| `data_mode: public-benchmark` | the official split must be used: `data/split.json` needs `"official": true` |
| `data_mode: cloud` | data preparation records the platform, collection IDs and processing code instead of local raw files (rs-data) |
| `has_learning: true` | `data/split.json` is required before experiments; calibration and validation data must be independent; the test set is opened once |
| `has_learning: false` | no split file; validation is against independent reference data only |
| `temporal: bi` or `series` | co-registration and a common grid are required before stacking (rs-stack) |
| `sensors` / `methods` | which knowledge packs `rs-sensor` / `rs-method` load |

`rs_check.py` enforces the file-level rows (split file, official split, products, accuracy
report). The others are followed by the skills named (rs-data, rs-stack, rs-valid, rs-map) and are
not checked by a script.
