# X132 Part C: design review of the declared `inverse-weight-calibration-families` study

**Reviewed:** `declared-C.md` rev 1; tmle `claude/project-thread-ht43c5` at `36c4ae3265` (study
module, properties, laws, regenerate, declared design test; `_weight_calibration.py`,
`_weight_families.py`, `_weight_survival.py`, `_weight_cl.py`, `_weight_longitudinal.py`,
`_censoring_steps.py`, `_step_runs.py`; diffs of `b3926b0171` and `dc1b94f94d`); `probe-C/`.
Nothing was run except read-only recounts. My scratch scripts recount every gated cell from the
CSVs and recompute the sizing on their own.

**Verified:**
- All 47 gated pilot counts match the CSVs exactly.
- No key is duplicated, and every probe row sits on `x132c-probe`.
- The product is 0.9593, as declared.
- The budget is 48.8 CPU-h (45.6 gated), as declared.
- Declared streams are `x132c-<group>`, disjoint from the probe, smoke and P0-C streams.

## Verdict: run after fixes

No blocker. The fixes are a witness, corrections to section 6 and to the reason given for F-CL,
and some wording. None changes a count, a law or a bound.

## Findings

**1. Major: section 6's claim that "the oracle groups replay bit for bit" is false for Part B's
O-LB5c.**
- Part B gives O-LB5c `n_folds = FOLDS`, while its other oracle groups use 1
  (`inverse_weight_calibration_longitudinal.py:588`).
- Its competing members read the patched factor in role `learned_role` (`"estimated"`,
  `_weight_longitudinal.py:1093`). The cumulative member is `"estimated"` when any step is learned
  (`:1736`).
- After `b3926b01` both take `unit_fold` (`:837-856`, `in_folds`), so O-LB5c's groups and rows
  move. Exactness is unaffected, because ranks within a fold of a fixed score are still free of
  labels.

This supports the full rerun: a splice of "the learned groups" would have missed O-LB5c.
*Fix:* in section 6, list the groups whose readings take folds (a role of `"estimated"` and
`n_folds > 1`). Have each regeneration's record compare every other group's rows with the
committed rows, fail on any difference, and print the groups that moved. Do the same for Part A,
after checking that its oracle groups really take the declared role.

**2. Major: no witness that the fold reaches the survival and CL recorders, or the readings of
each family.**
- The only witness is at the level of `groups` (`test_weight_calibration.py:683`).
- `test_weight_calibration_survival.py` and `test_weight_calibration_cl.py` contain no reference
  to folds.
- Neither of the following would fail any test: `StepRecorder.set_edges` or `RunRecorder` going
  back to pooled edges, or `cl_weight_reading`, `atmle_weight_reading` or
  `mediation_weight_reading` dropping `fold=`.
- F-CS, F-CL, D-CS and D-CL-c rest on these paths, and F-CL sits near its bound.

*Fix (before the runners):*
- On a law with discrete covariates where pooled edges split a cell, add one deliberate-mutation
  witness per recorder: pooled edges must split a cell, and the shipped edges must not.
- In each family, assert that the reading passes the fit's `folds.assignment`. A mutation that
  sets `fold=None` must fail.

**3. Major: F-CL's ceiling is raised for the wrong reason.**
- The declaration (1.5), the cell comment (`inverse_weight_calibration_families.py:861-864`) and
  `SIZE_CEILING_FITS` all justify 0.075 by pass probability. That is an argument about power, and
  the rule does not accept it.
- An argued reason does exist. The CL family holds about 16 members that are close to
  independent (visit members on disjoint rows). With exact members, the Bonferroni any-rate is
  1 - (1 - 0.05/16)^16 = 0.049, so a 0.05 ceiling leaves no margin even for perfect members.
- F-CL is also the family's only size cell, since there is no oracle. It therefore plays the role
  of the S cells, and those carry 0.075.
- The probe agrees: the treatment visit members carry 20 of the 24 hits, and the cumulative
  members 5 of 600.

*Fix:* state this reason in all three places. The docs should say "at most 7.5% on correctly
specified fits (observed x)", not "5%". I agree with the value (question 1).

**4. Minor: the exact-cell conditioning carries the sizing, and its argument gained a condition.**
- The product is 0.959 conditioned and 0.270 unconditioned. For example,
  S-SI__mediated_intermediate_0_1 at 115/2,000 has an unconditioned pass probability of 0.80.
- The mediation folds are stratified by treatment (`_mediation_nuisance.py:189-193`), and O-S and
  O-SI cross-fit their `Oracle` learners. Groups therefore depend on A through the fold
  assignment, so `fold_key`'s docstring ("the bins read no label") is not literally true.
- The dependence only balances the treated counts per fold. To first order that lowers the
  variance of the observed statistic relative to the redraw, which is conservative.
- The pilot agrees. The O-S members pool to 812/16,000 (0.0508), and the O-SI members to
  1,028/20,000 (0.0514, p = 0.19 against 0.05).

*Fix:*
- State the argument in declared-C 2 and correct the docstring.
- Record each fit's reference kind in `key_record`, and fail an oracle cell that is not read on
  `"redraw"`. A chi-square fallback would otherwise enter an exact cell silently. It cannot occur
  at these sizes, but nothing checks that.

**5. Minor: S-CS__any is sized from P0-C (334/10,000, 0.033), not from the probe on the declared
code (116/3,000, 0.039).**
Both give a pass probability of 1.0, so the sizing does not move. *Fix:* use the probe or the
pooled count, or state why P0-C's count is the one read.

**6. Minor: D-CL-a confounds two changes.**
- `treatment-drop` is `OmitColumn(ByBaseline(main_logistic()), L)`
  (`continuous_time_longitudinal_law.py:990-995`), not VisitTerms without L.
- VisitTerms' own docstring says the main-terms learner's noise alone flags 23% of baseline
  members at 0.05.
- R-CL (`__any` 5/200) suggests the noise does not reach the family level. Still, the cell
  changes the learner and the covariate together.

*Fix:* use a VisitTerms variant without the `b*L` and `v*L` columns, or word the cell as "the
default main-terms learner without L".

**7. Minor: departures from plan 5.1 that the declaration does not state.**
- There is no ATMLE oracle group. This is acceptable, since F-AT is gated at the stricter 0.05,
  but say so.
- F-EP has no missingness product: `point.draw(..., 0.0)`, family 4.
- The "h under calibration alone" reading was dropped.
- Omitted-covariate detection was replaced by overconfident fits. The docs must therefore say
  that the members cannot show an omission that leaves the fit calibrated on its own score.

*Fix:* list each departure with its reason. Add one omission reading at 400 keys
(`censoring-drop` on F-CS, about 0.3 CPU-h) so that "cannot show" carries a number.

**8. Minor: how readings and detection magnitudes are worded.**
- R-AT-c reads 16/200 (0.08), above nominal. Docs should describe it as what the members report
  about noisy spline weights, with an interval (about ±2.7 points at 400 keys), and not as a size.
- D-CL-c's factor was chosen from the probe: x4 read 173/200 (0.865), and x6 reads 80/80. The
  docs should give the factor, and the x4 probe as a probe.
- A 400-key reading at x4 (about 2.2 CPU-h) would show where detection falls off. That is
  optional.
- D-S-c detects at n = 4,000 while F-S measures size at 2,000. Docs should state each n.

**9. Minor: section 6's claim that the fold fix does not change the family size.**
Eligibility reads whether groups form (`codes >= 0`), and groups are now cut within folds. A
smaller family could raise a slope flag. *Fix:* recompute the family sizes on a sample of
stage C keys on the final code before saying the stage C rows stand.

**10. Nit:** section 7 (the smoke) is empty. Fill it in before the brief.

**11. Nit:** "counts are multiples of 400" has an exception: 1,000 (design test, last
assertion; Part B's precedent). Say so.

**12. Nit:**
- Item 4 says F-AT fits TermsLogistic for treatment. On law a5 the treatment learner stays the
  spline (`_atmle_fit`).
- O-SI's `MEMBERS` names (`"treatment tilt (delta 0.5)"`) are not the library's
  (`"treatment tilt[delta=0.5]"`). The slugs coincide, so the columns are correct, but use the
  library's names.
- For law `coarse`, "censoring hazard 0.30" is `c0`. The hazard per cell is about 0.1 (laws
  docstring).

## Answers to section 8

1. **F-CL at 0.075:** accept, with the theoretical reason of finding 3. Staying at 0.05 is not
   feasible. Its pass probability is 0.44 at 2,000 keys, 0.59 at 4,000 and 0.79 at 32,000, and
   neither a larger n nor fewer members lowers a Bonferroni any-rate that already sits near 0.049.
   At 2,000 keys and 0.075, the cell passes with probability 0.99 at a true rate of 0.05 and 0.89
   at 0.055.
2. **Detection controls:** each one shows its failure: 78/80 to 80/80, and 40/40. The
   overconfident fits plant miscalibration within groups of the fit's own score, which is exactly
   what the members target. D-S-c's h without W1 makes h's average over the mediators disagree
   with g along g, which the compatibility member reads, and D-S-c__treatment reads 0/80, so the
   signal does not come from g. D-CL-a needs finding 6. M-S and M-CS-tie are mutations that are
   not zero at the truth: 800/800 and 63/64.
3. **O-CS cumulative members:** the unconditioned posterior is correct, since the members are not
   exact. At 7,200 keys the 0.075 ceiling fails only above a true rate of about 0.068, against a
   pilot of 0.052 to 0.055. The docs must call these members "at most 7.5%", never exact.
4. **Full reruns of Parts A and B:** agree. They are cleaner than a splice, and finding 1 shows
   that a splice keyed on "learned groups" would be wrong. The rerun adds no new chance of a red
   cell to groups that replay. Add the replay comparison and the list of moved groups.
5. **Readings:** 400 keys suffice for a descriptive rate (±1.5 to 2.7 points). They answer "what
   the members report on the default and spline learners" only if worded as readings with
   intervals (finding 8). Every gated claim is about fits on the law's own terms, and the docs
   must say so.
