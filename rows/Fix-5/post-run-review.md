# Fix-5 post-run review: `mtp-policy-variance` (run at cleverly-tmle `adc8bb0c`)

Reviewer: post-run review subagent (step 9), 2026-11-13. Read only on cleverly-tmle. The shared
checkout was mid-merge during the review (unmerged paths under `src/`), so every probe ran on a
`git archive adc8bb0c` extract in the scratch directory, with `PYTHONPATH` pointing at it. The
study modules and the artifacts in the working tree are byte-identical to `adc8bb0c`. Probes:
an independent recompute of 12 property cells and of the regime contrast, five refits of
property replicates and three of primary replicates, the full declared `summarize_properties`
over `property-replicates.parquet`, and the design and tail-size tests (75 passed).

## Verdict

**PASS WITH NOTES.** No red cell and no failed gate. The run is the declared run, every verdict
recomputes, and nothing in the readings was chosen after the run. Nothing blocks registration.
`results-reading.md` needs corrections and additions before the registration text is written
from it (S1 to S5): two ranges are wrong, three declared readings are missing, and one in-regime
row needs a stated limit.

## 1. The run matches the declaration

- **Commit and tree.** `manifest.json` records `cleverly_commit` `a1c62db0`, clean worktree;
  `run.log:3-4` shows HEAD equal to upstream `a1c62db0`, clean tree, and the five thread variables
  at 1. `adc8bb0c` adds only the nine artifact files (`git diff --stat a1c62db0 adc8bb0c`).
- **Hashes.** Each of the 16 `study_module_sha256` entries equals the SHA-256 of the blob at
  `a1c62db0` (recomputed with `git show`). Each artifact's SHA-256 equals both `manifest.json`
  `sha256` and `run.log:14-21`.
- **Order.** Declaration `a1c62db0` 16:56:24Z; run 17:03:17Z to 23:43:01Z (`run.log:9-10`);
  artifact commit 23:43:55Z; results reading (plans `3305e43`) 23:48Z. Queue item 58 and the brief
  (plans `87f0e72`, 17:00Z) name `a1c62db0` and `--jobs 16`. Wall 6 h 40 m against the brief's
  4.5 h estimate, inside the 9 h stop rule.
- **Counts.** Every primary scenario and estimand has 1,800 replicates (`PRIMARY_REPLICATES`), at
  the declared n of `scenario_n` (5,600 for the `tau3` twins, 6,400 atom, 72,800 / 73,600 `tau5`,
  104,400 `p4`). Every property cell has exactly `REPLICATES[label]` distinct replicates 0 to R-1
  (`mtp_policy_variance_properties.py:254-273`): 6,000 `tau5`, 3,600 `tau2`, `boundaries_*_p4`
  and `p4_*`, 1,000 learned, 4,800 `p4_twin`, 4,000 `p4_sdr_twin` and the `p5` twins, 6,400
  `up_*_tau5_twin`, 1,200 `sdr_default_pseudo`, 400 `tail_option`. `failed_replicates` is 0 in
  every row, against a declared bound of 0.01.
- **Seeds and streams.** Refits on Linux from the extract reproduce the committed Windows rows:
  `pricing_ltmle_tau2` replicates 0 and 3,599, `up_oracle_tau5_twin` 17, `p4_sdr` 5 and
  `pricing_sdr_tau5` 4,321 (property stream) match to at most 4.7e-15 in the estimate and 1.3e-12
  relative in the SE. Primary `pricing_ltmle_tau3_tail` 0, `pricing_sdr_tau3_tail` 1,799 and
  `pricing_ltmle_tau5_tail` 123 (72,800 rows) match to 4.4e-16 and 8.9e-12.
- **Structural witnesses.** In every option/Wald pair (27 property pairs, 4 primary twin pairs)
  the estimates are identical, and the option SE is never below the Wald SE (minimum ratio
  1.000000). The max binds on 54% to 81% of draws, so the option rows are not copies of the Wald
  rows. All primary rows are on the identity scale.

## 2. Verdicts recompute

- **Full recompute.** The declared `summarize_properties` run on the committed
  `property-replicates.parquet` reproduces `properties.csv` exactly. That covers 94 of 94 rows
  with the same columns. `passed`, `property_passed`, `reading`, `follow_up_trigger` and
  `red_route` are identical, with NaN and None treated as equal. Coverage, SE ratio and its
  interval, q1 coverage, the RMS interval and standardized bias all agree with a maximum
  difference of 0.0. The seeded bootstrap is deterministic across platforms.
- **Independent spot checks** (my own coverage, CP99 interval, percentile bootstrap of
  `mean(SE)/SD`, 10,000 draws on a different seed, lowest-quartile coverage):

| cell | coverage (CP99) | SE ratio (99%) mine / csv | q1 | csv reading |
| --- | --- | --- | --- | --- |
| `pricing_ltmle_tau5__ate__option` | 0.9812 (0.9762, 0.9854) | 1.1168 (1.0907, 1.1437) / (1.0900, 1.1436) | 0.958 | conservative |
| `pricing_sdr_tau5__ey__option` | 0.9833 (0.9786, 0.9873) | 1.1453 (1.1199, 1.1726) / (1.1196, 1.1734) | 0.9527 | conservative |
| `pricing_ltmle_tau2__ate__option` | 0.9542 (0.9444, 0.9627) | 1.0185 (0.9896, 1.0487) / (0.9888, 1.0498) | | calibrated |
| `p4_sdr__option` | 0.9681 (0.9597, 0.9751) | 1.0467 (1.0143, 1.0813) / (1.0133, 1.0818) | 0.9589 | conservative |
| `boundaries_ltmle_p4__ate__option` | 0.9719 (0.9641, 0.9785) | 1.0845 (1.0516, 1.1193) / (1.0511, 1.1201) | 0.9533 | conservative |
| `pricing_ltmle_tau5__ey__wald` (control) | 0.9112 (0.9013, 0.9204) | 0.9473 (0.9246, 0.9721) / (0.9245, 0.9715) | 0.6933 | passed (upper < 0.95) |
| `p4_sdr__superlearner__wald` | 0.9442 (0.9248, 0.9599) | 0.9482 (0.9046, 0.9977) / (0.9049, 0.9962) | 0.930 | trigger False |
| `p5_twin__correctly_specified` | 0.9467 (0.9369, 0.9555) | 1.0015 (0.9716, 1.0333) / (0.9720, 1.0320) | | passed |
| `up_oracle_tau5_twin__correctly_specified` | 0.9436 (0.9358, 0.9508) | 0.9837 (0.9619, 1.0067) / (0.9619, 1.0061) | | passed |

  Controls checked the same way: `pricing_sdr_tau5__ate__coverage_floor_control` 0.8255 (upper
  0.8379 < 0.90), `pricing_ltmle_tau5__ate__inflated_se_control` lo 1.527 > 1.25,
  `p4_twin__noise_control` hi 0.744 < 0.93. Every standardized bias agrees to 4 decimals and every
  `covered` column agrees with `|estimate - truth| <= z SE`.
- **`follow_up_trigger`** (`mtp_policy_variance_properties.py:738-741`): coverage upper 0.9599 is
  not below 0.95, and SE-ratio upper 0.996 is not below 0.93, so `False` is right. The code's
  rule is the plan's (6.3, 7.3) and the docstring's.
- **`red_route`** is empty in every row, which is right: `red_routes` fills only failed
  `interval_calibration` positives, and all five pass.
- **Regime contrast.** `regime_contrast(replicates, property-replicates)` and my own Newcombe
  hybrid score interval (Wilson at z = 2.576, written from Newcombe 1998 method 10) agree to 4
  decimals:

| twin, quantity | twin covered / 1,800 | control covered / 6,000 | difference (99%) | code reading |
| --- | --- | --- | --- | --- |
| LTMLE `ey` | 1,692 (0.9400) | 5,467 (0.9112) | +0.0288 (0.0104, 0.0451) | gain in regime |
| LTMLE `ate` | 1,672 (0.9289) | 5,511 (0.9185) | +0.0104 (-0.0089, 0.0274) | no change detected |
| SDR `ey` | 1,697 (0.9428) | 5,558 (0.9263) | +0.0164 (-0.0014, 0.0320) | no change detected |
| SDR `ate` | 1,701 (0.9450) | 5,573 (0.9288) | +0.0162 (-0.0014, 0.0314) | no change detected |

## 3. `results-reading.md` against the artifacts

Correct as written: the gate counts (94, 22, 14); the `tau5` option row (SE 1.113 to 1.145, lo
1.086 to 1.120, coverage 0.980 to 0.983, q1 0.953 to 0.958); `p4_*` option; `boundaries_*_p4`
option; the default Wald `tau5` controls (0.911 to 0.929, q1 0.69 to 0.76); every primary twin
range; the coverage-floor controls (0.78 to 0.82); the regime-contrast table; the
`sdr_default_pseudo` numbers and its trigger; `up_learned_classifier_tau5_twin`; and the
consequences for `mtp-pricing-calibration`, `X40-sdr-heavy-ratios` (a) and (b), and the four
`wald_policy` licenses, which follow 7.3 from the code-read `reading` column.

Findings are below.

## Findings

### Must-fix

None.

### Should-fix

**S1. The `tau2` option ranges are wrong.** `results-reading.md` gives SE ratio 0.992 to 1.001 and
coverage 0.945 to 0.952. The four rows read SE 1.0185, 1.0010, 0.9953, 0.9923 and coverage 0.9542,
0.9519, 0.9517, 0.9453 (`properties.csv:50,53,63,66`). So the ranges are SE 0.992 to 1.019 (hi up
to 1.050) and coverage 0.945 to 0.954. The reading `calibrated` on all four is right. It matches
the declared expectation of rev 5 (`ey` possibly conservative; neither is).

**S2. The `pricing_ltmle_tau5_tail` `ate` twin passes the floor, but its coverage interval lies
below 0.95.** Coverage 0.9289, CP99 (0.9118, 0.9436) (`performance-tests.csv:16`), SE ratio
0.975 (0.931, 1.023). The regime contrast for this row is "no change detected" (+0.010,
interval containing 0). `results-reading.md` lists it under "All pass" with no remark. The
declaration (`canonical_mtp_policy_variance.py:75-77, 79-87`) says that an under-coverage reading
of a truth twin is confirmed on at least 3,000 disjoint `diagnostic` draws before it is
narrated, and that without a contrast that excludes 0 the docs say only that in regime the Wald
interval meets the 0.90 floor. The reading should record the interval and the route. Until a
3,000-draw confirmation runs, no page (the method-evidence page, the `X39-below-tail-size` text of
7.1, open question 3) may call the in-regime LTMLE `ate` Wald interval nominal or say the tail
size fixes it. The label is not affected: `G39.*.tau5` `wald` stays experimental under 7.3
anyway. The LTMLE `ey` twin's interval (0.924, 0.954) and both SDR twins' contain 0.95.

**S3. The five Wald calibration twins are missing.** `results-reading.md` reports only the primary
twins. 7.3 needs the calibration twins for the `p5` notes (`G10`, `G24`) and the `up_oracle_tau5`
citation. All pass the band rule (`properties.csv:4-18`):

| twin | R | SE ratio (99%) | coverage (99%) |
| --- | ---: | --- | --- |
| `p4_twin` (104,400) | 4,800 | 0.995 (0.969, 1.021) | 0.950 (0.941, 0.958) |
| `p4_sdr_twin` (104,400) | 4,000 | 0.990 (0.963, 1.020) | 0.946 (0.936, 0.954) |
| `p5_twin` (6,400) | 4,000 | 1.001 (0.972, 1.032) | 0.947 (0.937, 0.955) |
| `p5_sdr_twin` (6,400) | 4,000 | 0.993 (0.966, 1.024) | 0.947 (0.937, 0.956) |
| `up_oracle_tau5_twin` (4,000) | 6,400 | 0.984 (0.962, 1.006) | 0.944 (0.936, 0.951) |

Their shrunken-SE and noise controls all fail as designed (hi 0.675 to 0.744).

**S4. Two declared readings that feed 7.3 are missing.**

- *The M2 reading* (plan 6.4, 7.3 `G24.mtp.in_sample` measured note). All four
  `boundaries_*_p4` Wald rows read `rms: contains 1 (the committed shortfall reads as chance)`
  (`properties.csv:33,36,39,42`). So the committed 0.93 to 0.94 is recorded as chance, and the
  `G10`/`G24` Wald notes do not quote a confirmed shortfall.
- *The n = 4,000 Wald rows of the option calibration cells*, which the `G24` measured note quotes
  ("`p4_sdr` at n = 4,000 reads 0.936 below the tail size"). `p4_sdr__wald` reads coverage 0.936
  (0.925, 0.946), SE ratio 0.920 (0.891, 0.950), q1 0.906 (`properties.csv:28`). `p4_ltmle__wald`
  reads 0.937, SE 0.949 (0.920, 0.980), q1 0.897 (`:22`). Below the tail size the SDR default
  Wald's SE interval lies below 1. The 104,400-row twin of the same configuration reads 0.990
  (0.963, 1.020), and the note should quote both.

**S5. The learned-ratio rows are misdescribed, and amendment 3.1.2's text is now false.**
`results-reading.md` gives "Learned `tau5` option: 0.97-0.98". Those are coverages. The four
rows read SE ratio 1.063, 1.071, 1.092, 1.098 (lo 1.006 to 1.022), coverage 0.970 to 0.981
(lower 0.953 to 0.967) (`properties.csv:41-48`). They read "departs from the declared reading"
because every SE-ratio point is below the declared 1.10 (`learned_label`,
`mtp_policy_variance_properties.py:679-682`). The coverage clause of the expectation holds. The
departure is on the narrow side of the expectation, and the option still covers. The plan's
amendment 3.1.2 requires the `G39.*.tau5` license note to say that the learned-classifier option
SE ratio is "about 1.4, above the 1.25 cap". That was probe 5 under d3. The run measures
1.06 to 1.10 under d5, inside the cap. The note must quote the measured reporting reading, as
7.3 already says ("it quotes the `pricing_learned_*` reporting reading"), and drop the 1.4
sentence. Record this in the plan as a consequence, not a change of any verdict. The learned
Wald rows (LTMLE 0.902 to 0.907, SDR 0.923 to 0.929) are worth one line.

### Notes

**N1. The `*_tail_policy` rows are reporting, not gated.** `results-reading.md` puts them in the
table headed "Option rows (policy-weighted variance), gated" with "pass". `performance-tests.csv`
marks all eight `reported = True`, as plan 6.1 and 6.4 declare. Their numbers are right (SE 1.020
to 1.066, coverage 0.957 to 0.965). Move them to "Reporting cells".

**N2. The 400-draw `tail_option` rows are not mentioned.** Plan 6.4 publishes them as a large-n
description feeding open question 3. `pricing_ltmle_tau5_tail` option 1.109 to 1.112, coverage
0.980 to 0.983; `pricing_sdr_tau5_tail` 0.996, 0.953 to 0.960; `p4_*_tail` 0.965 to 1.011, 0.933
to 0.940 (`properties.csv:82-97`). At 400 draws the half-width is about 0.09, so lower ends of
0.886 to 0.913 (`p4_sdr_tail` `ate`, `pricing_sdr_tau5_tail`) are expected at a ratio of 1. They
carry no clause reading and must not be described with one, because the clause would label them
`red: too narrow`.

**N3. `sdr_default_pseudo`: the trigger is silent, but the SE interval excludes 1.** SE ratio 0.948
(0.905, 0.996). The trigger reads as declared, so there is no Fix-9 and (b) holds. The 7.2 SDR
caveat should quote the interval and must not call the default pseudo learner's Wald
calibrated. The declared meaning of a silent trigger is "no shortfall to 0.92 or below
detected" (`canonical_mtp_policy_variance.py:104-109`), and the coverage interval (0.925, 0.960)
fits that phrase.

**N4. The 7.4 tutorial branch follows from the `tau3` twins' pass.** The `price_down` rows of
`G39.ltmle.tau3` gain the gated-n note, the printed row changes, and the
`sequential-pricing` notebook is refit (`-m slow`). Name it among the consequences.

**N5. The regime contrast is not in any artifact,** by declaration: no harness hook sees both
phases. The registration must publish the table of section 2 (or the code's output) on the
method-evidence page, with the commit it was computed at. The fast tier cannot check it unless a
test recomputes it from the two parquets. A small test that calls `regime_contrast` on the
committed artifacts and pins the four readings would close that gap without a rerun.

**N6. Provenance details.** `run.log:2` names the output directory `...-20261113T1715Z`, although
the run started at 17:03Z. This is harmless, since the stamp is the runner's label. The run was
on Windows (`run.log:2`) and the refits here on Linux agree to 1e-11. The manifest's top-level
`n` 5,600 is the default `scenario_n` fallback, not a cell's n, and every cell's n is in
`scenario_n`.

**N7. Nothing was chosen after the run.** Every label `results-reading.md` uses comes from a
code-read column (`reading`, `follow_up_trigger`, `red_route`, `regime_contrast().reading`) or a
declared expectation in the module docstring at `a1c62db0`. The 7.3 consequences follow the
plan's table. None of S1 to S5 changes a verdict, a margin or a count.

## Registration

Nothing blocks it. Fix S1 to S5 in `results-reading.md` and in the texts written from it, then
register. No re-declaration and no rerun is needed. S2's 3,000-draw confirmation is needed only
if a page is to narrate the LTMLE `ate` in-regime shortfall. Without it, the page states the floor
and the interval.
