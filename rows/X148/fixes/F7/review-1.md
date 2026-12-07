# X148-F7 plan review 1 (Opus medium, fresh subagent) and dispositions

Reviewed rev 1 at cleverly-tmle 5910890f. Verdict: not ready (2 blockers, 5 majors). Probes
p1-p4 in the reviewing session's scratch. Dispositions, folded into rev 2:

| item | severity | disposition |
| --- | --- | --- |
| B1: k x k storage is not exact: a derived estimate's skew-t interval reads df and acceleration from the derived curve; `median_derived` needs per-draw curves; MSM means build `phi' IC` | blocker | rev 2 stores each draw's full estimates with curves (generalizing `RepeatFit.projection`), reuses `median_covariance` and `median_derived` as `LongitudinalResult` does; cost R k n floats stated |
| B2: `make_estimate` owns the rule-to-variance map; clustered fold-evaluated diagonal off by 13% (p4), and `contrast(ey1 - ey0).variance` is 1.133 times `ate.variance` | blocker | rev 2 threads the validation partition into `make_estimate` and the derived-estimate builders for the clustered case, refusing where none exists; every caller that copies a rule is listed. The clustered gap is a wrong variance on a supported path: severity of F7's clustered part raised to major in the finding |
| M1: unclustered folds need no partition (`n^-2 sum phi phi'` is exact, also for the mean over splits) | major | adopted |
| M2: interval effect is rounding (curve means ~1e-12 sd), but the study list was incomplete | major | rev 2: one measurement script over every study module that sets `cv_evaluation`; regenerate nothing below rounding |
| M3: refusing bands under the new rule would break default learned-rule strata fits | major | rev 2 allows bands under `fold_evaluated` (curves are mean zero; multiplier draws stay as today), with a test |
| M4: bootstrap of a repeated contrast would be a different estimator | major | rev 2: a repeated point `contrast()` or `ratio()` attaches no bootstrap summary, and says so |
| M5: `_strata.py:919` stratum mixture, `mean_over_splits`, ATMLE `form="cv"` declare centered | major | rev 2 includes the stratum mixture and mean over splits; ATMLE `form="cv"` (a fold-centred variance, not the second moment) is checked and either given its own matching rule or named out of scope with the reason |
| minors: withheld inference choice; bit-for-bit wording; all `covariance_rule` reads; tests and docs that flip; stronger mutation controls | minor | adopted in rev 2 |
| nits: redundant `names`; band out-of-scope reason | nit | adopted |
