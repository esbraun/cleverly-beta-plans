# Batch N fixes on 927fc3be

## Open points

No change to a reported number, estimate label or contrast label was needed. No missing sparse
reason was found on a copy whose own level carried it. All seven findings hold. The remaining
static failures are recorded below. The lean checkout lacks the LTMLE replicate table. Its one
dependent test passed in scratch against the exact local Git blob.

Only X378 changes the library. X363, X365, X368 and X377 strengthen the tests. The five patches
in tmp/fix-rows are X363.patch, X365.patch, X368.patch, X377.patch and X378.patch. They touch
disjoint files. fxpatch.py replayed their hunks in that order on the 927fc3be file contents and
checked the resulting bytes against the worktree, including the new test helper. No commit,
study design, registry or committed artifact changed.

## M1 fixed, X378

Declaration validation returns the final names and the fold-average flag. Fit checks those
names after the composition and validation-weight checks and immediately before resolution.
The placebo policy check keeps its own order, including the fold mass check. It does not
perform the estimator's bootstrap, repeat or working-model checks. Preview skips resolution,
so it can run the rest of its preflight before checking names. This matters even for a missing
outcome scale. The user guide and both preflight docstrings explain the order.

The collision test now requires each one-based position paired with the right raw name and the
shared final name. Moving the refusal back into declaration validation failed on both engines.
Removing positions failed even with both names present. Checking too early in preview hid the
scale refusal. Omitting the policy preflight check reached the forbidden callback. See
faultfix.log and morefix.log.

### Collision paired with another fault

pairs.py, late.py, detail.py, other.py and weightpairs.py ran with the selected tree's src and
root first and checked cleverly.__file__. The default panel is lawq.sample(600, 11) with three
folds, a fitted plan and a zero shift named for its final label. The cap rows use a fold-average
quantile. Categorical, clustered, survival and replicate examples use the corresponding panels
or columns in those scripts. The records are pairsbase.json, pairstmle.json, latebase.json,
latetmle.json, detailbase.json, detailtmle.json, otherbase.json, othertmle.json,
weightpairsbase.json and weightpairstmle.json. The 474 pairs of records include controls,
repeated inputs with a callback sentinel, constructor refusals and two inapplicable policy
entries for elimination. Each tree ran in its own interpreter.

Each entry gives the first result on 7a2fd5a9 and the repaired tree. A single entry means the
exception type and full message agreed. An arrow ends at the new name collision, a DataError.
P denotes _preflight_policies. Both engines gave the same result unless qualified. Some options
fail at construction or while preparing the panel, before a preflight can run.

| Other fault | Preview | Fit | P |
| --- | --- | --- | --- |
| Bootstrap, fitted or cap | C | C | callback or success → D |
| Fold-average working model, fitted or cap | C | C | callback or success → D |
| Repeats, fitted or cap | C | C | callback or success → D |
| Single fold, fitted or cap | C | C | C |
| Zero validation weight, fitted or cap, including reduced cluster count | D | D | D |
| Learned regimen beside other plans | C | C | D |
| Separable companion on terminal panel | C | C | C |
| Iterator plan or malformed sequence member | D | D | D |
| Undeclared or estimated callable rule | C | C | C |
| Invalid rule kind | D | D | D |
| Estimated working-model design | C | C | callback → D |
| Estimated weights declaration without weights | D | D | callback → D |
| Joint initialization without joint learner | M | M | callback → D |
| Invalid joint learner set after construction, LTMLE / SDR | T / C | T / C | callback → D |
| Wrong frozen split length or seed count | V | V | V |
| Empty private frozen split tuple | IndexError | IndexError | IndexError |
| Cluster split across folds or only one cluster | D | D | D |
| Reserved separator in cause name | V | V | callback → D |
| Cause elimination on terminal panel | D | D | no such argument |
| Nonnumeric mechanism probabilities | V | V | V |
| Weighted declared nodes without mechanism law | D | D | D |
| Tilt classifier unable to take sample weights | M | M | callback → D |
| Duplicate raw name | D | D | D |
| Wrong plan length | D | D | D |
| Static or dynamic fixed assignment to a continuous dose | C | C | C |
| Unknown categorical arm, static or dynamic | D | D | D |
| Population and fold targets in one plan | C | C | C |
| Tuner reads outcome | C | C | C |
| Missing tuner feature | K | K | K |
| Tuner on a categorical node | C | C | C |
| Tuner on a categorical component of a joint node | C | C | C |
| No at-risk tuner training rows in a fold | D | D | D |
| Undeclared dose atom, absent declared atom or unknown atom column | D | D | D |
| Negative weight | D | D | D |
| Unknown reference | K | K | callback → D |
| Reserved horizon separator | V | V | callback → D |
| Classifier for continuous outcome | C | C | callback → D |
| Classifier fallback for pseudo-outcomes | M | M | callback → D |
| Hazard on terminal outcome, LTMLE | C | C | callback → D |
| Jackknife without clusters, LTMLE | C | C | callback → D |
| Replicate refit incompatible with split or SDR | C | C | C |
| Policy-weighted variance conflict | C | C | C |
| Classifier ratio with incompatible settings | M | M | M |
| Invalid joint learner, LTMLE / SDR | T / C | T / C | T / C |
| Undeclared continuous outcome scale | L | L → D | success → D |
| Outcomes outside declared bounds | D | D → D | success → D |
| Restricted horizon without a curve | C | C → D | success → D |
| Horizons on terminal outcome | M | M → D | success → D |
| Invalid node-bound time, LTMLE | V | V → D | success → D |
| Node bounds on SDR | M | M | M |
| Training fold missing a treatment level | L | L → D | success → D |
| Jackknife fold cannot survive deletion, LTMLE | C | C → D | success → D |
| Insufficient memory budget | B | B → D | success → D |
| Invalid return from fitted policy | success → D | C → D | C → D |
| Throwing policy or tuner | success → D | callback → D | callback → D |

C means CapabilityError, D DataError, K KeyError, V ValueError, M MethodConfigurationError,
L LongitudinalError, B LongitudinalMemoryError and T TypeError. A callback entry is the
deliberate RuntimeError at the first call. SDR rejected the unsupported hazard and cluster
variance keywords with TypeError on both trees. The explicit pseudo learner, an empty companion label
and an extra valid fitted plan supplied controls. The empty frozen split tuple required
altering private state and produced the same IndexError on both trees.

The changed fit refusals in the lower block followed three policy calls on base for scale,
observed range, restricted or ordinary horizons, node bounds, mechanism support, deletion
folds and memory. A bad return or throwing function stopped on the first call. The repaired
tree made zero such calls in detail.py. No earlier competing refusal was displaced. Success
on base means it had no competing refusal. Preview still leaves checks that need a realized
plan to fit, including callback returns and assignments, fitted cap values, policy support
and map checks, tilt and plan-specific design checks, known factors against bounds, the
policy-specific scale refusal and actual followers. Its own cross-fit scale check still runs.
No point or stratified working-model naming path changed.

## B1 fixed, X365

The original two-visit control now explicitly checks the sole weight of minus one on never at
visit one. The new third visit gives the always mean at time three weights of minus one on
always at times one and two. The first supplies inference and the second is truncated.
Each selected mean and restricted difference must itself contain nonzero weights on both
kinds of risk. The two boundary cases use the control mean at time four. Withholding, refused
intervals and finite positive diagnostic errors remain required. The shown pair's covariance
must agree with both source records by names and matrix.

mut365fix.py replaced _derived_refits by the direct shared-record calls only while rebuilding
one selected linear combination from its stored weights. contrastfix.py isolated each explicit
risk contrast after fitting. Each cell below failed independently with CapabilityError.
J mixed jackknife and curve variance. R read incompatible replicate covariances.

| Status | J mean | J restricted difference | J risk contrast | R mean | R restricted difference | R risk contrast |
| --- | --- | --- | --- | --- | --- | --- |
| Truncated cumulative | failed | failed | failed | failed | failed | failed |
| Constant node | failed | failed | failed | failed | failed | failed |
| Out of range | failed | failed | failed | failed | failed | failed |

See fxmut365.log, contrastfix.log and morefix.log. A mean with only withheld input failed the
weight check. Changing the covariance entries while keeping the record failed on both routes.

## B2 and m1 fixed, X377

The balance tests require natural at visits one and two, then dose up at visits one and two.
Both visit-two masks, zeros outside them, the natural ratio and the ratio reconstructed from
the fitted numerator and categorical column are checked. This covers the serialized two-
and three-cell fits and the censored two-component fit. The calibration test checks the
ordered calls and returned member keys, then sums group.expected on the constructed members.
In the three-cell example cells zero and two cover all 331 eligible rows, with expected
weighted counts about 471.827 and 128.172. Cell one and both binary members cannot form a
group under the existing floor. They must return empty groups. There is no reported count
there to compare. No floor was changed.

Dropping visit two, reversing rows, inverting a mask, replacing a ratio, changing a reported
expected count and duplicating a member all failed. The censored unit-ratio substitution
failed on all 409 eligible rows even with correct zeros elsewhere. See faultfix.log and morefix.log.

## M2 and m2 fixed, X363

Copies are checked in order against their own named levels. The new shared assertion compares
full records and checks the sparse note against the fitted history's effective count. The
independent-condition test requires the sparse status's reopened_by, its shown reason, the
one-row note and the original independent reason. G13 requires all eight contrasts and their
sixteen ordered components for the report and each draw. Replay at the fitted bound and the
carried never side now compare full records.

| Path | What the copy carries | Missing sparse reason from its own level |
| --- | --- | --- |
| Censored weighted cluster jackknife | Sparse always has F28 and F44, dense never has F28. The original dense pair also agrees in full. | No |
| Seven-PSU JK1 refit | Sparse always takes F44 and the matching count. Dense copies retain their own in-sample width condition. Concentrated-PSU F28 belongs to the final level. | No |
| Failed BRR refit | Always is below the floor, never above it. Failures 0, 3 and 4 withhold the level, so it has no F44. Copies keep the draw's width reasons and always keeps F28. | No |
| Stratified repeated BRR, linearized | The draw copies have the small-cluster Student reference, the levels the PSU concentration reason. Both cite F28. | No |
| Full survival bootstrap | Never at visit two is sparse on the 140-row fit. All sides agree with their levels, including the dense control. | No |
| Frequency and materialized bootstrap, LTMLE and SDR | Binary controls are dense. High is sparse in the three-arm fit, switch in the smaller binary fit. Both paths check the attached parent and draw records. | No |
| Retained draws, bound replay and restoration | Already experimental draws can keep their earlier reasons. A supported copy follows the level that takes the report and recovers its own record on restoration. Median contrasts have no copies. | No |

The frequency resamples return numbers only. The comparison concerns the parent after
attachment. faultfix.log and morefix.log show failures for unrelated evidence, a wrong sparse
count, missing G13 pair, changed replay or carry reason, loss of the sparse evidence or count
on each sparse refit path, and replacing a failed-refit copy with the withheld level.

## M3 fixed, X368

The capture takes a deep copy of the configuration and snapshots the rejection and statistic
of each reading before returning control. A multiset of family and cell keys checks the
complete emission before any value comparisons. Trial zero uses the declared accounting
cells for the three calibration writers and both continuous-survival laws. The sampled smoke
trial derives keys separately from the study declarations, including partner and weak
readings, and checks its stream and fit seed. Configuration summaries require exact
multiplicity per cell or cell and law. Dropping or duplicating readings, removing another
configuration field in place, duplicating summary rows and omitting partners each failed
in faultfix.log or morefix.log.

## Comparisons and limits

All rows of the review's assertion table were addressed. Mutations ran in memory under scoped
patches or on local result objects in disposable processes. No production mutation remains.
d378.py compared ten valid fits on the two engines, including fitted policies with censoring,
quantile, learner-backed and population caps and population bootstrap. All 30 snapshots of
fits, maps and replays matched byte for byte, as did the recorded callback counts. See
fxbase.log and fxlast.log. fxbits.py added the weighted jackknife, sparse JK1, survival
bootstrap, both smaller binary bootstrap fits and both three-visit truncation routes.
All seven matched in fxbitb.log and fxbitt.log. The comparison uses snap.py's ordered
numeric, array and record encoding, including available intervals, statuses and top-level
support. It excludes creation times, component support and its restoration bookkeeping.
It is not a comparison of pickle files or a proof over every possible declaration.

No suite sweep, separate memory-guard modules, study run, artifact regeneration, docs build,
or unrelated balance-table sweep was performed. The writer and balance changes are test-only.
The comparisons do not certify every possible warning, learner or survey design.


## Checks

| Focused modules or gate | Result |
| --- | --- |
| Arm leverage compositions, longitudinal truncation refit, LTMLE bootstrap, bootstrap fast path and cluster jackknife | 232 passed after three isolated retries |
| Replicate weights longitudinal | 60 passed |
| Cumulative bound omission, learner assessment longitudinal, weight calibration longitudinal and fitted policy | 451 passed including the two added preview scale cases |
| Five refuter design modules | 224 passed, one existing skip |
| Distinct focused cases | 967 passed, one existing skip |
| Static tier, once with three workers | 12,033 passed, 15 known failures, one existing skip |
| Ruff check and format check | Passed, 4,018 formatted files |
| Mypy | Passed, 411 source files |

fxa.log initially had 229 passes. Two fast-path checks assumed that the three-arm example
was dense. Its high regimen has about nine effective rows. fxfast.log confirms the sparse
reason on the level and copy, and the retained draw's own condition. The corrected checks
passed on both engines. The third failure was a missing tests/canonical/ltmle/replicates.parquet.
I read that exact blob locally with lazy fetching disabled and ran only the failed case on
an unchanged copy of the test in scratch with the expected relative path. See fxcanon.log.
No artifact was installed in either checkout.

fxb.log, fxd.log and fx368.log cover the other module runs. fxretry.log includes the two
fast-path retries and the affected collision checks after separating the preview order.
fxsample.log and fxsurvey.log cover the final partner and sparse-count assertions. The
continuous-survival design module's own skip concerns the earlier pilot run. No test was
disabled or marked to skip. fxstatic.log has the known 13 failures in test_ci_scope_sites.py
and two in test_red_cell_ledger.py. The lean-checkout size test skipped itself. fxruff.log,
fxformat.log and fxmypy.log record the tool results. The prose check found no long sentence
in the added paragraph.
