# Records already stale on main (dry pass, D = e42b72ba)

From dry pass shards 1/2 (`claude/x151-screen-dry-out-1` @ fd62fa112e2) and 2/2
(`claude/x151-screen-dry-out-2` @ ab6fcd36477). Both shards combined: `combined-classified.json`.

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

**No label fix is needed, before a re-run or after.** The studies write `"inference_scale": "identity"`
as a literal, and that is correct: the column is the scale of `std_error` and `inference_estimate`,
not the interval rule. `validate_replicates` rejects `range_logit`, `mover` and `skew_t` there
(cleverly-tmle #1232). An earlier version of this page called it a defect.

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

Shard 2 adds: canonical-categorical-ltmle-crossfit, canonical-ltmle-competing,
canonical-ltmle-crossfit, canonical-ltmle-survival-crossfit, deterministic-regimes,
hazard-time-varying, incremental-interventions, learned-rule-cvtmle-boundary,
learned-rule-in-sample, learned-rule-intermediate, learned-rule-split-mean, learned-rule-strata,
long-horizon-categorical-ltmle, longitudinal-incremental-dropout, longitudinal-repeated-outcome,
longitudinal-repeated-sdr, option-markov-order, option-stopping-ltmle,
point-survival-curve-crossfit, point-survival-hazard, point-treatment-survival,
separable-effects, stacked-mar-natural-course-cvtmle, structural-nested-mean, survival-dr-tmle,
survival-node-bounds. About 57 studies in all.

## S2. Refusal added after the record

`long-horizon-ltmle` and `long-horizon-sdr`: the property stream raises
`CapabilityError: .std_error is not defined here` at D (an LTMLE/SDR regimen estimate now
withholds inference), while the committed property rows carry standard errors and coverage.
Shard 2 adds `learner-assessment-longitudinal` and `long-horizon-categorical-ltmle` (same
refusal) and `structural-nested-mean` (property stream: `MethodConfigurationError`, the
one-split two-fold refusal added after the record).

## S2b. Other result columns that moved at D with no recorded regeneration

- `shift-policies`, `point-shift-learned-density`: `truth` differs in both streams.
- `small-sample-wald`: not a move. The tool compared a missing value in the committed parquet with
  an empty string in the replay. With the two read as equal, 12 replicates of every group match
  on all 936 rows (the #1232 thread's check). Normalise this before any further use of the tool.
- `canonical-ctmle-sequences`: primary raises `RuntimeError` (the R rows lack the
  selector-path columns the runner now expects).
- `ctmle-oat-per-arm-strata-missing`: same `KeyError 'gn_max_abs_diff'` as
  `ctmle-oat-per-arm`.

## S3. Replay failures to settle before the final replay

- `ctmle-oat-per-arm`: `KeyError 'gn_max_abs_diff'` (committed schema vs runner).
- `deep-ltmle-stack`: needs torch on the replay host.
- `few-cluster-arm-means-cross-fitted-ltmle`, `survival-ctmle`, `continuous-time-survival`,
  `refuter-calibration-continuous-survival`: timeout or crash at the 1,800 s limit.
- Five streams not replayable by the tool (e.g. `two-phase-tmle-small`); need adapters or stay
  in the re-run.

**Outcome (2026-12-22).** Under the rerun rule these studies stand: cleverly-tmle #1232 (`4b1b2f40`)
lists all 62, with `few-cluster-adaptive-learners`, in `tests/canonical/recorded-before.md`. None
re-runs. On S2, over 40 draws of each long-horizon cell at n = 4,000 only the `support_loss`
cells withhold inference.

## Tool follow-ups (before the final replay; need a review)

- Wall-time columns (`seconds`, `record_seconds`, `read_seconds`) are compared as results and
  send `drtmle-one-wrong`, `inverse-weight-calibration`, `longitudinal-calibration`,
  `survival-calibration-continuous`, `band-t-reference` and `cumulative-bound-rate` to the
  re-run. They should be excluded by a declared list, with the review confirming each is timing.
- About 20 studies are unscreenable only because an extra file aggregates over all replicates
  ("not comparable at K"). Either rebuild those extras from the replayed replicates, or accept
  that they re-run.
