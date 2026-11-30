# Audit of open and closed rows against the 2026-11-30 nuisance rule

Written 2026-11-30 by thread "Align all plans with nuisance policy", at plans main `7f7bdca`,
cleverly-tmle main `5f1555d5`, and X129 plan rev 6 (plans #1090, open).

The rule (Eric, 2026-11-30, X129 card 2): the library does not track nuisance estimators. "Only
fundamental parts of estimators or estimators that dont accept arbitrary nuisances should be
tracked." So no support row, study, label rule or failure list certifies, pins or singles out a
nuisance learner class or its settings, the default library included. Theory conditions of an
estimator (Donsker for in-sample fits, stacked parametric scores), the few-cluster regime gate and
the estimator's own parts stay. Measured learner failures go in docs and limits as information.

Each row's owner makes its own change; this file only records what was found.

## Conflicts

| row | where | conflict | owner | change |
| --- | --- | --- | --- | --- |
| few-cluster `t` tier (X54 (h), shipped) | `_support.py` `adaptive_nuisance_shortfall` (`default_library_learner`, :853-862); `_support_rows.py` `ADAPTIVE_LEARNER_CELLS` (:3147, `T11.stacked`, `G07`); roadmap X54 (h) | A cross-fitted adaptive fit below 40 clusters keeps `supported` only when every adaptive learner is the default library. That is a default-library certificate. X129 plan rev 6 freezes this reader, so the plan does not remove it | X129 (code), X54 (roadmap (h) text), docs thread (method-evidence page) | Eric's call (card in this thread). Recommended: drop the default-library exception, so every adaptive learner at few clusters reads experimental by the regime gate, and the measured default-library numbers go into limits as information |
| Fix-18 law H | `ratio-fix-plan.md` question 3 and S3 claim 1 ("the shipped curve gates the library") | Gates the default classifier library inside the classifier ratio route. The route (stacking, odds to ratio, grouped folds, the one-step variance) is an estimator part. Which classifier fills it is a nuisance choice | Fix-18 | Eric's call (same card). Recommended: claim 1 gates nothing; the default stack may still improve, and its measured scale-policy shortfall goes into limits. Claim 2 (one-step variance, an estimator construction) keeps its gate |
| X2 | `plan.md:757-758`, config B (`:898-900`) | "The replicate rows name their learner classes directly: S1 config B registers the adaptive Super Learner." That is a learner pin | X2 | Key replicate rows on design, variance route and splitting, not learner class. Config B stays as the study's adaptive arm and certifies no learner. The (R) refit's parametric rule is a theory gate and stays |
| X7 | `plan.md:240-242` (key records the `sampling_learner` and `phase_one_learner` classes), `:541-542` (rows pin them) | Learner pins | X7 (already removing, its message of 01:04Z) | Drop the class fields from the key and rows |
| X6 | `plan.md:1370-1374` ("Never supported: a fit with a user learner for any nuisance"), `:493` | Defaults-only certificate. X129 PR 1 (1.4) removes it in code (`default_nuisances`, `USER_LEARNER_REASON`) | X6 threads | Rewrite the plan text; register item 63 and PR F, (a2) without a defaults-only condition; follow X129 PR 1 |
| X130 | `plan.md:9-11` | Cites only the 2026-11-29 decision. Content already certifies nothing (out of scope, `:140-153`) | X130 | Cite the 2026-11-30 line; no design change |
| R1 | `plan.md:1458` | No conflict. Its MTP keys sit beside `density_learner_family`, whose values X129 PR 1 changes | R1 | Rebase on X129 PR 1 if the code touches those keys |
| X94 | plan rev 3.3 section 0, 3.6, 5 | Already aligned (no network qualifier, no `excluded_learners`, S-a and S-b not registered) | X94 | none |

## Covered by X129 plan rev 6 (no other thread acts)

- X121 learned density: pinned `HistGradientBoostingClassifier` and `density_learner_signature` on
  `T-point-shift-learned-density` (1.2, 1.3).
- X75 guards (#914, #918, #920) and G40, G41, G61: the in-sample density family re-keyed to
  `known`, `donsker` or `adaptive`; out of fold `known` or `learned` with the bin rule (1.2).
- G42 (`GLM` and `regression: None` pins) and G56 (`LinearRegression` pin) (1.3).
- C5a in-sample learned rule (X11, T43) values renamed to `donsker` (1.2).
- Continuous-time survival defaults-only gates (1.4).

## Checked, no conflict

X5 (spline h and r arm is a reading; the correctly specified arm gates), X11 (b2)(1) (G66 keys no
learner), X54 (l) (frozen reader; its cells do not key learners), X81 (parametric mechanism: a
theory gate), X99, P1 (the EP sieve is part of the estimator), G29 and the sequential-baseline,
SNMM, cluster-jackknife and OVB parametric rules (stacked-score theory gates),
`adaptive-iptw-flexible-learner` (a theory-limit witness for an estimator that needs a parametric
mechanism), `guide/` (no learner rule outside `decisions.md`).
