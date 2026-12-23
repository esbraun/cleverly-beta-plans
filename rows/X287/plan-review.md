implement

X287 rev 1 at plans `21c98ca4596071a0170fdf9e75ba08bfe5b0ba53`, code `29ac96dbf4810380447fa3cb180ca5039a3d71da`. No prior decisions. Static review only.

Blockers 0, majors 0, minors 1, nits 0.

| Verified plan claim | Verdict |
| --- | --- |
| Scope and sources | EFA-104 at the linked revision, line 4553, matches the acceptance criteria. The cited roadmap, architecture and development sections support the proposed fast checks and docs review. No new literature claim. |
| Actual measurements | Full-refit scorer lines 187, 232–261, 290 and 326–334 select ATE truth, estimate and percentile coverage. Known-mechanism lines 179–206 and 355 score the raw ATE interval against ATE truth. Both evidence tables agree. See finding 1 on the control. |
| Identification and remainder | Pass. The arm curve centers at the intervention mean and the drift is the stated product, zero for correct known treatment probabilities. Differencing cancels common errors, so coverage of paired differences cannot certify levels. No reduced fit on an estimated index or new interval. |
| Families and aliases | Pass. _support.py lines 2035–2045, 3360–3363 and 3958–3966 confirm the family subset test. _support_rows.py lines 379–387 and 2029–2037 impose P1 only on T01.binary bootstrap. T31 can retain ATE in a mixed request while demoting RR. Binary arm collapse in targets/base.py lines 151–183 and labelled ey outputs in targets/builtin.py lines 615–632 make positive equality with ate appropriate. Include ey alongside ate as a useful extra witness against a future two-name denylist. |
| Attachment and composition | Pass. The cited TMLE and results.py paths pass one classification but iterate resolved names. Restrict before finalization to preserve existing exclusions and incomplete counts. Derived summaries combine parent records independently of the chosen contrast name. No projection, longitudinal or BCa change. |
| Exports and tests | Pass. The cited _summaries.py and influence.py paths consume attached support and the optional measured setting. Check to_frame alongside to_dict and the short representation. Separate requests, both joint orders, numerical baselines and the settings matrix distinguish the mutations. test_ltmle_bootstrap.py lines 286–296 confirm that the shared carrier is longitudinal. Replacing it for point rows is necessary to exercise the count gate, with no relaxed assertions or exemptions. |
| Studies and nuisances | Pass. Existing scorer definitions settle attribution. No numerical or evidence expansion, so no study, sizing or rerun. No learner added, inspected by the gate, certified or recommended. LogisticRegression in the existing classification fixture only constructs test cases. |
| Plots, assessment, docs and questions | Pass. No added capability or support key. Grep of docs and tests found no X287 or EFA-104 entry. The cited inference and evidence pages cover the changed claim. No open decisions. |

1. **Minor**. Plan §0 describes a shrunken control in the point-cell discussion. The generic scorer includes it only when enabled (full_refit_bootstrap_properties.py lines 247–249). tests/studies/canonical_full_refit_bootstrap.py line 91 sets control to False for boot_ate_point_tmle, pinned by tests/unit/test_full_refit_bootstrap_cell_design.py line 39. Clarify that the point cell scores only the positive interval. This does not affect the target restriction.
