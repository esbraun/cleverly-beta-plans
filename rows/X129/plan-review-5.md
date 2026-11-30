# X129 plan review 5: PR 4 (verdicts stop pinning learners)

Opus, 2026-11-30, on the first draft of the plan's PR 4 section, against cleverly-tmle main `4c88b248f`.
Verdict: amend, then implement. Every finding is adopted in plan rev 9.1.

| severity | finding | adopted as |
| --- | --- | --- |
| major | `plug_in` rule learners stop tracking the rule once the outcome pin goes; `learned_rule+optimal_rule` also needs rule convergence and a margin condition | 4.2 "Rule learners": the row states both conditions; no pin |
| major | `_in_sample_learners` only fits point fits (longitudinal, continuous-time survival, structural and mediation differ) | 4.2: a per-family flag read from what each label reads |
| major | `_point_nuisance_learners` appends the raw `intermediate_learner` (`_support.py:1097`), so an unset one reads adaptive, while the fit falls back to the treatment learner | 4.2 "Bug first", with a witness |
| major | 34 row sentences say another learner is not covered | 4.2 "Row sentences" |
| major | tests that read the axis were missing | 4.4 list |
| minor | 76 rows, not 70 (6 exact rows pin nothing) | 4.1 |
| minor | T3 pins a booster; GLM gaussian pins | 4.1 table |
| minor | no `_mismatches`; four readers | 4.1 |
| minor | the inference axis is the backstop for plug-in baselines | 4.2, 4.4 test |
| minor | `intermediate_learners` removal is safe | 4.2 |
| minor | subset and negative-control-outcome rows have no adaptive cell | 4.2 "Row sentences" |
| minor | T2 and T3 placebo rows overlap without learners | 4.2 "Overlapping point rows" |
| minor | point rows change through cross-fitting, not the gate | 4.3 |
| minor | witnesses for the fallback and the backstop; `tests/tiers.py`, `docs_map.py`; `docs_impact`, `nox -s docs` | 4.4, 4.5 |

Scientific reading: defensible for cross-fitted doubly robust fits under the product-rate
condition, the same condition the support labels state. The placebo null does not depend on the
learner (`refute.py:5767`).
