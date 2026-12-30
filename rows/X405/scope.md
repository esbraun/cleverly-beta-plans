# X405 scope: studies whose runners stop, so they cannot be run again

Found while X398 refitted committed draws. The committed results of these studies stand. The defects matter when one of
them has a reason to rerun, because the run then stops or has no rule for what it meets.

**Severity S3.** No result, interval or label is wrong. A rerun cannot finish.

**1. Refuter studies: a set that JSON cannot write.** X341 (cleverly-tmle `e4d742a3`) added `uncounted_models`, a `frozenset`, to the fit configuration that a refutation
result carries. The property runners call `json.dumps(result.configuration, sort_keys=True)` and stop with `TypeError: Object of type frozenset is not JSON serializable`.
Seen at `0bee25ff` and `15be3f69`.

- `refuter-calibration-longitudinal` (`tests/studies/refuter_calibration_longitudinal_properties.py:144`)
- `refuter-calibration-band`
- `refuter-sampled`

The plan decides whether the library should give a configuration that JSON can write, since a user can meet the same error, or the runners should convert it. It also adds a check
that fits one draw of every registered property runner, or says why not: nothing fails today when a runner stops working.

**2. Learned-rule studies: a withheld interval.** Since X337 the library withholds an interval as `separated_score_plugin` where the targeting score has no finite solution. Two runners raise
"a non-finite estimate or standard error (rule L4)" on such a draw.

- `learned-rule-fold-covariance` (gated; the draws are in [learned-rule-withheld.csv](learned-rule-withheld.csv)): 36 of 600 `fold_targeting` draws, 12 of 600 `levels`, 9 of 600 `strata`, 19 of 2,300 at 500 rows. A search among the most extreme draws also found one in `constant_effect`, a gated setting.
- `learned-rule-optimal-regret`: 4 of 328 draws of the `small_constant_effect` cells, which are diagnostics.

The plan declares how each study reads a withheld interval before any rerun. The choice matters for the first: counted as misses, those three cells fall below their gate of .92; among shown
intervals they keep it.

**Out of scope:** a rerun of any of the five, and any change to a gate.
