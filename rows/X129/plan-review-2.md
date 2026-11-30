# X129 plan review 2 (Opus, medium)

Repeat review of plan rev 2 against cleverly-tmle `69f2ff1e7`. Review 1 adopted in substance.
Verdict: amend then implement. All findings adopted in rev 3.

1. Blocker. Failure-record entry 2 (SNMM fixed-size booster) targets law N's early-stopped booster,
   which passed (`tests/canonical/structural_nested_mean_study/README.md:31-36`); the fixed-size
   failure is a draft finding with no committed artifact. Adopted: entry dropped; G42 limits.
2. Major. Entry 1's 4x figure is from a committed probe (`reviews/notebook-review/probes/iv-n3/`),
   not a study; `None` resolves to the default Super Learner (`tmle.py:6024`), never measured.
   Adopted: cite the probe; `None` is a separate kind-3 unvalidated-default gate.
3. Major. Continuous-time survival: the default library is three Cox models
   (`survival/cox.py:796-804`), not Nelson-Aalen; removing the defaults gate relabels
   `treated_c1__both_wrong` (bias 0.0158 to 0.0173 vs 0.0040); in-sample user treatment learners
   are already refused (`engine.py:601-608`). Adopted: admission rule excludes deliberate
   misspecification controls; limits gain the condition and bias; B2 reads hazard and censoring.
4. Major. `USER_LEARNER_REASON` (`survival/longitudinal_result.py:100-103, 298-299`) is a missed
   certificate. Adopted: removed for cross-fitted fits; C13 kept.
5. Major. New `"parametric"` markers on study classes would move frozen sites; fixing
   `_point_nuisance_learners` moves `t`-tier DRTMLE. Adopted: new markers `donsker` or `known`
   only; B2 has its own learner list.
6. Major. C5a widening lacked re-keying (`_support.py:975-988`, `_support_rows.py:1182, 1632`).
   Adopted: coarse `donsker` value; CV sieve stays adaptive; remedy text updated.
7. Minor. Vacuous mutation control. Adopted: `learner_family` defined on `nuisance_class`.
8. Minor. Shared qualifier name. Adopted: `in_sample_adaptive`.
9. Minor. Guard rules (GridSearchCV never names groups; opaque wrappers; nested SuperLearner false
   positives; grouped `cv` remedy impossible). Adopted.
10. Minor. Docstring needs g bounded away from 0 and a fixed candidate count. Adopted.
