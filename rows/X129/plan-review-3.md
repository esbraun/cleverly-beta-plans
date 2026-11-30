# X129 plan review 3 (Opus, medium)

Third review of plan rev 3 against cleverly-tmle `69f2ff1e7`. Review 2's findings 1, 2, 7, 8, 10
resolved; 3, 4, 5, 6, 9 partly. Verdict: amend then implement. All findings adopted in rev 4.

1. Major. Adding `SplineTransformer` to `_fixed_basis_transforms` moves the frozen `t` tier
   (`_support.py:743-798`). Adopted: `nuisance_class` gets its own basis tuple.
2. Major. The coarse C5a value breaks committed study code and fast tests
   (`_learned_rule_in_sample_law.py:225-235`, `test_learned_rule_in_sample_harness.py:99-119` and
   others); the plan contradicted itself on four vs coarse values. Adopted: coarse values, the
   edits listed, declared result-neutral, manifest untouched.
3. Major. Survival double-robustness condition misstated; the study's is event hazards, or the
   treatment model and censoring hazard together (`continuous-time-survival.md:69-71`). Adopted.
4. Major. Removing `USER_LEARNER_REASON` relabels the longitudinal `both_wrong` control
   (`continuous_time_longitudinal_law.py:976-997`); in-sample C13 already admits only shipped
   classes (`longitudinal.py:634-642`). Adopted: removed for all fits; limits and tests updated.
5. Major. No mechanism made the Cox library read `donsker` (`cox.py:223, 522`; tuple library at
   `engine.py:617-620`); survival labels come from `result.py`; the 2.4 survival case could not be
   written. Adopted: markers, tuple rule, shortfall in `result.py`, unmarked-hazard test.
6. Major. The guard missed search candidates inside a `SuperLearner` (`get_params(deep=True)`
   omits the library). Adopted: shared recursion into `library` and `meta_learner`.
7. Minor. Cross-fitted known rows declare 320, not unset. Adopted: keep 320; no row uses `rule`.
8. Minor. C5a and density keys read `donsker`, so newly marked study classes can move. Adopted:
   churn table lists them.
9. Minor. `treated_c1__mechanism_correct` and `__outcome_correct` also move to supported. Adopted.

On the failure record: sound and narrow; predicate should require 40 bins and name the probe's
outcome learner. Adopted.
