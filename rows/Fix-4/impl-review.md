# Fix-4 implementation review (stage A)

Reviewed 2026-11-12: commits `40c3c94`, `0459101`, `a780325` and `e011c63` against base `1136744`, judged against
plan rev 2, `plan-review.md` and the stage A entry in `progress.md`. The later uncommitted docs
edits in the working tree belong to another agent and are out of scope. Every test run below
used a `git archive e011c63` export under the scratchpad, with `PYTHONPATH` pinned to that export, so
those docs edits did not affect the results. No file in cleverly-tmle was modified.

**Verdict: remediate then design review.**

Counts: blocker 0, major 2, minor 3, nit 4.

## Checks

| check | result |
| --- | --- |
| 1. plan sections 3 and 4, decisions 1 to 11 | Decisions 1 to 10 are sound, and decision 4 is correct (finding 1). Decision 11 leaves out the S2 pilot, which the plan requires before this review (finding 2, major). |
| 2. (d) J - V everywhere; consumers | no finding |
| 3. (f) trigger, placement, `all`, learned rule, text | Trigger, placement and `all` handling: no finding. Message accuracy: findings 4 and 5 (minor). Learned-rule scope: finding 6 (minor). |
| 4. (g) two clauses, mutation 2, pairing | no finding. The evidence renderers still describe the old rule (finding 3, major). |
| 5. witnesses and mutation controls | no finding; 6 of my own mutations each fail a test |
| 6. study modules, seeds, R, keys, dry import, design tests | modules: no finding; the S2 design test lacks the pilot numbers (finding 2) |
| 7. ruff, mypy, targeted tests, exactly 17 failures | no finding; the 17 are exact at `e011c63` (one extra failure in the shared working tree comes from the other agent's docs, note under finding 10) |

## Findings

### 1. (no finding, decision 4) The lost-replicate worst case of clause 1 is correct and stricter than the plan

Evidence: `tests/studies/evidence/property_failures.py` `paired_se_ratio_clause` fills lost
control SEs with the survivor max and lost positive SEs with the survivor min. Each bootstrap draw is
`mean(num)/mean(den)`, which rises with every numerator fill and falls with every denominator
fill. The completed frames keep their length, so the same seed draws the same index matrix, and
the percentile endpoint is monotone in the fills. One candidate is therefore exact. The plan's
"survivor mean" for the denominator follows the S9 pattern, which fits a convex spread but not a
linear mean, so the plan was wrong here and the implementation is right. Survivor extremes match
the S4 "SE at max" convention. Mutation M5 (positive fill at the mean) fails
`TestLostReplicates::test_the_candidate_fills_both_arms_toward_the_ceiling`.

### 2. major: the S2 pilot and its design-test pass probabilities are missing (decision 11)

Evidence: plan 5.2 requires a pilot of 400 draws per DR-TMLE cell, on stream `pilot`, before the
declaration. It must give the positive, clause 1 and clause 2 pass probabilities at R = 4,000,
each at least 0.90. Plan 4.4 requires the `clustered-few-cluster-tmle` design test to compute
and record both control clauses from the pilot rows, and plan 7 step 4 places the pilot before
the implementation review. `grep -n pilot tests/unit tests/studies/clustered_few_cluster*` finds
nothing, and `progress.md` decision 11 marks the pilot "out of scope". This is the riskiest gate
in the row. Re-summarizing the committed (old-code) rows under the new rule fails
`drtmle_crossfit__equal10__j10__iid_t_control` on clause 2: the positive SE-ratio upper endpoint
is 1.293 against a ceiling of 1.20 (scratch `diff_tmle.py`). The plan's estimate for the shipped
code, about 1.13, is a rough model. The design review cannot judge "pass probability" for these
six cells without the pilot.

Remediation: before the design review, run the pilot exactly as plan 5.2 states. Add a design
test that recomputes the three pass probabilities per DR-TMLE cell from the committed pilot rows,
or records them as constants with a tolerance. If a cell is below 0.90, stop and report, as the
plan says.

### 3. major: the evidence renderers still describe the old IID control and the min rule

Evidence:
- `tests/studies/evidence/descriptions.py:4912-4915`: the `iid_t_control` requirement reads "the
  SE-ratio upper endpoint falls below 0.80", which describes the old one-clause rule.
  `:4907-4909` gives the `t_reference` arm as "t with J - 2 degrees of freedom, or
  min(J - 2, J - V) for the fold-evaluated fit". Both feed the cell descriptions of
  `clustered-few-cluster-tmle` and `few-cluster-cross-fitted-ltmle` (`ARM_CELLS`, `:4955-4964`).
- `tests/studies/evidence/document.py:472-477`: for `few_cluster_reference` the "measured" text
  prints bias, coverage and the row's own SE-ratio interval. On a control row that is the IID SE
  over the empirical SD, which the verdict no longer reads. It does not print
  `paired_se_ratio_ci_upper` or `paired_positive_se_ratio_ci_upper`.
- `descriptions.py:2552-2558` keeps the entries for the removed `cluster_robust_fold_evaluated`
  and `iid_control_fold_evaluated` cells. They are harmless because no orphan check exists, but
  they are dead.

After regeneration the generated method-evidence and validation-grid blocks would state a gate
the verdict does not apply. They would also show a statistic that can read above 0.80 next to a
green control. The DR-TMLE j10 control is an example: its old IID/empirical upper endpoint is
about 0.82, while clause 1 reads 0.798. Plan section 6 does not list these two files, so stage B
would likely miss them. Neither module is in a study's hashed module list, so the fix needs no
regeneration.

Remediation: rewrite the `iid_t_control` requirement as the two clauses and the `t_reference`
text as "J - V for the fold-evaluated fit". In `document.py`, print the paired ratio interval and
the paired positive upper endpoint on control rows. Delete the two dead description entries. Do
all of this before the generated blocks are rendered.

### 4. minor: the refusal says the equal fold average "biases the estimate" unconditionally

Evidence: `src/cleverly/estimators/tmle.py:795`. Plan 2.2(1) shows that the first-order bias is
zero when the cluster effect is unrelated to the mass. In the exact case
$A_{vj} = \theta_j M_{vj}$ with $\theta$ independent of $M$, $E[A_v/M_v] = E\theta$ exactly. The
refusal is still the right decision, because the condition cannot be checked. But "biases the
estimate, and the bias is largest when ..." states as fact a claim that needs a condition
(CLAUDE.md: "A condition a claim needs stays, in plain words"). The wording is Eric's template,
so changing it needs his agreement.

Remediation: propose "can bias the estimate, most when bigger clusters have different outcomes".
That keeps the plain language and the condition. Ask Eric, and pin the agreed text in
`test_fold_evaluated_cluster_refusal.py`.

### 5. minor: weighted masses are printed on the package's mean-one normalisation

Evidence: `tmle.py:676-680` and the `WEIGHT` pin in `test_fold_evaluated_cluster_refusal.py`.
Row weights of 1 and 3 on clusters of 10 rows print as "from 5 to 15". The user's own cluster
totals are 10 and 30, and nothing in the message says the weights were rescaled. A data
scientist cannot check the numbers against their own data. Decision 1 records the choice but not
why it is acceptable.

Remediation: print the masses on the weights as the user passed them, or say "relative total
weight (the weights rescaled to average 1)".

### 6. minor: the learned-rule exemption also covers fixed-target components

Evidence: `tmle.py:729` exempts every estimand of a fit with `learned_rule=`. Plan 1.4 justifies
the exemption because the target "is defined by the 1/V aggregation". That holds for
`ey_learned_rule`, but not for `ey_known_regime` or the known-regime part of
`ate_learned_rule` (`interventions/learned.py:1876-1883`). Those are fixed targets with the same
random fold denominator at unequal sizes. They keep the experimental `unequal_clusters`
qualifier, so the package makes no silent claim, but the stated reason does not cover them.

Remediation: in stage B, add one sentence to the `fold_evaluated_cluster_refusal` docstring and
to cv-tmle.md saying that a learned-rule fit's known-regime value and contrast carry the ratio
term at unequal sizes and stay experimental. Alternatively, apply the refusal to those names when
`interventions=` is given. That choice belongs to the plan owner, and it moves no registered cell.

### 7. nit: stale "min(J - 2, J - V)" comments

Evidence: `tests/unit/test_learned_rule_compositions.py:504` and
`tests/studies/learned_rule_compositions_properties.py:98`. The second is a hashed study module.
The edit only touches a comment, changes no result, and equals J - V at J < 40. Either leave it,
or edit it and declare the edit in `provenance-revisions.md`, since S3 regenerates anyway.

### 8. nit: the T10 and T11 limits say the refusal is about "clusters of unequal size"

Evidence: `src/cleverly/_support_rows.py:528` and `:543`. The trigger is unequal denominator
mass. Unequal row counts with equal weight mass fit, and equal sizes with unequal treated counts
refuse `att`. Suggested text: "cv_evaluation=True refuses clusters whose size (or total weight,
or treated count for att) differs".

### 9. nit: the T10 shortfall text cites the normal-reference reading on a t30 fit

Evidence: `_support_rows.py:2397-2401`. It says "coverage 0.9182 to 0.9450", which was measured
under the normal reference, while the fit now reports $t_{30}$. The fit is labelled experimental
until regeneration, as decision 3 intends, but its user-facing reason quotes numbers for a
different interval. Add "under the normal reference it had before Fix-4", as
`FLAGGED_EXPERIMENTAL["F28"]` already does, or accept it as transitional.

### 10. nit: small text points, and one note

- The Q10 hint reads "Or leave out att: estimands=(...)" even when `atc` also triggers. The tuple
  it gives is right. Saying "leave out att and atc" would avoid a second refusal for the user.
- Note, not a finding of this row: in the shared working tree,
  `test_method_evidence.py::TestTheMethodEvidenceGrid::test_the_limitations_cell_counts_what_the_page_declares[clustered-unequal-cvtmle]`
  also fails ("row claims 5 declared limits; its page declares 6"). The other agent's uncommitted
  edit to `clustered-unequal-cv-tmle.md` causes it, and it passes at `e011c63`. Stage B must
  reconcile the grid row.

## What was verified, with commands

- `ruff format --check .`: 2162 files already formatted. `ruff check .`: all checks passed.
  `mypy`: no issues in 231 source files.
- At `e011c63`, `test_method_evidence.py -k "clustered-unequal or few-cluster"`: 12 failed, 173
  passed, 28 skipped. The 12 are exactly the ones `progress.md` lists.
  `test_red_cell_ledger.py`, `test_support_dispositions.py` and seven other files: 5 failed
  (exactly the listed 4 plus 1), 448 passed. Total 17, as listed.
- Every other test file that fits `cv_evaluation=True` with clusters (48 files, three batches),
  plus `test_documentation_api`, `test_property_failures`, `test_evidence_property_helpers`,
  `test_study_provenance` and the `support_cases` users: 1951 + 1438 + 1394 passed, 0 failed.
  The new and changed design and control files: 91 passed.
- Rule and verdict agreement for the new clauses: re-summarizing the committed
  `few-cluster-cross-fitted-ltmle` rows under the new rule gives an empty
  `_differential(study, summary, rows)`. Paired ratios are 0.62 to 0.65, positive upper endpoints
  at most 1.04, and no verdict changes. The same check on `clustered-few-cluster-tmle`, without
  its 12 removed cells, also gives an empty differential. There, DR-TMLE equal j10 fails clause 2
  at 1.293 on the old-code rows (finding 2).
- Dry import of the five regenerate modules (`ltmle_few_cluster`, `clustered_unequal_cvtmle`,
  `few_cluster_crossfit_ltmle`, `learned_rule_compositions`, `learned_rule_stacked`): all import.
  A two-replicate smoke of `generate_property_rows` plus `summarize_properties` ran for the
  three regenerated property modules: 78, 12 and 12 cells. In each, the published cells equal the
  declared cells, and the new `paired_*` columns are present.
- Mutations, each made in the scratch export only and restored by sha256 against
  `git show e011c63:<path>`:
  - M1: drop clause 2 from the verdict. `test_an_inflated_cluster_se_fails_clause_two` fails.
  - M2: drop the retarget refusal. `test_retarget_refuses_new_weights_and_a_new_estimand` fails.
  - M3: no `all` drop. `test_all_drops_att_and_atc` fails.
  - M4: make `atc` read the treated arm. `test_unequal_control_counts_refuse_atc` fails.
  - M5: fill the positive arm at its mean. The lost-replicate test fails.
  - M6: restore the old `min(J - 2, J - V)` reference. Eleven tests fail across the 40- and
    200-cluster witnesses, the band, contrast, support and omitted-variable tests, and the refusal
    file's equal-size witness.
- (d) reach: `with_fold_evaluated` is called only from the headline stamp (`tmle.py:5268`) and
  from `CVTargeting.stamped` (`base.py:399`). A name dropped from the fold average falls out of
  both, so no stacked, in-sample or stratum estimate changes reference.
- (f) reach: the refusal runs in `_preflight_fit_configuration`, after `_reference_arm` and
  before any learner (the NeverFit pin), and again in `_retarget_detailed`. The method layer maps
  `fold_evaluation` to `cv_evaluation` (`methods.py:1323`). The cluster bootstrap resamples whole
  clusters, renormalises the weights globally and relabels each occurrence, and the data-subset
  refutation draws whole clusters. So an admitted fit's internal refits do not newly trip the
  refusal. `CTMLE`, `DRTMLE` and `AdaptiveIPTW` refuse `cv_evaluation=True` on their own.
