# Records already stale on main (dry pass, D = e42b72ba)

Found while reading dry pass shard 1/2 (`claude/x151-screen-dry-out-1` @ fd62fa112e2,
`dry/1/out/classified.json`). Shard 2 is still running; this file grows when it lands.

## S1. Identity Wald intervals in records; main builds range-logit / MOVER / skew-t intervals

At D, 31 studies replay with the same estimate and standard error (to about 1e-16) but other
`ci_lower`/`ci_upper`. Checked by hand on `canonical-ltmle`, replicate 0,
`ey_regimen[always]`: estimate 0.787750, SE 0.019484. The committed interval
[0.749562, 0.825938] is the symmetric Wald interval. Main gives [0.747065, 0.823438], which is
exactly the logit interval of `docs/technical-reference/inference.md` (logit 1.3125 +/- 1.96 x
0.019484 / (p(1-p)), mapped back). Differences (`ate_regimen[...]`) move the same way (MOVER).
So the committed records were not regenerated when `interval_scale` (`range_logit`, `mover`,
`skew_t`) shipped. The `canonical-ltmle` record was written by cleverly 0.1.2 (c283b55d), and
no row of `tests/canonical/reruns-pending.md` or `provenance-revisions.md` covers it.

Second defect, which the re-run would carry: 118 study modules under `tests/studies/` write
`"inference_scale": "identity"` as a literal, while `estimate.ci` is now formed on
`estimate.interval_scale`. A regenerated row would label a logit interval "identity". The column
should be read from `estimate.interval_scale` (and `inference_estimate` checked against it)
before the consolidated re-run starts.

Shard-1 studies with interval-only or interval-led differences:
canonical-stratified-msm-identity, longitudinal-repeated-crossfit, mar-natural-course-tmle,
point-msm, learned-rule-cvtmle, learned-rule-compositions, learned-rule-learners,
learned-rule-contrast, learned-rule-optimal-value, learned-regimen-ltmle, learned-rule-ep,
eliminated-competing-events, hazard-multinode, isotonic-binding, stochastic-regimes,
canonical-ltmle, canonical-categorical-ltmle, mtp-pricing-censored, longitudinal-incremental,
categorical-incremental, canonical-ltmle-survival, canonical-ltmle-competing-crossfit,
longitudinal-repeated-ipsi, long-horizon-ltmle, long-horizon-sdr, option-ratio-trim,
boundary-node-ltmle, point-treatment-survival-crossfit, point-survival-curve,
point-treatment-survival-policies, known-node-mechanisms, sequential-baselines.

## S2. Refusal added after the record

`long-horizon-ltmle` and `long-horizon-sdr`: the property stream raises
`CapabilityError: .std_error is not defined here` at D (an LTMLE/SDR regimen estimate now
withholds inference), while the committed property rows carry standard errors and coverage.

## S3. Replay failures to settle before the final replay

- `ctmle-oat-per-arm`: `KeyError 'gn_max_abs_diff'` (committed schema vs runner).
- `deep-ltmle-stack`: needs torch on the replay host.
- `few-cluster-arm-means-cross-fitted-ltmle`, `survival-ctmle`: per-study timeout.
- Five streams not replayable by the tool (e.g. `two-phase-tmle-small`); need adapters or stay
  in the re-run.

All of S1 and S2 are already in the re-run set; routing them gives each an owner for the
stale evidence on main and for the label fix before the run.
