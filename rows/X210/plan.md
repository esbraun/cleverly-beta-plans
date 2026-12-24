# X210 What the joint-coverage control establishes
Rev 2, 2026-12-23

## 0. Sources read

Plans at 5b10698ec6a6, rows/X210/scope.md and external-review/external-follow-up-audit-findings.md:2042–2065 give EFA-027 and the substitution. All library anchors below refer to e4fbbc29054e7804c4e8054e365b1de813516700. The evidence comes directly from the registered records and code. No external theorem is needed.

- tests/studies/ltmle_survival_properties.py:3–22,311–375 identifies the fits and family. The correctly specified calibration stream supplies 9,600 samples at n = 2,000. The ten reported parameters include two duplicate pairs, leaving eight distinct parameters. Keep the dedicated curve_always batch separate.
- tests/studies/evidence/simultaneous.py:3–22,282–323,477–512 records two whole-family indicators per fit. Each estimate column holds a maximum standardized deviation on that procedure's own scales. Each std_error holds its critical value.
- tests/canonical/ltmle_survival/properties.csv (the two simultaneous_coverage/all_reported rows) and property-replicates.parquet (same keys) confirm the overlap and counts below. The design and rerun rules are in guide/studies.md:264–346 and docs/development/method-benchmarking.md:673–684.

## 1. Scope

Keep precisely two statistical conclusions. The band's exact 99% joint-coverage interval lies inside [0.92, 0.98]. The pointwise intervals read jointly have a 99% upper endpoint below 0.95. Correct every claim that these tests prove improvement. Add an independent check of the paired observations supporting the survival page.

Use this interpretation throughout. “These checks do not test a difference in coverage or isolate the effect of the critical value.” A new superiority criterion chosen after seeing the selected results would answer a different question and would lack a prospective design. The existing paired records let readers see the full observed comparison without that inference. Keep every threshold, verdict, owner and support label. No public API change or runtime refusal.

## 2. Statistical argument

For replicate r let B and P indicate coverage of every truth by the default band and by all pointwise intervals respectively. The two targets are Pr(B = 1) and Pr(P = 1) under the declared law. Their separate criteria overlap whenever the same interval lies within [0.92, 0.95). In particular the actual band interval [0.92389435, 0.93734089] passes both. The pointwise interval is [0.71098950, 0.73462163].

Count (B,P) by replicate. Direct inspection gives 6,940 both, 1,996 band only, zero pointwise only and 664 neither. Thus 8,936/9,600 = 0.93083 and 6,940/9,600 = 0.72292. The signed sample difference is (band only minus pointwise only)/9,600 = 0.20792. This is descriptive arithmetic on the same fits. Zero pointwise-only observations give no nesting guarantee. The band falls 1.92 percentage points below nominal and even its 99% upper endpoint is below 0.95.

The default Mammen band uses 10,000 draws and logit-based transformations. Pointwise intervals use their own scales. Stored maxima differ across the two procedures on all 9,600 pairs. Swapping cutoffs while silently exchanging statistics cannot identify a critical-value effect. That attribution would need a comparison holding transformations and everything else fixed. No estimator, identification, influence curve or remainder changes. No estimated-index linear remainder or H1/H2 condition arises in counting indicators.

## 3. Code

Correct the interpretation in tests/studies/evidence/property_verdicts.py:922–934 and tests/unit/test_method_evidence.py:2125–2141. Clarify tests/studies/mar_arm_indexed_laws.py:382–384. The Gaussian calculation checks whether the pointwise control can under-cover. It cannot establish a band effect. Leave the executable marginal verdicts at property_verdicts.py:942–978 and accounting clauses at 3238–3257 intact. Preserve the distinct paired scale and reference controls and diagnostics. No new shared statistic, summary column or manifest change.

In test_method_evidence.py add a survival-only artifact test and private paired-count helper. Select exact family, label, suffix and role on each side. Require one binary covered value per side per replicate, matching n, requested count, zero failures and complete keys 0 through 9599. Pivot or join one-to-one with explicit key equality. Never rely on physical order or silently drop losses. Check each indicator against its own statistic and cutoff. Reconcile counts with both published coverages and the survival narrative. Keep the helper independent of the verdict implementation.

## 4. Tests

- Extend tests/unit/test_simultaneous_cells.py:128–152 to pass the real band endpoints under both roles together through simultaneous_coverage_verdicts. Both must pass. Also test a reversed pair with band [0.923, 0.932] and control [0.934, 0.944]. Both pass. Pin inclusive calibration edges and strict failure at a control upper endpoint of 0.95.
- Exercise the same paired helper on committed rows, copying B into P for zero and swapping the procedures for reversal (move each statistic, cutoff and indicator together, retaining destination keys). Require signed counts +1996, 0 and -1996 respectively. The reversed real band fails calibration. Separately exercise equal totals with discordances in both directions. Check all four actual counts, so taking absolute differences or assuming nesting fails.
- Shuffle one side, then separately duplicate, omit or mislabel a replicate. Only reordering preserves the reading. Include a synthetic pair where applying one side's statistic to the other's cutoff changes coverage. Require agreement with the actual indicators and catch a flipped bit. Pin the two marginal conclusions, below-nominal caveat and absence of critical-value attribution on the affected pages with focused documentation checks. No statistical pass flag for the signed count.
- Check complete paragraphs and individual table rows in all four pages in §7. Normalize whitespace across wrapped lines and locate each passage independently by section and subject. Fail on missing passages. Require the applicable marginal results, retain the default study's two named reds and the stacked study's independent quantile check. Reject affirmative claims of improvement from these gates or restoration of nominal coverage by widening. Mutation checks must catch reintroducing the wrapped “critical value does work” and “wider critical value restores the nominal joint rate” sentences even alongside correct caveats. Allow legitimate paired scale comparisons and quantile accuracy statements.

## 5. Studies

Zero study CPU-hours. canonical-ltmle-survival and every other simultaneous_coverage consumer are unaffected numerically. Only explanatory text and independent tests change. Neither fix of a failed study nor invalidation of measured verdicts applies. No regeneration, rerun, comparator, fresh law, sizing or power calculation. Do not treat the prior band reread as independent confirmation. Any proposed statistical rule change or new study requires a revised plan and independent study-design approval before execution, including control power and per-cell and joint pass probabilities under guide/studies.md. Never loosen a threshold.

## 6. Plots and assessment

All unchanged. No new result, key, method, engine, target, option or kind. No plotted or assessed input changes.

## 7. Documentation

Read whole paragraphs across line breaks under docs/technical-reference and the corresponding tests and study comments. Recheck equivalent wording on current main before handoff.

- In inference.md:2176–2180 state the two marginal criteria and their limits.
- In method-evidence/default-simultaneous-bands.md:30,140–149 correct both the control definition and the results paragraph. Every pointwise control had its upper endpoint below 0.95. Only 23 of 25 bands met calibration. Keep categorical_ltmle and cde_z0 red under reporting with band-finite-sample ownership and preserve the oracle comparisons.
- In method-evidence/stacked-arm-indexed-missing-outcome-cvtmle.md:265–272,288–306 distinguish the Gaussian design calculation from the measured results. All four pointwise upper endpoints fell below 0.95 and all four band intervals lay within [0.92, 0.98]. Neither result establishes restoration to 0.95. Preserve the separate max-t quantile accuracy check and its Šidák and Bonferroni mutations. They check critical values, without isolating how changing only a cutoff affects coverage.
- In method-evidence/ordinary-survival-curve-longitudinal-tmle.md:122–123,181–192,214–217,272 preserve the registered tables and prior-band history. Add the paired counts, scales and shortfall from section 2 beside the current reading. Distinguish the prior multiplier comparison from the pointwise control. Preserve the selection caveat in docs/roadmap.md:617. X210 has no library roadmap entry to remove.

## 8. Order and gates

No row dependency. Merge this plans revision and independently review the pinned plan before implementation. Recheck main, read .claude/rules/documentation.md, add witnesses, correct prose and review all occurrences. Restore the survival artifacts in the implementation checkout. Run focused simultaneous-cell and survival evidence tests with their data, relevant documentation checks, docs impact, lint, formatting and nox -s docs. Leave whole-suite and whole-artifact checks to CI. Review the shared test edits for necessity and unchanged floors and disclose them and the unaffected study classification in the PR. Obtain independent implementation and statistical-claim review, remediate, then open a merge-ready PR with full-ci for the shared evidence module. Require green jobs and follow the project merge and handoff rules.

## 9. Open questions

None. Keep the registered conclusions marginal and the paired counts descriptive.
