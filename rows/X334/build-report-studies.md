# X334 study build, revision 19

## Open questions

**Hold registered draws for plan review.** The estimated joint pass chances were **27.60%** for correlated contrast and **0 of 2,000** for hazard. The MTP joint chance awaits 627 LTMLE boundary draws. No newly red supported verdict or library defect emerged from the completed readings. This is not clearance for the 88 unaffordable groups or the dependent slope.

The smallest hazard rung has a control that cannot fail with complete data. Of 800 fits, counts through 742 have a 99% upper coverage limit below .95. Counts from 742 have a lower limit of at least .90. [All 801 counts](evidence/studies-build/resolution.csv) pass the disjunction. No wrong interval can defeat this gate alone. I left it and all other limits, labels, laws and counts unchanged.

The diagnostics also put the proposed computing budget in question. The three studies would take about **343 core-hours** together on this machine. No registered sample was drawn, committed or pushed.

## Committed cells

At `d68f6ab2` the 20-key scan of 85 studies identified 428 readings in 32 studies, including 12 derived slopes. It established that revision 15 inflated SEs enough to invalidate two studies. It held coverage fixed in the SE screen and could not settle close gates. Revision 15 stands at one decision. With several decisions the added variance T applies only when the SE factor exceeds 1.3 × (1 + 10⁻⁹), and the flag makes the interval experimental.

The [549-group screen](evidence/studies-build/audit-screen.csv) has 97 possible changes at endless width, including 19 outside the earlier new-rule list. The [428-row table](evidence/studies-build/readings.csv) gives group, gate, old and new verdict, keys refitted, factor, timing and ledger key. Committed columns lacked the moments and sharing information needed for exact selection. I used full eligible key sets, placing the refitted standardized distances and SE ratios on the committed values. Maximum absolute replay differences were 3.73 × 10⁻⁷ in estimates and 6.28 × 10⁻⁸ in base SEs. Counts below are group-replicate readings. Shared fits contribute to several groups.

| Study | Green stayed green | Red stayed red | Refitted | Largest mean factor | Deferred groups and hours each | Ledger |
|---|---:|---:|---:|---:|---|---|
| canonical-ltmle | 8 | 0 | 8,400 | 1.07056 | — | yes |
| canonical-ltmle-crossfit | 8 | 0 | 8,400 | 1.01150 | — | yes |
| hazard-multinode | 9 | 0 | 21,600 | 1 | — | yes |
| long-horizon-categorical-ltmle | 0 | 0 | 0 | — | 17 × 10.20–62.80 | open |
| long-horizon-ltmle | 0 | 0 | 0 | — | 6 × 6.43–43.41 | open |
| long-horizon-sdr | 2 | 0 | 2,400 | 1 | 17 × 3.41–26.93 | open |
| longitudinal-incremental-dropout | 0 | 0 | 0 | — | 11 × 5.09–46.21 | open |
| longitudinal-mtp | 21 | 1 | 23,200 | 1.00062 | 2 × 4.80–17.62 and one slope | open |
| longitudinal-repeated-crossfit | 2 | 0 | 800 | 1 | — | yes |
| longitudinal-repeated-ipsi | 6 | 0 | 9,600 | 1 | 10 × 7.21–20.45 | open |
| longitudinal-sdr | 5 | 0 | 8,000 | 1 | 1 × 23.02 | open |
| mtp-boundaries | 4 | 0 | 0 | — | 17 × 5.59–124.09 | open |
| mtp-pricing | 10 | 2 | 12,000 | 1.43214 | — | yes |
| stochastic-categorical-ltmle | 12 | 0 | 13,600 | 1 | 1 × 5.73 | open |
| vector-mtp | 2 | 0 | 10,000 | 1.00004 | 6 × 5.79–47.71 | open |
| weighted-ltmle | 8 | 0 | 8,400 | 1.05517 | — | yes |
| weighted-ltmle-crossfit | 8 | 0 | 8,400 | 1.03682 | — | yes |
| Total | 105 | 3 | 134,800 | | 88 and one slope | 7 |

The totals include unchanged point-only and endless-width readings and five slopes with 800 additional control keys each. The remaining 186 readings retain revision 15 and 45 belong to the invalidated declarations. [Ledger](evidence/studies-build/ledger.csv) lists the seven settled multi-decision studies and 13 single-decision studies. [Deferred keys and costs](evidence/studies-build/over-budget.csv) lists 77 supported and 11 experimental probe labels. No full refit above three core-hours was started.

The longitudinal MTP categorical calibration row stayed red with coverage .943 → .9465 and no flags. Both five-decision price-down rows stayed red. LTMLE had 583 flags, factor 1.43214 and coverage .920 → .996. SDR had 582, factor 1.42096 and .923 → .994. The vector classifier had one flag in 10,000.



## Diagnostic pilots

[Fit summaries](evidence/studies-build/pilots.csv) retain the tails, labels, losses and paired readings. Each complete conditional pilot used 1,000 draws. The contrast pilots lost or withheld one primary and two empty-side intervals. All other complete conditional samples supplied their intervals. A loss misses both tails and cannot help a negative coverage control.

| Contrast | Plan coverage | Observed reported coverage | Diagnostic or wrong rule |
|---|---:|---:|---|
| primary | .955 | .951 | below .019, above .031 |
| rare_tilt | .955 | .970 | MOVER below .142 vs .139 planned |
| rare_tilt_down | .957 | .954 | MOVER above .077 vs .083 |
| small_tilt | .951 | .953 | MOVER length 1.872 vs 1.87 |
| thin_tilt | .964 | .975 | above .014, Wald .049, reversed .036 vs .021, .052, .043 |
| static_pair | .955 | .957 | below .025, above .018 |
| subset_pair | .960 | .951 | below .033, above .016 |
| hidden_side | .998 | .995 | without T .839, length 1.423 vs 1.42, wide reach 1.560 |
| empty_side | .998 | .995 | without T .492 |
| graded_pair | .998 | .998 | whole group .838 |
| two_parts | .963 including losses | .999 | without T .848 |
| tied_parts | .996 | .999 | without prediction ordering .799 vs .790 |
| low_correlation | .983 including losses | .999 | MOVER .864, without T .907 |
| two_ways | .960 | .949 | length 1.019 vs 1.019, wide reach 1.052 |
| policy_pair | .964 | .948 | first .947, unflagged .948 on 990 |
| two_stochastic | 1 | 1 | first .675, plain squares .686 vs .682 |
| half_hidden | 1 | 1 | first .829, unflagged 1 on 626, flagged .374 vs .430 |
| none_hidden | .975 | .975 | first .961, unflagged .971 on 712, flagged .288 vs .275 |

Multiplying reach by 1.25 flagged .636 at `none_hidden` against .615 predicted and the .45 limit. It broke the 1.50 length limit at `hidden_side`. A 1.5 multiplier broke 1.03 at `two_ways`.

The next table gives plan → pilot. SE/SD and coverage without T use the library limits. The option normal and Wald controls are separate.

| Cell | SE/SD without T | Coverage without T | Flagged | Reported coverage | Conditional coverage and pilot count | Mean SE factor |
|---|---|---|---|---|---|---|
| Hazard rule | .965 → .998 | .947 → .948 | .63 → .650 | .983 → .982 | .959 → .954 on 350 | 1.39 → 1.394 |
| Hazard policy | .953 → 1.015 | .950 → .955 | .44 → .456 | .985 → .984 | .976 → .970 on 541 supported | 1.24 → 1.249 |
| Cross-fitted policy | 1.074 → .983 | .970 → .959 | .49 → .476 | .985 → .983 | .971 → .968 on 524 | 1.26 → 1.261 |
| Pricing LTMLE | 1.054 → 1.141 | .980 → .981 | .48 → .455 | .992 → .994 | .985 → .989 on 545 unflagged | 1.24 → 1.231 |
| Pricing SDR | 1.089 → 1.125 | .979 → .977 | .42 → .439 | .996 → .996 | .993 → .995 on 561 | 1.22 → 1.227 |
| Boundary SDR | 1.084 observed | .977 | .003 | .977 | .977 on 997 | 1.001 |
| Boundary LTMLE, plan only | 1.07 | .952 | .02 | .952 | .951 on 61 | 1.01 |

Hazard reported SE/SD was 1.372, 1.244 and 1.215. The rule’s unflagged misses were .040 and zero. The band covered .951 without T, .952 reported and .956 on 342 supported bands, against 67 supported in 200 plan fits. The pricing reported SE/SD values were 1.388 and 1.361. Option normal and curve Wald coverage were .975/.916, .972/.921 and .969/.942 for pricing LTMLE, pricing SDR and boundary SDR respectively.



## Design chances

I fixed the [resampling rule](evidence/studies-build/design-rule.md) before opening boundary outcomes in this continuation. The previous run had printed first fits and an SDR summary. I cannot claim the original run was blind.

For each fit set draw 2,000 samples of the declared size with replacement in replicate order, using NumPy SeedSequence with 33419401 and the label bytes. Keep each fit’s estimates, labels, losses, bands and controls together. Use independent primary and calibration streams and 10,000 inner draws where the registered percentile rule applies. Take the share passing each gate and the share passing all gates on the same simulation indices. Require all 1,000 conditional keys. Never extrapolate a prefix. Refer any joint result below .90 to the plan owner before a run.

All listed probabilities are empirical design estimates. All gates absent from the exceptions below scored 1.000 among available readings. The linked tables name each gate, probability and wrong rule.

* [Correlated contrast](evidence/studies-build/examples-correlated-contrast-interval.csv) had 107 readings. **Joint .2760**. The upper coverage gates passed .2975 at thin tilt and .9320 at rare tilt. The reversed-sign paired gate passed .9990. At thin tilt the pilot’s .975 already exceeds the largest passing fraction of .97375.
* [Hazard](evidence/studies-build/examples-hazard-time-varying-multinode.csv) had 174 readings. **Joint .0000**. The 2,000-subject ladder coverage gates passed .0000 for contrast and .2490 for policy. Their pilots covered 177 and 184 of 200. Risk and contrast calibration SE passed .8900 and .9885. Primary coverage passed .9650 for policy risk at visit two and .9965 for always versus never at visit one. Mechanism-correct bias passed .9990 for contrast, .9965 for policy and .9990 for targeted contrast. Continuation-wrong policy bias passed .9970. At 8,000 subjects contrast and policy bias passed .9870 and .9945, policy coverage .9860. Spread slopes passed .9970 and .9990. The smaller, unconditional pilots make these projections sensitive to sampling noise.
* [MTP](evidence/studies-build/examples-mtp-policy-variance.csv) had 174 available readings. **Joint pending**. The available subset passed .9895. Pricing LTMLE tau5 tail contrast coverage passed .9990, pricing SDR tau5 mean Wald .9985 and pricing LTMLE tau2 contrast SE clause .9995. Twin calibration SE passed .9990 for p4, .9970 for p5, .9990 for p5 SDR and .9975 for upward oracle tau5. The remaining boundary family, including its controls, must enter before a joint value is reported.

The design used the existing diagnostic MTP pilot for unaffected nonconditional fit sets and 200 supplementary draws per hazard robustness and ladder set. Pilot rows lack the original nuisance arrays. The parts probabilities therefore check retained variance, applied amount, flag and label identities, conditional on the independent calculation succeeding. The declaration itself checks T, amount, SE, both ends, reason and label against the fitted records on the first 200 positions. No full registered parts result exists.

## Boundary handoff and cost

[Runner instructions](../../../tmle/tests/studies/mtp-boundary-pilot.md) accompany the driver. The seed is the first uint32 from SeedSequence with 33419291, cell bytes and zero-based index. [LTMLE](evidence/studies-build/boundaries_ltmle_p4.parquet) contains 0–372, **first missing 373**. [SDR](evidence/studies-build/boundaries_sdr_p4.parquet) contains 0–999. No boundary fits were added here. Copy the two files to `pilot` and use the documented single-thread environment from the library checkout.

```sh
for j in 2 3 4 5 6 7
do
    python -m tests.studies.mtp_boundary_pilot boundaries_ltmle_p4 pilot --shard "$j"
done
python -m tests.studies.mtp_boundary_pilot boundaries_ltmle_p4 pilot
python -m tests.studies.mtp_boundary_pilot boundaries_sdr_p4 pilot
```

At 24.3984 and 24.3115 CPU seconds per draw, the full pilots cost 6.78 and 6.75 CPU hours. A 125-draw shard costs .85 or .84 hours. LTMLE has 4.25 hours left. The merge identified the gap and accepted SDR. The historical fits did not save peak memory. The SDR merge peaked at 242,933,760 bytes. I could not verify the 14 GB fit ceiling. Run one shard at a time until the new per-draw peak readings are available.

| Study | Plan core-hours | Estimated | Shards | Hours per shard |
|---|---:|---:|---:|---:|
| Correlated contrast | under 3 | 3.98 | 8 | .498 |
| Hazard | 17–25 | 44.64 | 32 | 1.392–1.399 |
| MTP | at least 16 | 294.52 | 128 | 2.279–2.399 |

[Fit-set costs](evidence/studies-build/costs.csv) and [shards](evidence/studies-build/shards.csv) use two-draw smokes. MTP included eight primary sets and 21 property sets. Updated phase estimates in core-hours are 58.52 primary, 82.51 policy variance, 34.40 policy calibration, 94.51 interval calibration, 1.46 reporting calibration, 15.39 SDR default pseudo and 7.73 tail option. All phases were smoked through their study methods. The new wrapper used saved smoke rows for most MTP groups and ran selected pricing groups directly.



## Files changed and verification

The three [declarations](../../../tmle/tests/studies/x334-declarations.md) use separate pending records so the original registry still describes the historical runs. In `tmle/tests/studies` I added `x334_fits.py`, `x334_parts.py`, `x334_driver.py`, `x334_gates.py`, `x334_design.py`, `x334_nested.py`, the declarations, and the boundary script and instructions. The contrast and MTP property drivers now accept already fitted data. I added `tests/unit/test_x334_design.py`, mapped its tier in `tests/tiers.py`, and updated `tests/canonical/recorded-before.md` and 23 method pages. The earlier build already supplied the required asymmetric audit, key filter and inference-status changes. Library files and `tests/ci-budget.json` are unchanged.

The seed roots are 33419501/2, 33419503/4 and 33419505/6. The initial 32-bit design had six collisions. Before any registered draw I put replicate plus one in the high word of the new registered seeds. The check covered 200,000 planned and 25,800 diagnostic positions, including the pending suffix. It does not certify unrelated future studies.

The [evidence directory](evidence/studies-build/README.md) contains the scripts and tables. Progress is in `scratch/progress.md`. Checks used the checkout’s `src` and root first on PYTHONPATH, with the import verified, bytecode disabled and separate temporary directories.

| Command or check | Last result |
|---|---|
| `audit.py fit`, `verdicts.py`, `ladder.py`, `table.py` | 134,800 readings. Screen 549, turnable 97, outside 19 |
| `streams.py`, `checkpoint.py` | 225,800 distinct positions. 373 and 1,000 saved |
| `x334_driver --smoke`, `mtp_smoke.py`, `smoke_check.py` | 144, 309 and 171 summary rows on the smoke inputs |
| `pytest -qs tests/unit/test_x334_design.py` with external pilots, split by MTP | 15 passed, 2 deselected. 2 passed, 15 deselected |
| `gate_examples.py`, `overview.py` | 107, 174 and 174 readings. Resolution 742, 742, zero failing counts |
| `CLEVERLY_TEST_TIER=static pytest -q -n 4 --dist loadgroup tests/unit` | 15 failed, 12,133 passed, 1 skipped |
| `ruff check .`, `ruff format --check .`, scoped `git diff --check` | All checks passed. 4,054 files formatted. No whitespace errors |
| `mypy`, then `mypy --follow-imports=silent` on new modules | No issues in 413 and 8 files |
| `pytest -q` on the three study families, asymmetric audit, inference status, provenance, ledger and tiers | 4 failed, 1,682 passed |
| `pytest -q` on evidence framework, property helpers, pages, budgets, ledger and design | 766 passed, 3 skipped without external inputs |
| `pytest -q tests/unit/test_method_evidence.py -k` with ledger and declaration slugs | 54 failed, 1,737 passed, 303 skipped, 16,061 deselected, 36 errors |

The static failures were 13 existing Bash access failures and two ledger cases missing `continuous_time_longitudinal/longitudinal-rows.csv.gz`. The four audit failures needed `tmle3_stratified/{interval-audit,property-replicates,replicates}.parquet` or `asymmetric-refit/canonical-ltmle/settle.csv`. All method-evidence failures and errors came from three additional substring matches. Missing under `tests/canonical` were the replicate tables of `learned_rule_contrast_comparators`, `mtp_pricing_censored` and `point_survival_curve_crossfit`, the first study’s `harness.csv.gz` and the latter two property-replicate tables. No exact requested slug failed that selection. The full suite, full-size shard collection, remote peak memory and the completed MTP joint projection remain unverified.

