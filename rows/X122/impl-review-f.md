# X122 part (f): implementation review (Opus, medium)

Reviewer verdict: nothing serious. Both truths match the registered study at 1e-12; doc-table
counts right (23 notebooks: 22 tutorials plus TWINS; 17 health-program tutorials).

| # | finding | fate |
| --- | --- | --- |
| 1 | module docstring called the split Gauss-Legendre rule "exact up to rounding"; it is accurate to about 1e-5 (200 nodes move the best value 8.9e-6) | fixed: docstring says accurate to about 1e-5 and why the split matters |
| 2 | `learned_regimen_truth` checked only baseline columns of `frame`; an edited outcome or imputed score could slip through; roles outcome/time_varying/censoring unchecked; polars/pyarrow frames raised a raw TypeError | fixed: all five roles must equal `TWO_DECISION_COLUMNS`; every model column of `frame` must equal the fit's stored data (NaN-equal); a non-pandas frame is refused by name |
| 3 | refusals with no test (repeats, weights, roles, `pseudo_learner=None`) | fixed: each has a test; an edited-outcome frame and a polars frame are tests too |
| 4 | callback pinned `rule_disagreement` to the third decimal, finer than one row (0.0005) under library drift | fixed: abs tolerance 1.5e-3; stored-output comparison guards the printed digits |
| 5 | callback missed readings: gap near zero, telemonitoring rising with score, censoring wording (one gap grows), reasons for unavailable confounder checks | fixed: gap ≥ 0.011 pinned and prose anchored to it; rise across bands and 0/1 ends pinned; prose now "leaves every censoring gap at 0.08 or less" with a callback witness that one grows; F16 "per-period latent law" and F13 "censored end-of-study" detail pinned |
| 6a | `TWO_DECISION_COLUMNS` is a mutable dict the notebook binds directly | kept: the other dataset role dicts (`LONGITUDINAL_NAVIGATION_COLUMNS` and kin) follow the same form |
| 6b | `learned_regimen_truth` is generic-sounding | kept: mirrors the existing `learned_rule_truth`; its docstring says it needs a `make_two_decision_rules` draw |
| 6c | Returns abbreviated a key as `..._alone` | fixed: full key name |

Targeted checks after the fixes: `tests/unit/test_datasets_two_decisions.py` with doctests (12
passed), `test_documentation_runtime.py -k two-decision` (9 passed), ruff, mypy, prose ledger
unchanged (24 findings, 0 undecided), `execute_notebook.py --check` reproduces every output.
