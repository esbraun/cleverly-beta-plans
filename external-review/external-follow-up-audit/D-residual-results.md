# D residual adjudication at ac846b458c9

Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Library references below use that tree unless a historical revision is explicit. **The missing property selectors are reconciled. Row-wide calibration remains unproven.** Checking the actual limits against regenerated evidence uncovered a further [six-row discrepancy](#six-rows-retain-earlier-measurements). No studies, fits, numerical regrading or new probes were run for this review.

## What the reader resolved

The [brief](briefs/D-scope-residual.md), [reader](probes/D/scope_residual.py), [execution record](runs/evidence/scope-residual.jsonl) and [timing](runs/evidence/scope-residual.time) agree on the job. Exit 0, 0.66 s elapsed, 35,156 KiB peak RSS. [All 29 checks](runs/D-residual/checks.json) succeeded. The [index](runs/D-residual/rows.md) retains original support IDs, cell and family decisions. The [records](runs/D-residual/records.jsonl) additionally preserve descriptions, original flags, design, role and source pointers. The [source table](runs/D-residual/sources.jsonl) locates group, budget and reader definitions across 105 studies. I checked the compact totals and targeted records and source passages. The counts come from the deposit.

| Prior association | Quantity | Root-n slope | Contraction slope | Joint | Test | Witness | True / false |
|---|---:|---:|---:|---:|---:|---:|---:|
| Linked | 359 | 90 | 4 | 17 | 5 | 5 | 470 / 10 |
| Unlinked | 393 | 161 | 4 | 3 | 60 | 43 | 663 / 1 |

All 1,144 locations from the [supplement](D-supplement-results.md#accounting-and-controls) remained unique, with no exception, missing required quantity, nonpositive role, unbalanced failure, flagged ladder or count discrepancy. These rows had lacked independent maps. They have now been compared with study-specific selectors and, for the 251 derived slopes, the declared rungs and published input counts. A slope uses the maximum n and the pooled R, including a first control rung where declared. The ladder join checks its inputs, without independently estimating the slope or its precision. A witness can intentionally have no marginal estimand. Null sample sizes on the designated derived Riesz readings are allowed.

This accounts for the original **714 linked checks** as 214 direct maps, 20 failed-draw balances and 480 residuals. The **816 other checks** comprise 132 direct maps, 16 balances, four multi-arm verdict budgets and 664 residuals. The earlier 13 linked failures are the ten here plus three design II failures. The other two failures are the C11 cell here and T15 in the balances. The 72 adapter errors no longer imply missing evidence. No row has gained a citation by this accounting. In particular these counts do not replace the [original classified locations](D-scope-results.md#what-the-checkpoint-establishes).

**Control interpretation.** The static-only check rejects a callable. Six checks exercise count, size, loss, role and frozen identity, and three test rung discrimination, duplication and loss. The three changed inputs go through the decoder again. Holding the binary counts fixed and switching to three arms changes ATE to medium vs high and requires both count mismatches (8,000 and 146,600). The CDE W1 change moves the prefix from z0 to z1. The binary generated-design change moves the fitted recipe from oracle to estimated at fixed group and budget. Six further checks cover actual DR contrasts, which stratified slopes are read, CDE terms, intermediate-level names, all eight generated-design arms and extension band examples. Ten checks cover competing causes, engine guard, refit law, folds and bootstrap count, kappa recipe, DR budget split, stratum, reference, joint status and preservation of failures. The [earlier grouped reader inventory](D-supplement-results.md#remaining-mapping-limits-and-targeted-follow-up-design) remains the crosswalk for the 480 linked locations.

Passing these checks verifies the stated discriminators. The reader constructs identity from the source cell, checks positive role against the CSV and uses manually transcribed target rules as well as literals. It cannot detect every wrong rule with the same labels and counts. A band example checks one member per extension group. Witness categories are a subset of noncalibration checks. The linked 359 quantities include only 266 `interval_calibration` cells. Seven of those fail. The other 259 passing scalar cells include distinct laws, recipes and interval methods, sometimes on the same draws. A pass for one of them is evidence only for that configuration.

## All eleven negative verdicts

Locations refer to `tests/canonical/<folder>/properties.csv` including its header. Each record has zero failed outer fits and both cell and family false. The ordinary calibration rule uses the **entire** SE-ratio and coverage intervals against [0.93, 1.07] and [0.92, 0.98] (`tests/studies/evidence/registry.py` lines 55–59). Weighted LTMLE additionally uses [0.90, 1.10] for empirical and reported efficiency ratios (`weighted_longitudinal_properties_common.py` lines 50 and 630). These are bounds on simulation summaries. A small miss does not establish a defect in the estimator.

| Canonical location | Measured gate and observed miss | Row consequence |
|---|---|---|
| `drtmle` 11 | Treatment-correct pooled ATE, n=1,500, R=800. Coverage 0.9200, exact interval [0.8921, 0.9428] misses the 0.90 lower floor. | D01 retains this small-sample limit. The later rungs and passing contraction slope address different questions. |
| `drtmle` 16, 17 | Same n and R. Outcome-only and treatment-only correct bias intervals [0.00261, 0.00754] and [0.00680, 0.01208] cross their positive equivalence margins 0.00675 and 0.00723. | D01 pooled point limits remain. Neither failure applies to the D11 foldwise default. The correctly specified calibration at n=3,000 passes separately. |
| `full_refit_bootstrap` 2 | Clustered longitudinal always minus never, 60 clusters, n=1,500, R=4,000, 200 inner draws. Percentile coverage interval [0.9123, 0.9342] falls below the band. | The broad G01, G02, G05.in_sample links do not supply a supported clustered bootstrap. |
| `full_refit_bootstrap` 3, 8 | Five-fold longitudinal ATE and always mean, n=1,000, same budgets. SE-ratio intervals [1.2019, 1.3336] and [1.1663, 1.3066] and coverage upper bounds 0.9857 and 0.9848 exceed the bands. | The G01 and G02 links do not license this bootstrap. Keep all three refit failures experimental outside T01.binary. G02 has no bootstrap kind. The G05.in_sample key has point only. |
| `tmle_mar_arm_indexed_cvtmle` 26, 40 | L3 low vs high difference and log risk ratio with learned nuisances, n=2,000, R=2,000. SE-ratio upper endpoints 1.07137 and 1.07365 exceed 1.07. Both coverage intervals fit the band. | T26.three_arm states the Wald limit. Its term “conservative” describes the package disposition. Both ratio intervals include 1, so the upper-end miss alone cannot establish systematic overestimation. |
| `weighted_ltmle` 13 | Static always minus never, n=2,000, R=2,400. SE-ratio lower endpoint 0.92626 misses 0.93. | G03 ordinary weighted Wald limit. |
| `weighted_lmtp_ltmle` 13 | Same target and counts, cross-fitted. Empirical efficiency upper endpoint 1.10060 exceeds 1.10 even though coverage and SE ratio pass. | G04 has a distinct efficiency miss. Preserve its own Wald limit. |
| `ctmle_oat_per_arm_parametric` 19, unlinked | U-shaped law, corrected cubic kappa ATE, n=1,500, R=19,600. Coverage 0.96122, SE ratio 1.06796 with interval [1.05414, 1.08195]. | Explicit C11.binary limit despite the missing prior link. The linear sibling at line 22 passes. The linked ordinary ATE at line 7 uses another law and R=17,200. |

The relevant entries of `tests/studies/evidence/support_dispositions.py` are lines 432–459, 542–549, 575–582, 1145–1172, 1443–1461, 1486–1493 and 1543–1545. The refit script selects longitudinal data at `full_refit_bootstrap_properties.py` lines 280–334. The three experimental entries use the T01.binary exception for configurations outside that row. They do not demonstrate a failed binary point-treatment calibration.

## Six rows retain earlier measurements

**New S3 candidate for stale limits and evidence text.** The [captured row definitions](runs/D/grid_rows.jsonl) at lines 96–98, 108, 118 and 139 attach earlier measurements to current results. `src/cleverly/_support_rows.py` lines 2889–2892 describe the numbers as measured limits of red cells. Lines 2919–2954 supply the strings and 3457–3463 attach them. `src/cleverly/_support.py` lines 3495–3511 preserve limits on the returned support, including when a matched route is experimental. These are observed registry values and a source trace. The proposed fit check below has not run.

I compared each affected subject row with the **parent of its X151 F1+F5 regeneration commit** against the same family and cell in the pinned checkout. The earlier values reproduce the strings at display precision. For example, from the library root, `git show eaa39cf35a^:tests/canonical/drtmle/properties.csv` gives 0.915 coverage and [0.8864328, 0.9384840] for line 11. The new estimates can have the same bias while the uncertainty changes. These are Python readings. The fresh RM18 diagnostic samples and R comparisons have separate purposes.

| Row and regeneration | Attached former reading | Pinned subject reading and interpretation |
|---|---|---|
| D01 `eaa39cf35a` | `drtmle` 11 coverage bounds 0.8864–0.9385, lines 16, 17 SE ratios 0.9888 and 0.9671 | 0.8921–0.9428, 0.9901 and 0.9730. All three failures above remain. The separate 6,000-draw boundary diagnostic reads 0.9179–0.9354. |
| D02 `212cd1ea33` | `multi_arm_drtmle` 17 treatment-correct ratio 0.9998, 20 calibration coverage 0.9300–0.9597 and ratio 0.9258–1.0123, 22 n=500 ratio 0.9888 | 1.0022, 0.9321–0.9614 and 0.9281–1.0148, 1.0021. These still fail. Line 6's outcome-correct coverage 0.8988–0.9542 and bias 0.000900 still match. The property target is medium vs high. |
| D03 `150060010d` | `drtmle_stratified/summary.csv` 10 treated mean in V=2, coverage 0.9000, ratio 0.9388 | Python 0.9400 and 0.9692, now passes. Line 19 is R at 0.8925 and 0.9205, still fails. The underpowered paired ATE in V=2 is separate. |
| D03 same regeneration | `drtmle_stratified` 5, 9, 13, 17 treatment-correct SE ratios 0.9902, 0.9505, 0.9364, 1.0627. Line 27 V=2 ATE coverage 0.9069–0.9380, SE ratio 0.9294–1.0112 and reported efficiency 1.0296–1.0653 | Marginal, V=0, 1, 2 ratios 0.9963, 0.9630, 0.9504, 1.0977. Bias failures persist. Line 27 now reads 0.9372–0.9626, 0.9592–1.0438 and 1.0626–1.0999. Empirical efficiency still reaches 1.1237, so the cell remains red. |
| D09 `46be711f33` | `drtmle_mar_multi_arm` 12 calibration coverage 0.9287–0.9537, SE ratio 0.9294–1.0000 and reported efficiency 0.9980–1.0008 | 0.9305–0.9552, 0.9334–1.0043 and 1.0023–1.0051, now passes. This measures only low vs high at n=2,000 and R=2,400 (`multi_arm_mar_drtmle_properties.py` lines 95–97, 225–226). |
| C02.greedy `87d158a13e` | `multi_arm_ctmle_selector` 7 n=500 coverage 0.935 with interval 0.8965–0.9627 | 0.9475 with interval 0.9118–0.9720, now passes at R=400. The gated ladder uses the discrete selector with five folds (`multi_arm_ctmle_selector_properties.py` lines 54–59, 91–110). The matched point-only row uses in-sample greedy. Preserve withheld plug-in inference. The separate discrete calibration and greedy necessity still fail. |
| C10.in_sample `d04a8f6ef9` | `ctmle_derivative/summary.csv` 3 declared pair, coverage 741/800 (printed 0.9263), ratio 0.9318 | Python now passes at 743/800 and 0.9365. Line 6 R covers 742/800 at 0.9318. Matching the old ratio does not make R the source of the old coverage. |

### Distinguishing the sources

- **Row literals.** `fbfb6c158d` removed four obsolete LIMIT entries from `tests/studies/evidence/support_dispositions.py` for D03's primary, D09, C02.greedy and C10.in_sample. The printed limits survived. The basic row text at `_support_rows.py` lines 2123 and 2219 also still counts two red D03 truth cells and a red D09 calibration. The remaining D01, D02 and D03 red properties have live entries at disposition lines 271–319 and 432–499, using the older numbers in both files. Preserve the D03 paired comparison at lines 1473–1482. The current D13 foldwise comparator for the small stratum has a separate 0.9106 SE ratio, consistent with `stratified-dr-tmle-foldwise.md` lines 71 and 123.
- **Evidence pages.** The generated blocks match the current tables. `tests/studies/evidence/document.py` lines 1716–1748 replace marked blocks and locate the measured-values table. Free prose outside those blocks needs separate reconciliation. In `docs/technical-reference/method-evidence/`, compare `canonical-dr-tmle.md` lines 155, 160–162 with 341–345, `multi-arm-dr-tmle.md` lines 67, 78, 81, 83 with 198–203, `stratified-dr-tmle.md` lines 50–51, 102, 142–143 with 111 and 130–133, and `randomized-multi-arm-missing-outcome-dr-tmle.md` line 78 with 98–99. In `selector-based-multi-arm-c-tmle.md` lines 151–163 both the null-size and n=500 readings are called red, while lines 69 and 77 pass. The null rejection rate is 0.0575 at n=1,200, R=400 (`properties.csv` line 15). In contrast, `ctmle-derivative.md` lines 65–84 correctly distinguish the earlier MOVER sample and the regeneration but still promise the attached numbers are the row's measurements.
- **Attribution.** `87d158a13e` identifies the selector artifact update. Although its title names `9029c60e`, the pinned manifest reports subject `692839d8`. These comparisons rely on the file revisions, without inferring which executable created each draw. No comparator is declared for that selector. The binary and multi-arm DR manifests each name Python `daf64b25` separately from R `drtmle` 1.1.2. D02's targeted seed repairs predate `212cd1ea33`. The receipt of earlier results by the row text is reproducible regardless of the mechanism of the numerical change.
- **Disposition.** Keep currently failing clauses, identify removed limits as historical if retained, and reconcile row prose, numbers and method-page narrative with the same subject and study version. Distinguish the discrete five-fold diagnostic from the greedy point key. No evidence here changes an implemented estimator, establishes a new calibration failure, supports turning on withheld intervals, or extends D08 or D10.

### Fixed public check proposed for independent verification

From the pinned library root in the audit environment, run the following once with `python -B` after review. Use one native thread. It uses the study fixtures only for small input frames and the derivative constructor and declared pair. It invokes the public fit methods on one sample per route and records the actual label and limits, including experimental outcomes. The sample checks propagation, without estimating coverage. Preserve warnings and exceptions and mark an absent expected row inconclusive. Accept a match on the intended row only. The D13 default serves as a nearby control against accidentally requesting pooled regression.

~~~python
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import CTMLE, DRTMLE
from tests.studies.support_cases import frame
from tests.studies import canonical_ctmle_derivative as derivative

def glm():
    return LogisticRegression(max_iter=2000)

def dr(arms=2, mar=False, pooled=True):
    opts = dict(cross_fit=not mar, simultaneous=False, random_state=0,
                estimands=("ey", "ate") if arms==3 else ("ate",),
                outcome_learner=glm(), treatment_learner=glm(),
                reduced_outcome_learner=LinearRegression(),
                reduced_treatment_learner=glm(),
                reduced_mechanism_residual_learner=LinearRegression())
    if arms==3:
        opts.update(reference=0.0)
    if mar:
        opts.update(randomized=True, missingness_learner=glm(), n_multiplier=1000)
    elif pooled:
        opts.update(reduced_crossfit="pooled")
    return DRTMLE(**opts)

def inspect_fit(expected, make, arms=2, strata=False, mar=False):
    try:
        data = frame(2000, seed=1, arms=arms, strata=strata, delta=mar, known=mar)
        roles = dict(outcome="Y", treatment="A", covariates=["W1","W2"])
        if strata:
            roles.update(strata=["V"], covariates=["W1","W2","V"])
        if mar:
            roles.update(delta="Delta", treatment_probabilities={float(i):f"p{i}" for i in range(arms)})
        result = make().fit(data, **roles).single()
        found = False
        for name,e in result.estimates.items():
            s = e.support
            print(expected, name, s.row, s.label, s.reason, s.limits, flush=True)
            found |= s.row==expected
        if not found:
            print(expected, "inconclusive")
    except Exception as exc:
        print(expected, "inconclusive", repr(exc), flush=True)

inspect_fit("D01", dr)
inspect_fit("D02", lambda: dr(3), arms=3)
inspect_fit("D03", dr, strata=True)
inspect_fit("D09", lambda: dr(3, mar=True), arms=3, mar=True)
inspect_fit("C02.greedy", lambda: CTMLE(strategy="greedy", reference=0.0,
            outcome_learner=glm(), treatment_learner=glm(), cross_fit=False,
            simultaneous=False, random_state=0, estimands=("ate",)), arms=3)
inspect_fit("C10.in_sample", lambda: derivative.estimator(lambdas=derivative.declared_pair()))
inspect_fit("D13", lambda: dr(pooled=False), strata=True)
~~~

Read against `tests/studies/support_cases.py` lines 211–330, 992–1001, 1088–1106, 1194–1203, 1257–1266 and 1413–1433, `tests/unit/test_support_rows.py` lines 335–372 and 382–421, and `tests/studies/canonical_ctmle_derivative.py` lines 189–193 and 247–296. The six disputed rows should be compared to the attached literals above, regardless of a per-estimate downgrade. D13's own limits are expected. No public fit has been observed in this check yet.

## Remaining scope under §§3 and 6

1. **Property mapping.** Zero residual flags to resolve by another selector pass. Keep all 664 formerly unlinked records identifiable as such. C11's cubic limit illustrates why a missing association is worth inspecting. D02, D03 and D09 also show why a primary case alone cannot stand for every other property family. The [77 weak rows](D-supplement-results.md#what-the-77-weak-rows-gained) retain their prior dispositions, including two empty G46 keys, two T58 transfer-only readings and the five unmatched citations. This job did not measure new cells.
2. **Per-row applicability.** For a particular calibration claim, intersect [the original keys and positive candidates](runs/D-scope/rows.md) with the exact side, law, target or joint members, method, fit, split and verdict. Preserve the key's own limits, shortfalls, controls, observed failures and public refusals. A passing point, slope, power, type-I-error, locality, targeting, diagnostic, bias or conservative-floor check cannot establish two-sided interval calibration. For example, the residual G01 and G02 lists share full-refit cells even when only one split applies. The D03 and C02 examples above also require reading beyond the nominal study citation.
3. **Mutable options.** This pass adds no independent measurement of learner family, tuning, folds, thresholding, treatment or horizon range, overlap, n outside the measured sizes, cluster structure, category cardinality or covariate dimension. For the original 459 keys use [the option inventory](runs/D-scope/options.jsonl) and the source or public-route analyses alongside the actual positive grids. Where those analyses have not established a restriction, refusal or matching measurement, the option remains unverified. The 1,144 selector comparisons cannot certify that every behavior-changing constructor option is conditioned on. The remaining concrete check from this note is propagation of the six limits above, followed by review of their scope and severity.
