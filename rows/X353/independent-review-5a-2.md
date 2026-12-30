# X353 section 5a independent review, second round

Scripts and outputs: [evidence-review/5a-2](evidence-review/5a-2/). The report calls that folder `scratch`.

**Stop · 4 blockers, 4 majors, 0 minors**

A supported G07 interval can widen. A third registered study has an exposed upper gate. The proposed reader can both miss a failure and crash on an idle key.

## 1. Release evidence and queue

**Blocker · high confidence** — X353 `plan.md:276–298`, `docs/technical-reference/method-evidence/few-cluster-longitudinal-designs.md:15–25,49–57`, `docs/technical-reference/inference.md:2521–2530`, `docs/user-guide/longitudinal.md:427–441`, `tests/canonical/recorded-before.md:43`. The page and record still say no passing cell can fail. X337 (`15be3f69`) changed the targeting outcome limit after measurement. The reference calls 40 a measured failure. The guide promises support from 20. None qualifies the 164 end entries for X337 at the lookup. Ten draws per cell, 17 changed hits in 180,528 and a .15% mean SE bound cannot certify sequential decisions. Even a .15% increase takes 1.199 to 1.200798 against 1.20, before changes in dispersion, losses or stopping. That arithmetic shows why the sensitivity summary cannot establish a pass. Put the version warning beside the tables, lookup and record. Validate the supported keys on the release build before retaining support or mark them provisionally experimental pending measurement.

**Blocker · high confidence** — X353 `plan.md:290–294`, `measure.py:38–55,83–126`, `settle.py:68–76`. The reader cannot certify replacement floors. Pilot and property streams are different. An old pilot worst ratio .701 and unchanged property SEs predict no licence, yet a 1% pilot SE rise alone gives .6941 and licences C1. The proxy also uses committed moments. It cannot add new step cells or update heavy flags. Even for a selected cell it tests the raw C1 bound at the other decision's look, skipping lost-fit imputation and later looks (`few_cluster_sequential.py:306–324,403–436`). Missing keys print a warning and an empty group returns its old entry. Only G1 below .90 is counted, with no stop on the other named regressions. Use complete fresh pilots and the union with frozen gates, running both decisions through their own locks. Require exact keys and terminal cells, stop on any newly failed protected clause, and keep 40 on incomplete routes. `lock.py` gives a direct counterexample at 8,000 with two losses. C1 raw .79998000 passes, imputed .80009308 fails, C2 1.002994. `decide` returns pass unlicensed and fail licensed. Use `few_cluster_longitudinal_pilot.py:237–245,271–302,362–379` for the fresh route. The zero difference at one key in line 294 cannot establish release equivalence elsewhere.

**Major · high confidence** — X353 `plan.md:284–290`, `measure.py:60–68,99`. `empty.py` finds 106 scheduled keys but only 88 active for the six, and 1,001 but only 864 active for static. All 18 G07 unequal step keys have no selected gate. With no open fit the driver publishes no moments, so `key_files` returns just `block` (`few_cluster_longitudinal_looks.py:134–140,385–391,489–491,600–607`). The reader's groupby reproduced `KeyError 'cell'` on that layout. Filter by nonempty holding sets at scheduling and reading, skipping only verified idle keys. The synthetic empty check returned true.

Prioritize the six for current support, four static and two G07 rule keys. `timing.py` counts 34 + 54 active keys. Prior property times total 31.87 CPU-hours across both families, 19.87 restricted to active families and keys before pruning regimens. Multiplying 31.87 by .54 gives 17.21 and the supported queue retains rules. Quote 30 only as a rough budget. Filter empty keys, price pilots separately and label the first rule check interim. X385 rank 10 owns their final rerun. Ranks 11–12 cannot lower their four identities while their 16 shared inputs remain unqueued at 40, so static work there buys no identity reduction.

## 2. End outcomes

**Blocker · high confidence** — X353 `plan.md:268,276,300`, `longitudinal/sequential.py:5357–5367,6433–6439,6617–6619,6887–6917`. `attack.py` fits the same library twice, substituting decision loadings on the former side. Under §2.2 an endpoint keeps the old loading, but an interior mean gets the new order and mass. On `k2_l2_censored_end`, 20 equal clusters, draw 0, cross-fitted constant-zero classifier, the always mean is .6199502. Node variance goes .00748719 → .00845599 and the shown interval [.398273,.841627] → [.388829,.851071]. The difference .1360706 widens from [−.274814,.546955] to [−.297706,.569847]. The ratio 1.281208 widens from [.599365,2.738720] to [.574291,2.858294]. With every seventh weight zero, the stochastic mean .5693163 widens from [.373576,.765057] to [.369341,.769291] and the dynamic mean .5565332 also widens. Constant-one predictions also work. An earlier flag reads the stitched **untargeted** regression target. Targeting can subsequently move the predictions.

`exceptions.py` declares the fixed predictor parametric via the public learner marker. All five G07 reports including the rule and its contrast read `supported` on both sides. The rule interval changes [.346278,.803348] → [.337107,.812520]. The study uses a different learner. The unmarked dummy reads experimental.

A second counterexample sets the outcomes of observed always followers to zero and bounds node 1 to [.15,.85]. The mean .15 has shown limits [−.216589,.516589] → [−.257463,.557463] in sample and [−.223178,.523178] → [−.267783,.567783] cross-fitted. Removing the bound restores 0 and withholding. In the ordinary recursion an exact common endpoint predicts that endpoint on every arm, remains there under targeting and averages to itself (`sequential.py:4268–4287,4913–4917,5527–5540,5624`). This induction needs bounds preserving the endpoint and the same target at flagging and targeting. Even then the flagged difference can be −.4814989, withheld through its input (`estimator.py:6516–6546`).

Restrict the assertion to observed pairs. Check the actual end designs for interior flagged fits through all relevant streams or retain provisional labels. The examples disprove immunity. A registered failure remains unproven.

**No finding on exclusions.** `longitudinal/estimator.py:12773–12825,11425–11450` excludes SDR, learned rules, fold averaging, repeats, separable, isotonic, policy-weighted variance and non-binomial outcomes. Working models use a separate builder. Hazard requires an event panel (`hazard.py:6717–6723`). Known stochastic, modified and dynamic plans can reach the recursion. Dropout changes the masks, and a zero-weight row still enters the exact target test even when its coefficient is zero. These facts give no universal converse. A level at zero in the probe refused a risk ratio.

## 3. Supported curves

**Major · high confidence** — X353 `plan.md:269`, `_support.py:3742–3762,4548–4553`, `longitudinal/estimator.py:5613–5619`. The literal claim about every estimate fails. `exceptions.py` gives G16 at 25 clusters. With all arm-0 patients event-free through visit 5, risk 0 reads `out_of_range_plugin`, floor 40, **supported**, interval withheld. The matcher accepts the point target under any measured interval for that target. Restore the ordinary draw and risk .542465 has a shown experimental interval. Restrict Fact 2 to shown intervals for the 200 entries.

**No finding · high confidence** for interval labels below 40 positive-mass clusters. `labels.py` enumerated the longitudinal rows. `_support.py:1068–1084,1157–1203,1437–1453,1568,4721–4729` checks engine, family inclusion, treatment, dependence and count. Effective count cannot exceed raw count. G06/G07 are end outcomes, G26 is SDR and G67 replicate rows are end outcomes. G16 and both clustered G31 rows really are survival rows at 25, but require held treatment over five visits and cover arm 0 at visit 5 only (`_support_families/_survival.py:159–168,288–310,707`). Held or >3 visits has no design (`longitudinal/_estimand_kinds.py:80–82`). The fitted G16 arm and contrast both returned unmeasured, experimental, 40. Changing weights, learners or horizons cannot remove those requirements. No matching t row covers a band, restricted mean or coefficient. A post-fit derivation also reads 40 (`inference/results.py:351–396`). Distinguish a matching study row from a supported interval.

## 4. What the status does

**Major · high confidence** — X353 `plan.md:276–278`, `_inference_status.py:812–825,1026–1040,1807–1850`. All 200 have a study and an entry. “No validation study sets” is misleading, and setting a present entry to 40 returns `few_cluster_estimand_plugin` with no reason for an in-range fit. A new reason alone is insufficient. Mark provisional keys explicitly, propagate the reason to binding inherited floors, return the unmeasured status on that branch and qualify all messages with “The earlier study measured this estimate. Its floor has not been verified for this version.” Preserve genuine missing, magnitude, measured-failure and higher-priority statuses.

`labels.py` tried that lookup in memory on a 20-cluster cross-fit. Never risk at visit 1 changed from `influence_curve`, floor 7, to `unmeasured_estimand_plugin`, floor 40. Both experimental, estimate .46633613, SE .06580122, interval [.32809290,.60457936], p = 1.31578824e−6. The frame gained `inference` and the summary printed the reason. Both plot inputs kept 6/6 intervals, serialization retained both stamps and limits, and both fits emitted only `FutureWarning`. Already below the old floor, the prior parameter label can instead be the few-cluster one. The comparison uses rounded effective counts and dominance. Other restrictions can prevail.

**No finding on withholding by this status.** It supplies inference. There is no dedicated lost-interval warning or deletion of the test or limits. Marginal sensitivity bounds reject these fits independently because they are longitudinal (`sensitivity/marginal.py:438–445,609–610`). Summary groups by floor and reason, plots retain finite limits and put qualifications in notes, saved results retain their original stamp without migration (`longitudinal/estimator.py:7385–7389,3965–3984`, `_summary/_estimates.py:744–764`, `plotting/_curves.py:146–166,373–377,660`, `inference/influence.py:3597–3632`). A cluster bootstrap can lose its CI designation. The numbers remain as SD and diagnostic range in the summary and plots (`inference/results.py:2887–2891,2919–2927`, `inference/influence.py:614–627`, `plotting/_diagnostics.py:1359–1365`). A labelled member stays eligible for a band, subject to independent t-reference and range checks (`estimator.py:12502–12523`).

## 5. Counts and inheritance

**No finding · high confidence.** `keys.py` matched all 448 effective non-model entries to the study plus overrides. 364 below 40 on 28 designs split into 81 static/policy and 83 shared end entries, 96 static/policy and 104 shared curve entries. Thus 164 + 200, with no remainder. The 187 shared comprise 51 + 44 rule and 48 + 44 stochastic means and contrasts. All 8 policy entries belong to the static/policy group. Inserting 200 raises in memory gave 32 curve identities at 40, 16 newly raised and 16 already there, zero other model changes. `_inference_status.py:445–471` resolves overrides first and protects all three links on the special one-node design in both families. Log and logit elsewhere do not inherit that maximum.

`labels.py` found the six distinct supported entries at 39. `keys.py` gives their floors. G06 always/never mean and contrast have floors 12 and 6. G07 has the same two plus rule mean and contrast, all 5. The measured targets restrict these two rows to those classes (`_support_families/_ltmle.py:204–220,733–754`).

## 6. Other studies

**Blocker · high confidence** — X353 `plan.md:300`, `reach.py:17–20,33–55`, `outcome_floor_targeting.py:294–297,340–341,651–664,752–755`. `outcome-floor-targeting` is a third study with a moving, shown interval. `rare_gate.py` screened 100 seeded `hazard_fitted` draws for an empty later arm-visit. Ten candidates were 5, 8, 34, 38, 40, 42, 63, 68, 85 and 94. Paired fits on draw 5 gave untreated risk .00915270 at visit 6, SE .00153212 → .00241375 and shown interval [.006590,.012700] → [.005453,.015325]. Draw 8 SE .00114740 → .00193819. All ten pairs moved both untreated risk and difference intervals. Misses became hits on draws 40, 42 and 94 for risk and 40 and 94 for the difference. This cell gates both SE ratio [.93,1.07] and coverage [.92,.98] over 6,400 draws. No verdict flip inferred. Replace the exclusivity claim, replay the six gated targets with paired release fits and the actual reader, and record the verdicts. The study is absent from `recorded-before.md`.

`studies.py` read 249 registrations and the check table. Its 61 positive-call rows plus 98 no-call and three missing counts account for 162. Ten rows omit 192 cells. The table counts cells read and tasks asking for loadings. A task need not yield a shown interval.

| Study | Cells | Tasks |
|---|---:|---:|
| cumulative-bound-rate | 4/13 | 32 |
| few-cluster-floor-tmle | 187/305 | 1,000 |
| hazard-mtp | 22/25 | 40 |
| hazard-time-varying | 17/19 | 1 |
| inverse-weight-calibration-longitudinal | 17/24 | 2 |
| long-horizon-categorical-ltmle | 20/27 | 37 |
| longitudinal-calibration | 11/21 | 2 |
| mtp-policy-variance | 21/29 | 4 |
| outcome-floor-targeting | 5/22 | 1 |
| vector-mtp | 14/25 | 13 |

A task can fit several arms or return a recorded failure. The hook sees neither the final status nor which target feeds a gate. Zero flags in 40 independent tasks would still allow 10.9% at one-sided 99% confidence. Mixing cells makes even that calculation unsuitable for clearance.

**Which gates remain open.** `tests/studies/evidence/performance.py:196–204,226–232` and `property_verdicts.py:972–979,1483–1510,2106–2117` read upper ends, including calibration and joint coverage. Screen by target and shown status across seeds, then replay affected gates, controls and paired denominators. These are candidates for verification.

- Beyond the confirmed miss, prioritize `hazard-mtp`, `cumulative-bound-rate`, `long-horizon-categorical-ltmle`, `vector-mtp` and the ordinary variance arms of `mtp-policy-variance` among the partial reads. The time-varying hazard subject rejects held cells, inverse-weight and path calibration statistics have separate inputs, and the in-sample one-node floor arm has the simple endpoint argument.
- Even complete cell counts leave the survival and competing versions of `canonical-ltmle` including cross-fits, `clustered-cross-fitted-ltmle`'s survival cells, `eliminated-competing-events`, the six point survival studies in the check table, `stochastic-categorical-ltmle`, `longitudinal-mtp`, `full-refit-bootstrap-and-derived-contrasts`, `evalue-limit-coverage`, `in-sample-design-width-longitudinal`, `option-stopping-ltmle`, `cumulative-bound-omission`, `default-simultaneous-bands` and `band-t-reference` needing gate-specific checks. For cross-fitted end paths check `canonical-ltmle-crossfit`, `canonical-categorical-ltmle-crossfit`, `weighted-ltmle-crossfit`, `long-horizon-ltmle`, the two cross-fitted floor/arm studies and `few-cluster-cross-fitted-ltmle`. The positive-call table also omits `few-cluster-adaptive-learners` despite its gated cross-fit (`few_cluster_adaptive_properties.py:11–35`).
- A reader rejecting nodes is a real exclusion where used (`canonical_hazard_multinode.py:488–493`, `canonical_hazard_time_varying.py:499–504`, `canonical_survival_node_bounds.py:261–266`). Check `band-t-reference-stochastic` where its band enters a gate. The two ratio-trim studies gate no interval on trimmed estimates. The curve in `hazard_msm_properties.py:667–704` supplies a diagnostic decrease, separate from the coefficient gates.
- Of the three without counts, `deep-ltmle-stack` is open. Six primary rows at 1,000 draws and stacked survival calibration and shifted-read controls (`deep_ltmle_stack.py:423–439`, `deep_ltmle_stack_properties.py:16–26`) warrant a dedicated check. `survival-ctmle` gates bias, RMSE and failures (`survival_ctmle.py:51–67`). The guarded `survival-dr-tmle` subject excludes the supplement and the ordinary hazard comparator is reported only (`drift.py:2090–2094`, `survival_dr_tmle.py:33–35`).

**No finding on boundary-node-ltmle within scope.** The authorized check assigns it to §5. §5a itself only names it. `recorded-before.md:37` and `boundary-node-ltmle.md:21–27` document 1,000 paired primary draws, SE ratios 1.26/.95/1.17 → 1.66/.98/1.47. Only always and contrast own width failures, never owns coverage only (`boundary_node_ltmle.py:123–146`). Property gates are bias, lower coverage and paired gains (`boundary_node_properties.py:16–31`). I could not independently verify §5 or the primary upper confidence ends.

## 7. X385

**Major · high confidence** — X353 `plan.md:278,286–292`, X385 `plan.md:264,282–288,320–323`. **No finding on the frozen intersection or maximum arithmetic.** `keys.py` matched all 187 keys and lower limits. `timing.py` found 61 shared entries queued (49 end, 12 curve) and 30 coefficients among 91. A live unmeasured 40 binds a maximum. A superseded one must disappear before inheritance. The handoff still describes a variable screen and does not require waiting for both sets of measurements. Otherwise an obsolete 40 can stick or a pending static 40 can disappear. Use a common ledger of direct floors, reasons and completed replacements with one final rebuild. With the proposed split, 104 shared and 16 identity entries already read 40, leaving 161 of 281 newly raised provisionally.

Use these sentence replacements in X385 §§5 and 8, grouping adjacent sentences with the same correction.

| Line and affected wording | Replacement |
|---|---|
| 248 “Default 40 decides their entries” and “Entries not reachable…” | Default 40 covers the frozen X385 keys. Preserve other direct entries including pending X353 floors and apply inheritance last. |
| 264 “Once the floors are set…” and “Check labels…” | After both runs, verify every affected draw against the final lookup, including replaced or inherited entries, unchanged numbers with changed reasons, and unflagged draws. |
| 268 “They come after the code” and “So floors of a dynamic rule will rise” | X353 interim floors are present at baseline. Apply X385 provisional floors with its code. Only entries still below 40 rise, and completed runs determine final changes. |
| 282 “raises 258 of 281”, “All 23 untouched…”, “Sixteen are queued” and “A later validated screen could restore…” | Those counts describe the alternative at the frozen baseline. Only a complete eligible run can restore a provisional entry under the selected rule. |
| 284 “They are 95 rule and 92 stochastic…” and “Preserve missing kinds…” | Of 187 shared keys (95 rule, 92 stochastic), X353 holds 104 curves at 40 and leaves 83 end keys unchanged initially. Keep the 94 coefficient keys, even the 16 identities already raised through inheritance. Preserve missing kinds and other direct floors subject to completed X353 replacements. |
| 286 “Charge each key once…” | Charge each full key once on the same build, reusing eligible static results for X353. Record earlier supported checks separately. |
| 287 “Unselected reachable entries lose…” and “Unreachable kinds are unaffected” | Unselected frozen keys remain at 40. Other keys retain their direct values subject to X353 and final inheritance. |
| 287 “For each of the 187…”, “This supersedes…” and “Do not take a maximum…” | Only a complete eligible X385 route replaces that shared key's provisional value, using max(frozen effective floor, route). Discard the superseded 40. Keep every unresolved 40. |
| 288 “Rebuild…”, “Discard…”, “Retain…” and “Combine…” | Rebuild once after both queues close. Start from raw values and direct overrides, remove replaced provisional values and recompute inherited effects. Keep all remaining unmeasured 40s and measured static raises including continuous policies. Merge direct values by maximum per key and link before inheritance. |
| 288 “For `IN_SAMPLE_LTMLE_DESIGN`…” | Keep the all-link rule in both families and cite `_inference_status.py:462–470`. |
| 293 “The cost to a user is a label…” | Affected shown analytic limits are unchanged by the floor. A provisional label can already be present, its reason can change and a bootstrap CI can become a diagnostic range. |
| 320 “Check the X353 §5a handoff…”, “The subset actually raised may vary” and “Check provenance…” | Check 364 frozen keys, 187 shared, 177 static, the 104 + 96 provisional curve raises and 16 inherited increases, with interim maxima and reasons. Reconcile any separate release-evidence changes explicitly. |
| 323 “The readers, the floors…” | Finish the readers and both queues, rebuild once, then verify against the final table. |

The freeze, ranks 1–14, caps and rule that a dropped key stays at 40 can stand. The counts above describe rev 10 before any extra protection for the end entries.

## 8. Round one

1. **Not closed.** The reach screen missed a gated, moving survival interval.
2. **Closed.** The 100-draw floor clearance was removed.
3. **Not closed.** The original C1 uses `decide`, the additional C1 skips imputation and its own stopping.
4. **Not closed.** Property SE scaling cannot determine fresh pilot licences or step selection.
5. **Not closed.** X337 explains the mismatch, but the licence proxy still mixes versions and the six lack release verification.
6. **Closed.** The 11-versus-13 example was removed.
7. **Closed.** Overrides precede special all-link inheritance.
8. **Not closed.** §5a accepts distinct labels, but the study page at lines 858–860 discusses nearly constant rules without explaining identical early contrasts.
9. **Closed.** The effective list spans 28 designs and the old pooling screen is gone.

## Checks, limits and commands

**No finding** on the revisions, six-key priority, original five-look driver, effective counts of entries or numerical maximum after complete replacements. Plans HEAD was `d2b365d9`, library HEAD `a5c7146d`, merge base `fcae02df`. Both worktrees remained clean. Source references are relative to `src/cleverly`, study modules to `tests/studies`, and review scripts to `scratch/`.

I used X353 §§5a and 2.2, the two permitted first-round files and X385 §§5 and 8 with the frozen CSVs. No test suite, registered run or new-fit comparison to committed rows. I did not verify all draws, the X337 sensitivity totals or a replacement floor. Sparse checkout omits 496 paths ending in `replicates.parquet`, including the primary and property draws for `outcome_floor_targeting`, `boundary_node_ltmle` and `lmtp_ltmle_competing`. Missing deep-stack pilot shards and longitudinal MSM pilot cells, gates, audit rows, looks, losses and moments also precluded full record checks.

Read-only inspection used `Get-Content` with section filters, `Get-ChildItem`, `rg -n`, `git rev-parse HEAD` and `git status --porcelain` in both repositories, plus `git merge-base fcae02df HEAD`, `git log -1 --oneline 15be3f69`, `git diff --stat fcae02df HEAD -- src/cleverly/_inference_status.py` and `git ls-files -t tests/canonical/` in the library. Reproduce the numerical checks sequentially from the workspace root.

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONPATH = "$PWD\tmle\src;$PWD\tmle;$PWD\plans\rows\X353\probes\floors"
$env:TEMP = $env:TMP = $env:MPLCONFIGDIR = "$PWD\tmp"
$env:MPLBACKEND = 'Agg'
$env:OPENBLAS_NUM_THREADS = $env:OMP_NUM_THREADS = '1'
Set-Location tmle
foreach ($script in 'keys','timing','empty','lock','attack','exceptions','labels','studies','rare_gate') {
    & ../env/Scripts/python.exe "../scratch/$script.py"
}
```
