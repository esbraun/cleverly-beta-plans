# X221 plan review, rev 1

**Verdict: amend then implement.** The defect is real, the mechanism (a checked record after the last
stamp, X220's shape) is right, and the check never moves an estimate. Three points would leave an
unsupported claim or let the gate pass for the wrong reason. All three are fixed by editing the plan.

Read at plans commit `2851ffa5cfe3`; code at cleverly-tmle `4940e26b`.
Counts: **3 blockers, 6 majors, 8 minors, 0 nits.**

## How the table was checked

Two readings, both from the repository root with `PYTHONPATH=. .venv/bin/python`:

- **Artifacts.** A script over `performance-tests.csv` and `properties.csv` of every Part A study listed
  the names each scenario scored, the verdicts and the calibration cells.
- **Configuration.** A second script wrapped `classify_longitudinal_fit`, ran each study's
  `draw_and_fit(replicates=1, n=2000, n_jobs=1)` and printed the support row each primary fit reached
  (26 study modules, 55 s). It is the check that found B1 and M1. It did not cover `deep-ltmle-stack`,
  `survival-ctmle`, `parametric-gformula` or `option-ratio-trim-hazard`, read from artifacts or rows only.

## Verified plan claims

| claim | verdict |
| --- | --- |
| Line references: `_support.py` 193, 320, 1098, 3128; `estimator.py` 3243, 8287, 10220, 14528, 14579 | correct |
| Section 0 counts: G15, G31.weighted, G31.weighted_per_horizon 15 of 15; G31.competing 24 of 24; "all" on G14.three_arm (15), G14.continuous_time (12), G14.end_of_study (3), G31.three_arm (15), G31.isotonic (10) | confirmed, one fit each at n = 2,000, seed 1. G32 and nodes4 rows not refitted |
| Each gated cell of G14.*, G15, G31.*, G32.* scores the one estimand the table names | correct (`LABELS`, `ESTIMAND`) |
| "All" rows G11, G12, G13.*, G14.survival, G17.survival, G27, G30.survival, G31.survival, G32.survival, G34.survival.*, G37.in_sample, G38.in_sample, G44.law_s, G48.*, G49.*, G61.levels, .density, .classifier, .vector, G62.three_node, .four_node, G63.held.in_sample, .competing, .mtp, G63.multinode.in_sample | primaries reach that row and pass on the study's regimens; interior visits by the bracket rule where a study scored 1, 3, 5. See M3 on regimens |
| G24.survival.in_sample "all" | correct |
| **G24.survival.cross_fitted "all"** | **wrong, B1** |
| **G37.cross_fitted, G38.cross_fitted "visit 3"** | **wrong, M1** |
| G18.*, G14.competing, G30.competing, G45.*, G51.* | correct |
| G17.three_arm | correct: primaries score 1 vs 0, 2 vs 0, levels 0 and 2. Its red `three_arm_t3` cell (coverage 0.9568) is stated in the row's limit |
| G68 | correct: 3 of 6 primaries and 2 of 6 stacked cells fail, and the row's limits state it |
| G31.isotonic | correct: arm 1 at visit 2 (`isotonic_t2`), arm 0 at visit 1 (`isotonic-binding`) |
| G24.competing, G34.competing | correct: death (second cause) at visit 2; first cause, odds x2 vs natural course, visit 3, red with a stated limit |
| G61.cross_fitted, G63.held.cross_fitted | contrast and risk cells both gated and passing |
| G63.multinode.cross_fitted | only `crossfit_contrast` and `crossfit_policy` exist, so the rule difference and the level of always drop out |
| G55.*.survival | differs by row, m1 |
| G11.nodes4, G12.nodes4 | correct. `rr_survival` and `survival_rr_survival` pass but are not in the row's `cells` |
| Every longitudinal curve row is in the table or excluded for a true reason | **false for G29.g3, M4.** G60.*, G62.msm and G66.survival are correctly out |
| G16 and G31.clustered* are experimental by status | G16 confirmed (`unmeasured_estimand_plugin`) |
| No estimate, interval, law, cell or verdict changes, so no study reruns | correct |

## Blockers

**B1. G24.survival.cross_fitted is declared "all", but only one contrast was measured with folds.**
The `sdr_survival` primary runs one fold: `N_FOLDS_OF` gives five folds to
`sdr_end_of_study_crossfit` only (`canonical_longitudinal_sdr.py:212-214`), and the recorded fit
reaches `G24.survival.in_sample`. The only cross-fitted survival cell is `survival_h2`, `always vs
never @ t=2` (`longitudinal_sdr_properties.py:54`). The plan would keep both risks at both visits, and
the visit-1 difference, supported on no evidence: the defect this row fixes.
*Fix:* move the row to "difference 1 vs 0, visit 2". `None` stays right for `G24.survival.in_sample`.

**B2. Test 1 would pass B1.** It asks for "a scored check for each statistic, regimen and cause" in the
cited studies. The cited study does score them, in the wrong configuration. Section 2 requires "the
row's own configuration", and nothing in test 1 checks it. G55.sample_size.survival has the same trap:
the L4 primary runs `scaled_var` only.
*Fix:* the test maps each scenario and cell to the support row its fit reaches, by classifying one small
fit per scenario, and accepts evidence only when that row is the declaring row. The one-replicate
`draw_and_fit` route above took 55 s for all studies; commit the mapping and check a cheap subset if the
CI budget needs it. Add a mutation: declare G24.survival.cross_fitted as `None` and the test fails.

**B3. Matching other plans by "their regimen kind" cannot express the declared targets.**
The natural course and the intervention have the same kind. G61 rows hold the single kind `mtp` for
`shift` and `natural`; G34.competing and G37 hold the single kind `tilt` for x0.5, x2 and the natural
course (`regimen_kinds`, `_support.py:2543`, unions the kinds of all plans). So:
- on G61.cross_fitted the level of `natural` matches "level of the intervened regimen" and stays
  supported unmeasured;
- on G34.competing the x0.5 difference matches the x2 one, and the reversal rule makes it worse;
- on G63.multinode.cross_fitted a known rule has the kind `static` (`regimen_kinds` docstring), so a
  kind match cannot tell a rule from a switched static plan.
*Fix:* give `MeasuredTarget.regimens` a descriptor: the static code; `natural` for an identity policy or
a tilt of 1; the odds factor for a tilt; and `rule`, `stochastic` or `mtp` otherwise. State what a match
on the last three means. Test the natural level on G61.cross_fitted and x0.5 on G34.competing, and add
the mutation "compare the kind only".

## Majors

**M1. G37.cross_fitted and G38.cross_fitted would lose measured support.** Their `repeated_folds_5`
primaries (2,400 replicates each) reach exactly these rows and pass for every regimen, level and
difference at visits 1 to 3 (rule plans from visit 2 on G38). The table keeps visit 3 only.
*Fix:* declare both `None`, all visits. G37.bounded and G38.continuous stay at visit 3.

**M2. The derived paths of section 4.5 lose one measured output and keep one unmeasured one.**
- *Lost:* `derived_bootstrap` always calls `combine_support(parents, kind="derived")`
  (`inference/results.py`), also for a restricted mean. The percentile RMST under always 1 reads visits
  1 to 4, and visit 1 becomes experimental, so it turns experimental although `boot_rmst_survival`
  measured it. Reproduced on synthetic records: `[experimental, ok, ok, ok]` gives `experimental`. The
  plan's own control ("keeps its percentile level") would fail, and `_qualify_restricted` cannot restore it.
- *Kept:* G11.nodes4 licenses `derived`, so `contrast()` of the arm-1 percentile risks at visits 2 and 4
  combines two supported records and reads supported. No cell scored it. Section 2 itself says two
  calibrated levels do not calibrate their difference.
- *Ambiguous:* `ratio_contrast` and `smooth_contrast` both pass `kind="derived"`, so `combine_support`
  cannot see that the caller is `ratio()`.

*Fix:* pass an explicit argument from the call sites (`linear_functional`, `ratio_contrast`,
`derived_bootstrap`) that says whether to read `row_record`. For any row with `targets`, an arbitrary
`contrast()` of measured levels reads experimental, for the Wald and the percentile record. State that no
percentile ratio is measured. Test all three.

**M3. `targets=None` passes regimens no study ran.** Section 2 says arm 1 does not stand for arm 0, and
section 3 defines "all" as the regimens "the study declared", but section 4 defines `None` as "the whole
curve was measured" and skips the check. A G11 fit of `early=(1,0)` and `late=(0,1)` against `never`
reports 10 of 10 estimates supported today and would after the change; `canonical-ltmle-survival`
scored always, never and one rule. Known rules share the static key, so any rule passes too. This
predates the row and is outside its scope file, so it is not a blocker.
*Fix:* either give "all" rows a regimen set (`visits="all"`, `regimens=...`) and check it, or say in the
plan, the docstring and the user guide that the row, not the target, decides the regimen pattern on
those rows, and open a row for it. The first is better: B3's descriptor already does the work.

**M4. G29.g3 is a curve row and is left out for a false reason.** Section 1 excludes parametric
g-formula rows because their "parameters are not regimen risks". G29.g3 has family
`{competing, regimens, static}`, kinds `point, wald`, four visits, and reports `cif_regimen[...]`. Its study
scored relapse at visits 2 and 4 and death at visit 4 under treat-all, and the relapse difference at
visit 4. The never-treat incidences, the death difference and the other visits have no check.
*Fix:* add it: level of treat-all, first cause, visits 2 to 4; level of treat-all, second cause, visit 4;
difference, first cause, visit 4. Confirm the cause order in the study.

**M5. Leaving `point` out keeps the unsupported claim where it is weakest.** `support_for` on G15's
classification returns `supported` for `truncated_cumulative_plugin`, `constant_node_plugin` and 15 other
withholding statuses. So an arm risk reads experimental when the fit is healthy and *supported* when its
interval is withheld, for example for a binding truncation. The finding is about a bias common to both
arms, which is a point claim as much as an interval claim.
*Fix:* apply the check to `point` on every row that declares `targets`, with a reason that names the
estimate, not the interval. If the row keeps `point` out, say so in the label text and the docs, and add a
test that pins it. G50 measured only the arm-1 risk and the difference at visit 2; declare that then.

**M6. A passing joint band does not measure each member.** Its critical value is far above 1.96, so one
member's error is diluted. For independent members, a standard error 15% too small gives that member's
interval coverage 0.904, while the 15-member band covers 0.941 (0.9 factor: 0.922 against 0.945;
`scipy.stats.norm`, Sidak critical value). G62's band passed at 0.9413 and G63.multinode's at 0.9415.
No line of the section 3 table needs this rule: each "all" row has primaries.
*Fix:* delete the sentence in section 2 and the "or a joint-band cell" clause in test 1. The reverse
stays true: a band still needs its members' support.

## Minors

**m1. G55 resolves now, and differently by row.** `risk_regimen[arm1 @ t=5]` is a gated primary under
`scaled_var` and passes, so G55.scaled_var.survival keeps it. Under `sample_size` the only reading is
`reported_calibration/l4_ss_one_step_risk__widened`, role `diagnostic`, so that row keeps the difference
only. Write two lines, and G63.multinode.cross_fitted as its two gated cells.

**m2. The bracket rule is acceptable, but its argument is not.** Along the curve the risk set, event
count, censoring product and positivity change too, and X220 required the exact visit. `tilt_ratio` is a
one-sided cap, not a range between two measured ends (`option_covered`). The evidence that does support the
rule: in the ten studies whose primaries scored a name at three or more visits, 145 interior readings had 0
failures; 102 lay outside the SE-ratio range of their two end visits, by at most 0.034, and coverage fell at
most 0.009 below the lower end. Cite that. Mark a bracketed visit in the declaration (`cell` cannot name
one) and say in the docs that a visit between two measured visits is covered by interpolation.

**m3. `row_record` must not outlive a new condition.** `replay_support` and `with_sparse_note` rebuild or
`replace` a record. If they copy a supported `row_record`, a reader of it regains support past a truncation or
sparse-history label. Apply the same condition to `row_record`, or drop it. `_replayed_history_labels`
only appends to a record that already carries the check, so a second check there is unnecessary.

**m4. One reason per target floods the summary.** `_summary.py:1230` groups names by reason text. A G15 fit
would print 14 separate sentences. Use one reason per row and kind ("Row G15 measured only the difference
between static arms 1 and 0 at visit 5, not this estimate"), so the names group, and check
`plain_support_reason` strips the row id.

**m5. Section 4.5 misstates the E-value.** On a curve, `time_to_event_rr` reads `result.ratio(...)`
(`evalue.py:1200`), so it takes the ratio's label, not the inputs'. The outcome is right: on G11.nodes4 at
visit 4 it stays supported with its ratio. Fix the sentence and test it.

**m6. Tests.** "A repeated fit" cannot fail on Part A as written: the only repeated curve row, G44.law_s,
is `None`. Use a monkeypatched `targets`. Add mutations: skip `components`; skip each draw's estimates;
skip `unprojected`; restore the B1 declaration; compare the kind only (B3). Replaying a G15 fit at an
uncovered bound should keep both reasons.

**m7. Docs list.** The gated rows also have these evidence pages, none listed: `hazard-mtp`,
`hazard-time-varying`, `hazard-time-varying-multinode`, `longitudinal-incremental-interventions-dropout`,
`option-stopping-ltmle`, `isotonic-binding`, and the sequentially doubly robust and parametric g-formula
pages. In `longitudinal-tmle.md` the text after the four-decision table says a restricted mean "requires
eligible input risks" and a percentile interval "supported input intervals". Both become false. Also read
`user-guide/plots.md`, `assessment.md`, `inference.md` and `capabilities.md`. The section "Read the support
label" says a supported label means a study "checked a setup like your fit"; it must now say "this estimate".
In notebooks, `weekly-outcomes`, `separable-effects` and `plots` also mention labels.

**m8. Say what `None` means for a new row.** Test 1 fails a new curve row "that declares neither", but
`None` is the default and cannot be told from a missing declaration. Make it an explicit sentinel
(`ALL_TARGETS`) or keep a list of rows that declare it.

## Checks with no finding

- **Stamp order.** Score restamp, replicate weights, jackknife and sparse history all precede the proposed
  call. `_finish` attaches only the C-TMLE selection record. `median_estimates` carries the first draw's
  record, which the check then replaces. `record_fit` runs last.
- **Bands.** No row with a restricted target list licenses `band`, so no measured band loses its label.
- **Incidence totals and odds ratios.** Only G11.nodes4 and G12.nodes4 of the gated rows license `derived`.
- **Identity by code.** `_static_arm` reads one common code across decisions and extends to three levels.
- **Studies.** "No study" is right under `guide/studies.md`: nothing gives a reason to rerun, and
  calibrating the missing risks is new evidence, not a deferred defect.
- **Nuisance standard.** All four points met: no learner code, and no target, reason or test reads a learner.
- **Linear remainder.** Not applicable, as the plan says.
- **Scope split.** Right. Both parts stay in this row, so the defect is not deferred. The user guide should
  say after PR A that end-of-study rows are not yet checked by target.

## Acceptance criteria in scope.md

| criterion | covered |
| --- | --- |
| Weighted G31 rows by targeting method; no transfer from G15 or the unweighted rows | yes, test 2 |
| Levels and differences separated; arm evidence required | yes, subject to M5 |
| Both weighted arms, the contrast, unweighted controls | yes |
| G32.survival_per_horizon against one-step G32.survival | yes |
| nodes4 risks and difference apart from restricted means and percentile intervals | tested, but the percentile control fails as designed (M2) |
| Competing rows, cause order, visit selection | yes |

## Open questions

| question | answer |
| --- | --- |
| Do bracketed visits count? | Yes, with the argument and disclosure of m2. |
| Should Part B wait? | No. Same row, second PR. Fix B2 and B3 first, since Part B rests on both. |
| Should a study measure the missing risks? | Yes, as a new row after PR A. It should not block this one. |

## Remediation, plan rev 2

| finding | answer | where |
| --- | --- | --- |
| B1 | adopted: difference 1 vs 0 at visit 2 | section 3 |
| B2 | adopted: evidence counts only when its fit reaches the declaring row; mutation added | section 2, test 1, test 5 |
| B3 | adopted: descriptor per plan; natural course, tilt factor and rule told apart | section 2, section 4.4, tests 2 and 5 |
| M1 | adopted | section 3 |
| M2 | adopted: explicit argument, for Wald and percentile; arbitrary contrasts experimental | section 4.5, tests 2, 4 and 5 |
| M3 | adopted, first option: every row declares its plans. A switching static plan counts as a rule that ignores the history; a pair of plans needs its own scored difference | sections 2, 3 and 4.1 |
| M4 | adopted | sections 1 and 3 |
| M5 | adopted: `point` is checked, and matches a target of any interval type | section 2, tests 4 and 5 |
| M6 | adopted: the joint band is no evidence for a member | section 2, test 1 |
| m1 to m7 | adopted | sections 2, 3, 4, 5 and 8 |
| m8 | adopted by M3's fix: `None` means "not declared", and Part B's rows are a pinned list | section 4.1 |
