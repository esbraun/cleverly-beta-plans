# X338 registration review

**Not clear for publication as written. 0 blockers, 5 majors, 4 minors.** All 58 gates pass. The 32 judged cells pass, 10 are diagnostic, and the ordinary interval-loss check clears. No fit needs repeating. The principal risk is that a reader takes a group coverage target as reassurance about the interval left on screen.

I reviewed `a660306b` with artifacts from `6e993454`, the registration work in `e65b4856`, the zero-bound change in `c9745dea` and plans at `d431707b`. I excluded the main merge.

## 1. Numbers and interpretation

`msm-cumulative-bound.py`, `msm-projections.py` and `validation-grid.py` agree with the printed result numbers at their stated precision. I rebuilt the 58 gate rows, 147 readings, 110 term rows and all 42 displayed property results from the saved draws, checking the interval endpoints, paired hits, group selection and first qualifying IDs. All 12 artifact hashes and 25 printed margins match. The four CSVs alone do not supply the primary results, margins, individual cut readings or failure history.

The primary check has 391/400 hits at n = 6,000, 99% bias interval −0.0019 to 0.0027, standardized bias 0.0250 and SE ratio 1.0960. The grid's “lowest coverage 0.9775” and “worst standardized bias 0.0250” need **primary only** beside them. In the harmful cells bounded coverage spans 0.175–0.866 and open coverage 0.944–0.955. Eight SE ratios span 0.51–0.76. In C8 and I8 the ratios are 0.9734 and 1.0058 with biases of 2.86 and 1.80 empirical SDs. Calling all ten intervals “too narrow” obscures the two badly off-centre cases. The property table uses mean SE divided by empirical SD. The readings use RMS SE.

### Major 1 — The shown intervals have no general 0.90 floor

The grid row, `descriptions.py` and the page's Limitations overstate what passes. The 0.925 test applies to the selected S, N and O coefficients. The 0.90 tests apply to E1, E2 and Mix shown groups and separately to Mix kept by small reach. No such test protects a shown control or Rare interval.

| Shown at the study bound | Shown | Bounded misses | Open misses on those draws | Missed both |
|---|---:|---:|---:|---:|
| C1 | 4 | 3 | 3 | 3 |
| C2 | 1 | 1 | 0 | 0 |
| I8 | 26 | 8 | 7 | 7 |
| Rare | 85 | 50 | 51 | 50 |

The ten controls lost 159,969/160,000 intervals, at least 99.8375% per cell. The 12 misses among 31 shown are real, with 10 shared and two additional misses at the bound. These tiny groups from different laws do not estimate a general failure rate. Rare covered 35/85 versus 34/85. Its SE ratios on those draws were 0.341 and 0.339. Even the secondary Rare W slope covered only 134/236 versus 133/236.

**Would a page-only reader know when to be wary? Partly.** The page gives the misses but omits their common feature. All 31 and all 85 had reach at least 0.65 and ratio at least 0.95. In Rare, 84/85 had `sparse_arm_plugin`. Warn explicitly that a ratio clearing the cut can leave substantial error when reach is high or few followers determine the estimate. Check those histories and effective counts. A smaller bound did little on these draws. See `rare-failures.py` and `validation-grid.py`.

### Major 2 — Mix understates the risk with few clipped followers

For the tested `always` mean, the group with treatment probability 0.396, just below the 0.4 bound, averages **5 rows**. The group at 0.2 averages **60**. Many near-bound followers belong to the other plan. The median number of clipped treated followers was 12. The page should make clear that a dozen or fewer occurs frequently within Mix.

Using the page's dozen cutoff, the low-ratio intervals kept by small reach covered **7,536/8,493 (0.8873, exact 99% interval 0.8782–0.8960)** with at most 12 clipped treated followers, versus 8,127/8,493 (0.9569) open. With more than 12 they covered 18,098/19,504 (0.9279). This descriptive split has no registered gate. `_msm_cumulative_bound_law.py` reconstructed group counts from the data seeds and matched the stored total clipped count in every Mix draw.

| Group | Shown hits / shown | Lower 99.5% | Open on shown | Withheld hits / withheld | Open on withheld |
|---|---:|---:|---:|---:|---:|
| E1 | 11,784/12,642 (0.9321) | 0.9262 | 0.9404 | 16,074/17,358 (0.9260) | 0.9492 |
| E2 | 17,489/18,509 (0.9449) | 0.9404 | 0.9512 | 10,770/11,491 (0.9373) | 0.9489 |
| Mix | 27,505/29,996 (0.9170) | 0.9128 | 0.9586 | 44,586/50,004 (0.8916) | 0.9658 |
| Mix kept by small reach | 25,634/27,997 (0.9156) | 0.9112 | 0.9593 | — | — |

Withholding costs 57.86%, 38.30% and 62.505% of draws respectively. “Nearly as well” is misleading for Mix. The withheld group loses 7.42 percentage points against open and the shown group loses 4.16. E1's 2,968 shown high-reach intervals cover 2,699/2,968 versus 2,735/2,968. Their lower limit is 0.8950. The 113 E1 intervals kept by small reach cover 102/113, lower limit 0.8088. Neither subgroup has its own gate.

### Major 3 — Open coverage includes intervals users never got

“Before this rule every interval here was shown” holds for fitted bounded targets. It fails for **2,111 open targets** already withheld for few deciding units. C8 lost 187, I8 226, C9 1,491, O 8 and Rare 199. The reference gates correctly use diagnostic limits regardless of availability. For C9 that gives 15,241/16,000. Coverage among publicly shown open intervals was 13,790/14,509. For Rare the corresponding figures are 3,579/3,979 and 3,394/3,780. Label both denominators and cite the prior-status check in `build-report.md`. The separate Rare contrast requested in plan §5 survives in checkpoint detail only. A single flag for any matched plan or contrast cannot reconstruct it. The 3,893 shared losses out of 3,894 are supported by `terms.csv`.

## 2. Rare and the amendments

### Major 4 — The counts are fair but the account of the stops is incomplete

`rare-failures.ps1` and `rare-failures.py` give this sequence on December 31, UTC.

- At 07:08:00, `637c460f` documented revision 12. The pilot had said stop. After seeing C1 at 3/6 and I8 at 8/13 shown hits, the 0.90 launch condition was restricted to streams with shown-coverage gates. The pilot's I8 comparison failure on draw 5737 was separately repaired. Rare had no pilot. The pilot and declared tables agree on all 58 quotas and critical counts. The page should distinguish that changed launch condition from the gates fixed before the pilot.
- At 08:03:45 the run code was `ba043e62`. The 08:04:46 wrapper `0299c979` stopped a shard on its first failure. After 501 and 2516, `71f85742` at 08:25:16 introduced an exception. The 08:26:55 snapshot `2cbfd6c2` allows up to 15 singular failures per shard.
- After 2517 failed to converge, `510ef02e` at 08:36:52 replaced the cap with 21 named IDs. At 08:48:30 `631e01b0` required the two full refusal messages. The 09:16:08 amendment increased machine time only. The 14:34–14:36 log covers the merge of shards. The artifacts landed at 14:37:49 and the page at 15:02:50.

The page acknowledges a mid-run change but skips the cap and the reason for replacing it. “Both arms stop with an error” overstates the record. `pair()` calls open first and propagates an exception. One failure record makes both results missing. The bounded fit need never have started. The 19 singular-matrix errors and two convergence failures (858, 2517) match the amended rule exactly. The data alone identify exactly the 21 quasi-separated samples and the six listed in the separate 1,200-draw check. All followers of `always` at L2 = 0 had outcome 1 in those samples. The W ranges of both outcomes overlap at L2 = 1.

Every declared ID is accounted for once. The failure records show attempt 1. The chronology is consistent with the stated lack of prior result inspection, which timestamps cannot prove. Limit “no draw was repeated” to the declared analysis. The separate review records diagnostic rechecks.

| Rare arm | Fitted only | All failures miss | All failures hit |
|---|---:|---:|---:|
| Bounded | 3,216/3,979 = 0.80824 | 0.80400 | 0.80925 |
| Open | 3,579/3,979 = 0.89947 | 0.89475 | 0.90000 |

**All 58 gates still pass with failures counted as misses.** Rare contributes to none. Its 21 failures produced no shown interval, so 35/85 stays unchanged. The 412,000 gated pairs and 400 primary draws are complete. Label both Rare property rows and measured values as fitted-only.

## 3. Mutation results

### Major 5 — The per-row test rebuilds verdicts but compares only three gate columns

`test_method_evidence.py` lines 1942–1965 compare stream, gate and verdict. I called the test directly with scratch CSV copies, caching unchanged calculations by stream, then repeated with live recomputation on complete C1 and C2 streams in `test_method_evidence_subset.py`.

| One change at a time | Per-row outcome |
|---|---|
| C1 withheld first count 15,996 → 0, or hits → 0 | Undetected |
| Required 15,872 → 16,000, above the observed count | Undetected |
| Gate pass → red or bounded row passed → false | Assertion failed |
| C1 bounded renamed to existing C2 bounded | Undetected |
| Aggregate `property_passed` flipped or diagnostic cell renamed to an unknown name | Undetected |
| C1 bounded renamed to an unknown positive cell | Assertion failed |

The baseline and undetected mutations reach an unrelated cross-fit skip at line 3181. The separate declared-cell test catches duplicates and missing names. The manifest test catches changed bytes against unchanged hashes. Compare every gate field, check cell keys and roles exactly, and let this test return normally after its checks.

## 4. Scope and remaining findings

- **Minor 1 — Estimands and designs.** I8's inner W interaction is the treated-minus-reference slope, 0.226289 − 0.136757 = 0.089532. The treated-mean wording in `descriptions.py` is ambiguous. S4 estimates mean outcome under second-visit-only treatment. N2 changes the second-treatment logit intercept from C6's −1 to −0.5. N1 and N2 had no clipped rows even in the bounded arm. All 42 saved truths agree with independent integration in `_msm_cumulative_bound_law.py`.
- **Minor 2 — Gate descriptions.** The introductory Mix row omits the 27,000 small-reach quota given later. The exact 99.5% rule applies to rate gates. Count quotas and the 1% ordinary stop use counts directly. The gates use first qualifying draws plus a full-group contradiction check. The near-cut table correctly uses all qualifiers. In O, 29/15,000 lost an open hit and one W interval out of 80,000 coefficient intervals was lost. That interval covered in both arms. Supported-label loss is unassessed.
- **Minor 3 — Default-bound costs.** Section 7 of the plan called for the exploratory losses on the evidence page too. The method page quotes the early 219/700 and 220/700 losses and 86/410 W losses (78 versus 79 hits). The later three-visit audit reports 92/410. Distinguish the early screen from the later audit and avoid attaching 78/86 to the latter. `working-model-few-events.py` confirms the note and ledger against the audit. In `loss_confounded`, 633 intercept, 578 duration and 580 V intervals were lost, each out of 2,000. Of 1,791 losses, 1,740 were shared, leaving 51/6,000 = 0.85% chargeable. Both few-event gates stayed at 0/2,000 after replacements. Those gates measure only losses to the few-event rule.
- **Minor 4 — Zero-bound documentation.** `method-benchmarking.md` lines 139–146 still says no committed property run lost a replicate and implies a zero primary allowance. Rare lost 21 pairs. Diagnostic rows are excluded from accounting. The property bound is zero. The generic primary allowance is 0.01 (4/400), and the run wrapper required a stop on any primary failure.

The page and method limits expressly restrict the study to independent, unweighted rows, one or two visits and simple learners. No clustered or weighted coverage is established. The three-visit and weighted examples are exploratory. The seven ordinary targets covered 0.942–0.953 with none withheld. That finding concerns the named coefficients only. Other terms in S1–S4 lost 112,054 intervals. C7 lost all 16,000 inner W intervals even though 15,059 covered. The grid should confine every coverage statement to its tested groups, laws and sizes.

## 5. Labels and verification limits

**No conflicting label promise.** `_exempt.py` licenses no support row. The page explicitly says no supported label rests on this study. All 831,958 saved arm rows retained their experimental label. The December 31 rule preserves withholding and permits existing labels during transition. Recorded warnings cannot establish which future cautions would fire.

`X338.ps1` ran the checks without fitting. Some historical blobs were absent, including several preliminary registration files and the first exception wrapper. I checked the final hooks and next available capped wrapper. I could not independently verify private viewing order, interrupted work, checkpoint-only contrasts, every exploratory fit or the universal claim about external packages. No network, fit, commit or push was used.
