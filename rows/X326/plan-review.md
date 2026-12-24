# X326 plan review, rev 1

**Verdict: amend then implement.** Read at plans `1f943de3`, code at cleverly-tmle `856bc1a3`, 2026-12-24.

Counts: 0 blockers, 7 majors, 8 minors, 0 nits.

The repaired limit is algebraically right and is a large improvement. The rows key the right axes. The majors are about rare
outcomes, one harness that Part A breaks, and four gaps in how the study decides.

Commands below ran in `/home/user/x321wt` as `PYTHONPATH=src:.:/tmp/x326rev python /tmp/x326rev/<script>`, one process each. The
scripts are kept in `/tmp/x326rev` on the review machine.

## Verified claims

| plan claim | verdict |
| --- | --- |
| 0.1: plain limits ask the registry nothing unless the width faults | true. `ovb:1796`, `interp:4333` |
| 0.2: the shipped rule reads the logit at the moved end, and jumps past the edge | true. `_limits.py:43-47`, `ovb:3932`. `repro.py` reproduces .436 at cf .45 and 1.002 at .50 |
| 0.3: .874 / .911 shipped, .939 / .968 normal, .940 / .972 repaired | matches `pilot.csv` (10 folds, p = 5) |
| 0.4: `ate`, `att`, `atc` and continuous outcomes unaffected | true. No `omitted_variable_bounds` route sets `range_interval` (only `survival/` and a `two_phase.py` copy), so a declared outcome range is no hidden caller |
| 0.6: in-sample continuous is always experimental | true in the pilot and in my fit (`s1.py`) |
| 0.9: the plug-in estimator is on no scope axis | true. `point_settings` and `FitConfiguration` never name it |
| section 2, sign of c and r | right for both ends. Lower: c = +S cov, upper: c = -S cov, so d = z se(psi) gives z^2 se(phi_s)^2 |
| "equal to Theorem 4 up to O(1/n)" | true. The root is a norm, so its error is at most that of d. n x difference = -5.8, -6.5, -6.8 at n = 500, 5,000, 50,000 (`lim.py`) |
| "the estimate's own limit at s = 0" | true. Difference from `ci` is 0.0 at both ends (`patch.py`) |
| "continuous in s" | true |
| monotone in strength and level | no failure in 240 fits, n = 200 and 500, means from about .05 to .95, strengths 0 to 1.5, levels .55 to .999 (`patch.py`) |
| 3.8: `limit_causes` returns one row | true, given rows disjoint on outcome or folds (`interp:4196-4260`) |
| 3.9: the cap by the estimate | works with `rule.split("+")` (`interp:4257`) |
| plug-in row: strength .707, n = 1,000, continuous, 5 folds, .975 | true (`omitted_variable_bound_plugin.py`, `CF_Y = CF_D = .5`). `ate`, `att`, `atc` only. Lowest one-sided .975 coverage of its 12 cells is .9751 (`plug.py`) |
| section 5 sizes: 190 cells, .38 / .74 / .13 | reproduced with `size.py` |
| `moved_logit_control` .890 and .887 | matches `pilot.csv`, p = 10. Power at 20,000 draws is near 1 |
| sixteen tutorials | true |
| linear remainder: the form does not arise | agreed. No reduced regression is fitted on an estimated index. The nu^2 remainder is a square |
| locators of Lemma 3, Theorem 4 (arXiv v6) and Tang section 2.1 display (1) | agree with `plan-n2.md` section 0 and `docs/references.md:2619` |

## Major findings

**1. The repair covers less than the shipped and the normal limit for a rare outcome, at a moderate strength.** Section 5 says that the
repair "moves the limit away from the end wherever the old one undercovers". That is false when the mean is rare. There the
estimate and the bias term are strongly correlated (r about .68), and the logit distance d_L is short. MOVER pairs it with a
symmetric interval for a skewed bias term.
Lower limit of `ey1`, in sample, one covariate, 1,412 draws, `ey1` = .020, n = 1,000 (`sim2.py -4 1000 55`):

| multiplier | shipped .95 | normal .95 | repaired .95 | repaired .975 |
| --- | ---: | ---: | ---: | ---: |
| .1054 | .660 | .977 | .913 | .953 |
| .2739 | .914 | .912 | **.899** | .924 |
| .4629 | .921 | .921 | .933 | .955 |

At .2739 the normal limit covers and the repaired one misses in 20 draws, and the reverse happens in 1. With `ey1` = .053 and
n = 2,000 (1,039 draws) the repaired .95 limit covers .936 against .957 shipped, 20 draws against 0. 99% of the first set and all of
the second read `supported`.
The plan's law has means near .4 to .6, so its study cannot see this. The same runs show that the defect is worse than the plan
says: .66 at cf_y = cf_d = .10.
*Fix.* State the result in section 2 and in the docs. Add a rare-mean fit to the pilot, both ends, strengths .1054 and .2739. Compare
the repair with at least one variant that gives the bias term its own asymmetric interval (sigma nu on the log scale). Choose on that
pilot, before Part A merges. Drop the false sentence of section 5, and judge the moved studies by the probe (finding 6).

**2. Part A breaks the harness of `ovb-limit-coverage`, which the plan does not list.** `end_standard_errors`
(`tests/studies/ovb_limit_coverage.py:325-376`) rebuilds each limit with `interval_reference` at the moved end, and raises when it
differs from the reported one. With the repair patched in, a binary `ey1` fit raises: "the lower limit read at the rebuilt standard
error is 0.19604..., not the reported 0.19495..." (`patch.py`). Cells O1 `ey1`, O3 `coin` and O5 `plus1` take that path, so the study can
no longer run or replay. Section 3 item 4 names three harnesses and not this one. Section 5 says that "nothing in it moves".
*Fix.* Add it to item 4 and to the harness-equality test. Classify the study as *stands*: its gated statistic, end plus or minus
1.96 SE, does not move, but its harness does.

**3. The adaptive arm breaks the nuisance standard.** Points 2 and 3 of the standard say that a learner's measured behavior never sets a
gate. `guide/studies.md`, "Nuisances in estimator studies", asks for a learner that reaches the rate on the study's law, with its
nuisance error reported. The plan sets the .105 cap from one spline learner, gates its 40 cells, and lets a red one remove a level. It
never states a rate or a nuisance error. So a red cell cannot be told apart from a learner miss. The pilot suggests that the
learner matters: at multiplier .0305, where the bound term is small, the bias already reaches .11 SE (`pilot.csv`, gaussian).
*Fix.* Report ||alpha_hat - alpha||, ||Q_hat - Q|| and their product times sqrt(n), in the pilot and the study, at two sample sizes. Show
that the declared learner is in the rate regime, or declare one that is. Then say that the cap describes the estimator's second-order
term at that error. A red adaptive cell removes a level only when the nuisance error is inside the declared regime.

**4. The fallback cuts the claim before it buys draws.** After 24,000 draws the plan halves the covariates, and then cuts the strength. The
guide says to reach the target with more replications, and the project's rule forbids trading quality for study time. The
plan's own inputs show that draws are enough (`draws.py`, adaptive cells, sum of misses):

| draws | 20,000 | 24,000 | 40,000 | 60,000 | 80,000 |
| --- | ---: | ---: | ---: | ---: | ---: |
| joint pass | .125 | .309 | .723 | .918 | .978 |

Only the two adaptive fits need them. 40,000 more draws of both cost about 67 CPU-hours at 3 s each.
*Fix.* Let each fit have its own size, and raise the adaptive one to at least 60,000 before any claim is cut. Cut the claim only when the
new pilot predicts a true coverage below the band's floor. The rest of the fallback is honest: it uses pilot draws only.

**5. The containment check that the plan relies on cannot read these rows.** `check_scope_containment` asks for a passing "size" cell and a
passing "power" cell (`interp:4761-4765`). Coverage studies have neither. `test_sensitivity_limit_coverage_registry.py:329` says so. So
"refuses a cap above its cells' largest value" (section 3 item 5) and the plug-in row's shrink rule (section 5) would never run, or
would fail for the wrong reason.
*Fix.* Write the containment test for the coverage rows directly, as `_wider_than_its_cell` does: every categorical axis, both covariate
caps, `n_min`, the event floor, the strength and the levels, against the recorded configurations. Add one mutation for each cap.

**6. The reruns and probes have no decision rule.** (a) The plan redeclares any red `.95` range-logit cell of study D on fresh seeds. It does
not ask why the cell was red. A cell that is red for another reason then gets a second chance. `guide/studies.md`, "Red cells", allows
a rerun only when the diagnosis points at a code defect. (b) The 200-draw probe reports "the largest move in coverage", and nothing
says which move matters. By finding 1 a move can be inward.
*Fix.* (a) Redeclare only when the paired draws show that the old rule misses and the repaired one covers, by enough to explain the red.
Otherwise study D's declared reading stands. (b) Add the paired move to the committed coverage of each range-logit cell. Rerun the
study when the projected 99% interval at its declared size leaves the band. The conclusion that both studies stand is
reasonable as a default, but it depends on this probe.

**7. The event floor has no value and no rule.** Section 1 says only "a floor on events for a binary outcome". It is the one axis that keeps
the rare fits of finding 1 out of a row, because their estimates read `supported`.
*Fix.* Declare the rule now, as the SG and learned-rule rows do: a number between the minimum and the 5th percentile of the smallest
arm event count over the row's cells. Test one step below it, with the axis dropped as the mutation.

## Minor findings

**8. Several splits: the clip at -1 can shorten the limit.** The median rule obeys no triangle inequality, so c can pass its bound. In 20,000
random five-split examples 1.4% were clipped, and the worst repaired half-width was .76 of the median rule's (`lim.py`). These are
artificial draws, not fits. The declared test, "each limit lies outside its end", would not see it. *Fix.* Clip r at +1 only, floor the
radicand at 0, and test that the half-width at d = z se(psi) is at least the median rule's.

**9. r is 0/0 at s = 0,** where the robustness solver starts (`signed_gap(0.0)`), and also when the bias curve is zero. *Fix.* Define the
term 2 r d q as 0 when q = 0, and test it.

**10. The stopping margin goes in under the root.** A margin is an allowance for bias and should add linearly, as it does now. Under the root,
a margin of .1 se(psi) at r = .68 adds .43 of itself at q/d = 1, and -.22 at q/d = 2 (`lim.py`), so it can shorten the limit. In eight real
fits with a declared rule the margin was 0 to rounding, so the effect is small. *Fix.* Read d without the margin, and add d(margin) - d(0)
outside the root. The limit at s = 0 is unchanged.

**11. The in-sample row has no cell above n = 2,000.** The "large" fit is cross-fitted, and its red reading changes only the cross-fitted rows.
The in-sample row still claims every n under the cap on p^2/n. The theory makes n = 2,000 the worst case. *Fix.* Add one in-sample binary
fit at n = 8,000, p = 20, or set `n_max`. Say what a red one does.

**12. Test list.** Missing: `test_sensitivity_limit_causes.py:340-348`, which pins every `ovb_limit` row to {.975};
`test_verdict_setting_homes.py`, which needs a home for each setting of the new rows; and the design tests that call
`end_standard_errors`. Listed but not about a range logit: `test_omitted_variable_repeats.py:105` reads an `ate`, and
`test_few_cluster_reference.py:741` reads a clustered `ate`.

**13. Docs list.** `reading-output.md` shows no bound and only links to the sensitivity page, so it needs no edit. Missing:
`validation-methods.md:2055` ("Every `ovb_limit` row covers one-sided 97.5% limits only"), `:2086` ("The plug-in estimator reports no
confidence limits", already false and in conflict with the plug-in row), `:3607` and `:5615`, and `sensitivity.md:441-445`, which says that the
studies checked 97.5% only.

**14. Plug-in figures.** Section 0 gives .933 to .960 and .963 to .979 for the plug-in study. Over its 48 bound cells I get .931 to .955 and
.961 to .979 (`plug.py`, non-failed draws). *Fix.* Recompute, and state the cells and the treatment of refusals.

**15. The rows leave some options to the estimate's label.** A fit with `treatment_covariates=` matches a row on every axis (`mismatches` is
empty) and is descriptive only because its estimate reads experimental. That works today. *Fix.* Add this fit to the tests of the cap, so
that a later support row cannot license it silently.

## The checks

1. **Code claims.** See the table, and findings 2, 5, 12 and 13.
2. **Theory.** The estimand, the curve, the limit and the linear-remainder verdict pass. The finite-sample gap is finding 1.
3. **Sources.** No finding.
4. **Scope.** Standard steps only. Finding 4 is the one trade of quality for time.
5. **Tests.** Findings 5, 7, 8, 9 and 10. The other witnesses have controls that can fail.
6. **Studies.** Findings 3, 4, 6, 7 and 11. The controls are powered. The .90 target is not met yet, and the plan says so.
7. **Plots and assessment.** No finding. All three callers of `_limit_reading` (`ovb:3715`, `:3716`, `:5035`) are covered.
8. **Docs.** Finding 13.
9. **Open questions.** Below.
10. **Nuisances.** Finding 3. No row reads a learner's class beyond the Donsker marker.
11. **The repaired limit.** Findings 1, 8, 9 and 10. The clamp of a learned rule after the limit is right. At n = 200 and a mean of .5 the
    repair covers .945 to .970 at .95, where the shipped rule falls to .770 at .7071.
12. **Callers.** `bound_limits` has two, `ovb:3932` and `marginal.py:1637`. Leaving `marginal.py` alone is right: its end is a mean inside the
    range. Leaving the `ate` multiples alone is right too: at `ey1` = .020, n = 1,000 (608 draws) they cover .914 to .942 at the upper end,
    against .888 to .911 for a normal limit.
13. **Rows.** I ran `mismatches` on fits against a scope built from section 1 (`s1.py`). Named and kept out: `cv_evaluation`, fold targeting,
    calibration off, one-step targeting, a looser `tol`, linear fluctuation, weights, ids, `outcome_by_arm`, `repeats`. Matching, and
    harmless: `n_bootstrap`, `iterate`, `learner_folds`, and `estimands=("ate",)`, which gives the same limits. `treatment_covariates` is
    finding 15. `CTMLE`, `DRTMLE`, `RieszTMLE`, `LTMLE` and survival fits have another class name, so the method axis excludes them. I read
    that in `method_axis` and did not fit them. A policy target has a feature, so it never reads `plain`. Stratified folds and an
    undeclared `q_bounds` with cross-fitting refuse at the fit.
14. **Caps.** p^2/n is right and needed for parametric nuisances. It cannot bound an adaptive learner's error, so it is not enough alone
    (finding 3). The cap by the label is right. Each red reading leaves a true row except in finding 11.
15. **Fallback.** Honest, because the pilot shares no draw with the study. Its order is wrong (finding 4).
16. **Moved studies.** Findings 2 and 6.

## Open questions

| question | answer |
| --- | --- |
| Print a note on plain fits outside the rows? | Yes |
| License an in-sample continuous fit? | No, for the plan's reason |
| Known mechanism or other fold counts? | Not now. Each needs cells |
| Cap other rows on p^2/n? | Not in this row. Record it, with the values, for the coordinator |

## Remediation (rev 2, 2026-12-24)

Every finding is adopted.

| finding | what changed | where |
| --- | --- | --- |
| 1 | five rules compared on four laws, down to 6 events in an arm; the bias term gets its interval on the log scale; the result on rare means is stated, and goes in the docs; the false sentence is gone | sections 0, 2, 5; `evidence/variants.py`, `variants.csv` |
| 2 | the harness and its test are listed; the study stands, with a replay | sections 3 (item 4), 4, 5 |
| 3 | the cap returns to .274 and rests on the parametric arm alone; the adaptive arm has 3 covariates and a steadier learner, reports its nuisance errors at two sample sizes, and removes a level only when those errors are inside the pilot's | sections 0, 1, 5 |
| 4 | each fit has its own size, up to 100,000 draws; a claim is cut only when the pilot puts the true coverage outside the band | section 5 |
| 5 | containment is a test of its own, one mutation an axis, the plug-in row included | sections 3 (item 5), 4 |
| 6 | a paired probe of 1,000 draws a cell with a stated threshold; a red cell of study D is declared again only when the paired gain explains it | section 5 |
| 7 | the rule for the event floor, its likely value and its test | sections 1, 4 |
| 8 | clipped at +1 only; tested against the median rule | sections 3, 4 |
| 9 | the term is 0 at zero strength; tested | sections 2, 4 |
| 10 | the margin is added outside the root; tested | sections 2, 4 |
| 11 | a large in-sample binary fit, with its reading when red | section 5 |
| 12, 13 | both lists corrected | sections 4, 6 |
| 14 | figures recomputed, with the treatment of refused draws | section 0 |
| 15 | a fit with `treatment_covariates=` is in the test of the cap | sections 1, 4 |
