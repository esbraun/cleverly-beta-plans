# X276 plan review 3

**Verdict: amend then implement.** Plan rev 3, read at plans commit `8c7a9bfd`. Code read at
cleverly-tmle `8777b639`. The amendment is one bullet of section 4 and one line of T6. It needs no
further review.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 0 |
| minor | 1 |
| nit | 0 |

## The two findings of review 2

| finding | status | evidence |
| --- | --- | --- |
| 1, placebo verdict through the method axis | resolved | The mapping is in `path_method` only. Own run, two visits, n = 2,000, five folds, 20 replicates, no patch: native reports "passed", the empty fit "no pass or fail". Plan rev 3 leaves that path as it is |
| 2, alternative of the refusal | resolved in text | Constructors: native accepts `cluster_variance="jackknife"`, and `replicate_variance="refit"` with `n_folds=1`. It refuses refit at the default folds. The placement opens the finding below |

## New finding

1. **minor. The stated placement of `EMPTY_GUARD_VARIANCE_REFUSAL` hides other errors.** Section 4 puts
   the record in `_settings_refusal`, "after the present checks", and says any invalid value keeps the
   base error. `_validate_settings` (`drift.py`) calls `_settings_refusal` before
   `super()._validate_settings()`, so the record comes before every base check. Own run of the
   constructor with the record placed as written, `guard=()`:

   | settings | main | as written |
   | --- | --- | --- |
   | jackknife, `replicate_variance="bogus"` | `ValueError` | new refusal |
   | refit, `cluster_variance="bogus"` | `ValueError` | new refusal |
   | jackknife with `alpha=2.0`, `n_folds=0` or `max_iter=0` | `ValueError` | new refusal |
   | refit, `variance="policy_weighted"` | `REPLICATE_POLICY_WEIGHTED_REFUSAL` | new refusal, whose alternative native then refuses |

   No fit or number is wrong, but the first two rows contradict the plan's own sentence, and T6 does
   not test them.

   Remediation: leave `_settings_refusal` alone and override the hook that raises the false text today.

   ```python
   def _jackknife_configuration_refusal(self, route):
       if route is not None and not self.guard:
           return EMPTY_GUARD_VARIANCE_REFUSAL
       return super()._jackknife_configuration_refusal(route)
   ```

   `_replicate_configuration_refusal` (`estimator.py:7100`) calls this hook for the refit, after its
   own two-variance and policy-weighted rows. Own run with the override: every row of the table keeps
   its error on main, both settings together keep the base refusal, either setting alone gives the
   new record, and the corrected guard keeps its text. The "exactly one of the two" condition is then
   not needed. Add to T6 one invalid-value case and the case with both settings.

## Checks

- **(1) Fixes against the code:** no finding beyond the one above.
- **(2) `path_method` mapping: no finding.** It has one caller, `path_calibration_configuration`
  (`_interpretation.py:910`), so it reaches only the path rows. The four rows with method `LTMLE` cite
  cells LF1, LF2, LF3, LF4h and LF4c. All five are fitted by `ltmle()` in
  `tests/studies/longitudinal_calibration.py` with `survival_model="hazard"`. They use
  `targeting="one_step"`, which does not matter here: the readings use the stored initial hazards, and
  native's per-horizon fit already matches these rows. Own run inside the scope (six visits,
  n = 4,000, ten folds): the p-values of the empty fit equal native's on both clocks. With the mapping
  the empty fit is licensed exactly where native is, and the corrected fit stays descriptive.
- **(3) Refusal text: no finding.** Both routes of the alternative construct, and a clustered
  jackknife fit of hazard `LTMLE` ran and reported `variance_source` `jackknife`. The refit was
  constructed and not fitted. The placement is the finding above.
- **(4) Contradictions elsewhere in the plan: no finding.** Section 2 ("No label is granted beyond
  measured evidence"), section 7 and T8 agree with the narrowed mapping.
- **(5) `rows/X320/scope.md`: no finding.** The native verdict reproduces. Cell `L1` sets no
  `survival_model`, so it ran the default `iterated_mean` with treatments `A1` and `A2`. The anchors
  (512, 578, 812, near 1433, near 2420) are right. The first step also covers the reverse fault: the
  E-value row measured hazard fits, and its scope does not exclude an iterated-mean `LTMLE`.

## Remediation (plan rev 4)

| finding | decision | section changed |
| --- | --- | --- |
| minor | adopted as proposed | 4, 5 (T6) |

No blocker or major is left, so the review loop ends here.
