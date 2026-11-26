# Review of X122 plan (d), rev 1: ranking candidate exposures

**Verdict: amend then implement.**

Counts: 0 blockers, 4 major, 10 minor.

Reviewed against cleverly-tmle `f1b5596c` (0.2.8) with `.venv/bin/python`. Every check ran in the
session scratch directory (`/tmp/claude-0/-home-user/e747598d-0409-5ceb-ae68-9ab87ad7c70a/scratchpad/`,
"scratch" below), one process at a time. Note: the worktree already holds an uncommitted
`src/cleverly/datasets/discharge_practices.py`, `tests/unit/test_datasets_discharge_practices.py`
and an edited `datasets/__init__.py` (`git status`). Implementation started before this review.
Finding 7 and finding 8 read that code because it is the plan's section 4 in concrete form.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `adjusted[navigation]` = E over the observed (W, A_-nav) of Q(1,.) - Q(0,.) = 0.01650 | **true**. Generic enumeration (conditioning on the full joint, no structural shortcut) gives 0.016500 at 40 and 60 nodes (`quad.py`) |
| that parameter is "a controlled direct effect averaged over the observed booking law" and is identified | **true** for this law: with no U, Y(a1,a2) is independent of (A1,A2) given W, so E[Y(1,A2) - Y(0,A2)] = E_{W,A2}[Q(1,A2,W) - Q(0,A2,W)]. On real data it also needs no unmeasured cause of booking and outcome (finding 1) |
| total effect formula, 0.0506 | **true**. 0.050590 by enumeration, and the same value for the fit that adjusts for W only (`quad.py`) |
| identity: for the four other candidates the default parameter equals the W + navigation fit's parameter | **true**. Difference below 2e-17 for all four (`quad.py`). Follow-up is the only case where it is not trivial: its W-only parameter is 0.103720 against 0.098388 |
| follow-up 0.0984, review 0.0493, teach-back 0, home health 0 | **true**. 0.098388, 0.049326, 0, 0 |
| navigation's mechanism given its child is not main-terms logistic, but only slightly | **true**. The best main-terms logit approximation has max abs error 0.0098 and rmse 0.00038 (`overlap.py`) |
| the outcome model is correctly specified, so the TMLE is consistent either way | **true for the default fit only**. In the chain fit the outcome regressions average over booking and review, so they are not main-terms logistic (max error 0.0125 and 0.0136). That fit is consistent through its correct treatment models (finding 5) |
| home-health referral has the thinnest overlap | **true**. True propensity 0.1% quantile 0.0131, 3.6% of patients outside [0.05, 0.95], E[1/(g(1-g))] 7.51, the largest of the six mechanisms (`overlap.py`) |
| seed-0 default ranking (follow-up 0.0946, ..., navigation 0.0172 (-0.013, 0.047)) | **true for the prototype `law.py` draw, false for the module's draw** (finding 3) |
| naive differences: navigation -0.007, home health -0.111, follow-up 0.061 | **false on both draws**. `law.py` seed 0 gives -0.0146, -0.0969, 0.0637. The module's seed 0 gives -0.0282, -0.1328, 0.0366 |
| `to_frame()` has no `support` column; summary notes [1] to [3] as described | **true** (`s0.py` output) |
| `variable_importance` takes no `StudyProtocol` | **true** (`src/cleverly/variable_importance.py:608-622`) |
| `adjust_for_other_candidates=False, covariates=W+[navigation]` leaves navigation out of its own adjustment set | **true**. `variable_importance.py:578-580`. The printed `adjustment_set` for navigation is W only |
| BH controls the expected share of false leads, not the chance of any false lead | **true**, given the condition in finding 4 |

Commands and outputs:

```
$ python quad.py 40      # generic enumeration over the joint law, product Gauss-Hermite
nav       default 0.016500  W+nav-fit 0.050590  W-only 0.050590  diff -3.4e-02
followup  default 0.098388  W+nav-fit 0.098388  W-only 0.103720  diff +1.4e-17
review    default 0.049326  W+nav-fit 0.049326  W-only 0.049326  diff +6.9e-18
teach     default -0.000000 W+nav-fit 0.000000  W-only -0.000000 diff -1.4e-18
home      default -0.000000 W+nav-fit 0.000000  W-only 0.000000  diff -1.8e-18
$ python quad.py 60      # nav 0.016500 / 0.050590, followup 0.098388: converged

$ python overlap.py      # 2,000,000 Monte Carlo rows, true propensities
nav|W,A2   q.001 0.0437 q.999 0.9252 share<0.05 0.0020 E[1/(g(1-g))] 5.77
home|W     q.001 0.0131 q.999 0.9112 share<0.05 0.0356 E[1/(g(1-g))] 7.51
nav|W,A2 best main-terms logit approx: max|dp| 0.0098 rmse 0.00038

$ python qmis.py         # the chain fit's true outcome regressions against main-terms logit
nav|W (chain fit) max|dp| 0.0125 rmse 0.00115
followup|W,A1 (chain fit) max|dp| 0.0136 rmse 0.00046

$ python s0m.py          # make_discharge_practices(4000, seed=0), the plan's estimator
default: followup 0.0892 (0.0615, 0.1168); review 0.0439; navigation 0.0297 (0.0003, 0.0588) p 0.0477 adj 0.0794;
         teach_back -0.0046 adj 0.7214; home_health -0.0065 adj 0.7214
chain:   navigation 0.0590 (0.0321, 0.0858); followup 0.0893
naive:   navigation -0.0282, followup 0.0366, review 0.0018, teach_back 0.0113, home_health -0.1328

$ python sweep.py 120    # law.py draws, seeds 1000-1119, the page's estimator, 83 s
coverage default vs adjusted truth: nav 0.967, followup 0.958, review 0.933, teach 0.942, home 0.958
chain nav covers total 0.975   default nav CI excludes total 0.625
>=1 null raw p<.05 0.10   >=1 null adj p<.05 0.05   mean FDP 0.016

$ pytest -q tests/unit/test_datasets_discharge_practices.py    # 27 passed in 5.65s
```

## Findings

### 1. Major: the default navigation row needs a condition the plan does not list

**Evidence.** The default fit for navigation adjusts for its child, booking. For E_{W,A2}[Q(1,A2,W) -
Q(0,A2,W)] to mean "change navigation while each patient's booking stays as it was", Y(a1, a2)
must be independent of A2 given (A1, W). That is the assumption of no unmeasured common cause of
booking and staying home. The simulated law has no U, so the truth is right. The plan's
"Set up the analysis" list gives each row only "no unmeasured cause of that practice and the
outcome". On real data, an unmeasured cause of booking and readmission (frailty, say) makes the
default navigation row biased through the collider path navigation -> booking <- U -> outcome. The
estimate then does more than drop the booked-visit part of the effect. The index row has the same
gap ("holding the other candidates fixed removes the part of an effect that runs through another
candidate").

**Remediation.** In `identify`, give navigation's default row the extra condition in plain words:
"no unrecorded factor that drives both whether a visit is booked and whether the patient stays
home", marked "this needs judgment". In the chain reading, say that holding a later practice fixed
leaves out the part of the effect that runs through it, and can also add bias when something
unrecorded drives that practice and the outcome. In the index "mistake" cell, add "when one
candidate causes another".

### 2. Major: the probe measures only multiplicity, yet the page narrates relations that need rates

**Evidence.** The notebook rules (`docs/development/example-notebooks.md`, "Rules for markdown
cells") require a relation that holds on fewer than 90% of swept draws to be qualified, and require
a 60-draw sweep before a miss is called sampling variation. The 120-draw sweep above shows that
the default navigation interval excludes the total on only 62.5% of draws. The callback's planned
"navigation's default interval excludes its total truth or not" is therefore a draw-specific
relation the reading must qualify. The plan's probe records only the multiplicity rates.

**Remediation.** Have `sweep.py` record every rate the page reads, with at least 200 draws (at
about 0.7 s for both fits, 500 draws take about 6 minutes) and a Monte Carlo standard error or a
Wilson interval for each rate:

- coverage of each default row of its `adjusted` truth;
- coverage of the chain navigation row of the total;
- the share of draws on which the default navigation interval excludes the total;
- the share on which follow-up's two estimates differ by less than one SE;
- the share on which both null rows have adjusted p > 0.05;
- the share on which each naive difference lies outside the truth's interval, or has the wrong sign;
- the multiplicity quantities in finding 4.

Use seeds disjoint from the page seed, and the page's exact estimator settings. Put every quoted
rate in `UNPRINTED_DECIMALS` with the probe as the source, and assert it against the log in `check`.

### 3. Major: the plan's seed-0 numbers come from the prototype draw, not the module's draw

**Evidence.** `law.py` draws the covariates as `normal(size=(3, n))`. The module draws them as
`normal(size=(n, 3))` (`discharge_practices.py`, `make_discharge_practices`). So the plan's seed-0
numbers do not describe `make_discharge_practices(4000, seed=0)`. On the module's draw (`s0m.py`):

- The default navigation interval is (0.0003, 0.0588). It covers the total 0.0506, where the plan
  expects it to exclude 0.0506.
- Navigation's raw p-value is 0.0477 and its adjusted p-value is 0.0794.
- Home health is -0.0065 and teach-back is -0.0046.
- The naive differences are navigation -0.028, follow-up 0.037, review 0.002 and home health -0.133.

The plan's naive numbers match neither draw.

**Remediation.** Redo section 2's prototype paragraph on the module's draw. Write the At a glance
caveat and the chain reading so that they rest on the two printed truths (0.0165 against 0.0506)
and the chain fit's interval, not on the default interval "missing" the total. On this draw the
callback relation becomes "covers". Keep seed 0, which was fixed before writing. Navigation's raw
p < 0.05 with adjusted p > 0.05 is a useful witness for the multiplicity lesson; print it there.

### 4. Major: the protocol step is omitted while the outline names `plots` as "the one exception"

**Evidence.** `docs/development/example-notebooks.md`, "The page outline", requires
`protocol, identify` under "Set up the analysis" and says "`plots` is the one exception to the
outline". No test gates a `protocol` cell (grep of `tests/unit/test_documentation_runtime.py`,
`tests/notebooks.py`, `tests/documents.py`), so the omission would pass CI while breaking a written
rule.

**Remediation.** Keep the plan's choice, since a protocol that no result carries would mislead.
Add a sentence to that paragraph of `example-notebooks.md` in the same PR: "`ranking-exposures` has
no `protocol` cell because `variable_importance` records no study description (X123)". Add that
file to section 7. The `identify` cell's one-sentence limit stays.

### 5. Minor: the "outcome model matches the law" reading holds only for the default fit

**Evidence.** `qmis.py`: the chain fit's true regressions E[Y | nav, W] and E[Y | booking, nav, W]
average logistic curves over booking and review, so main-terms logistic is off by up to 0.0125 and
0.0136 in probability. The chain fit's treatment models (navigation given W, booking given nav and W,
review given W) are correct, so its TMLE is consistent through them.

**Remediation.** Scope the sentence to the default fit. In the chain reading, or in a Details
dropdown, say that the second fit's outcome model is slightly off and that its correct treatment
models keep the estimate right in this simulation.

### 6. Minor: the multiplicity lesson needs its condition, its limits, and a probe with stated precision

**Evidence.** BH controls FDR at q·m0/m under independence (Benjamini and Hochberg, 1995) or PRDS
(Benjamini and Yekutieli, 2001). Two-sided p-values from correlated normal statistics are not PRDS
in general, and summary note [2] says the fits do not guarantee the condition. BH does not
control:

- the chance of any false lead (FWER), except under the global null;
- the false-positive rate of an individual row;
- the share of false leads in this one table, since FDR is an expectation over repeated studies.

In the 120-draw sweep, the share with at least one null row at raw p < 0.05 is 0.10 (the
independent-test value is 1 - 0.95^2 = 0.0975). At adjusted p < 0.05 it is 0.05, and the mean FDP
is 0.016. The bound at q = 0.05 is 0.05·2/5 = 0.02. At 200 draws the Monte Carlo SE of the mean FDP
is about 0.005, so the probe cannot tell 0.016 from 0.02.

**Remediation.** Define a false lead as a rejection of a row whose true parameter in that fit is
exactly 0, which in the default fit means teach-back and home health. Navigation's default
parameter (0.0165) is not null. The probe should record:

- P(V >= 1) raw and adjusted;
- the mean FDP with its SE;
- the bound q·m0/m.

The reading quotes these numbers as an illustration on this law, says no registered study checks
the claim (X125), and states BH's condition in plain words. Do not write "the probe confirms FDR
control".

### 7. Minor: the plan's mutation controls duplicate each other, and the identity test has no witness

**Evidence.** Plan section 4 lists "booking law ignoring navigation" and "booking held at its
marginal law" as two controls. They are the same truth, and both equal `adjusted[nav]`. The
implemented test already uses a different second control: `total[nav]` fails the adjusted check.
`test_the_other_practices_need_not_adjust_for_one_another` has no control showing it can fail. The
Monte Carlo checks reuse `law.CHANCES` and `law.outcome_probability`, so they check the enumeration
code, not the structural coefficients. The coefficients of the no-effect practices' mechanisms are
guarded by nothing: `share[c]` is compared only with a draw from the same functions. The
residual-association test cannot fail for the real generator, because the generator calls
`outcome_probability` itself.

**Remediation.**

- Fix the plan text to name the two distinct controls.
- Add a witness: the follow-up parameter with W-only adjustment (0.103720) differs from
  `adjusted[followup]` (0.098388) by more than 0.005, so the identity check is not vacuous.
- Pin `share[c]` and `stayed_home_rate` to 4 decimals, so that a changed mechanism coefficient
  fails.
- Keep or drop the residual test, but say in its docstring what it can and cannot catch.

### 8. Minor: the module's names and docstrings differ from the plan

**Evidence.**

- The plan says the module returns the other four once as `ate[c]`. The code returns `adjusted[c]`,
  `total[c]` and `share[c]` for all five, plus `stayed_home_rate`, and exports `PRACTICES` from
  `cleverly.datasets`.
- The `total[c]` docstring says "what a fit estimates that adjusts for the covariates alone, or for
  the covariates and the navigation offer when c is another practice". Read the first way for
  follow-up, that is false: the W-only value is 0.1037 against 0.0984.
- The promised true-propensity range at the 0.1% and 99.9% quantiles is absent.

**Remediation.**

- Update plan section 2 to the shipped keys.
- Reword the docstring so that each clause names its practice.
- Add the propensity range. For home health it is 0.0131 to 0.9112 (`overlap.py` quantiles of the
  true propensity).
- List `PRACTICES` in `docs/api/datasets.md`, and say whether the generator joins `GENERATORS`.

### 9. Minor: the sensitivity step leaves `omitted_confounding()` conditional and skips the fit the conclusion uses

**Evidence.** The sensitivity table row for point-treatment TMLE requires `robustness_value()`,
`benchmark()` and `omitted_confounding()`. The plan runs the last one only "if the benchmark output
supplies" strengths. The manager answer for navigation uses the chain fit, and the plan bounds
nothing on that fit.

**Remediation.** Always run `omitted_confounding()` with explicit `cf_y` and `cf_d` read from the
benchmark. Add `robustness_value()` on the chain fit's navigation row. It is not a refit, so it
costs nothing in the slow tier.

### 10. Minor: `assess()` prints an unavailable row

**Evidence.** The outline's refusal table says: "a step that prints a capability list with
unavailable rows: print only the rows that run". `simulated_confounding` is not run in
`ranking.assess()`.

**Remediation.** Print the rows that ran and the attention list. Write the
`simulated_confounding` limit as one sentence in the reading.

### 11. Minor: docs list gaps

**Evidence.** `tests/docs_map.py:570-575`: the "variable importance" area's `see=` does not name
the notebook. Section 7 also omits `example-notebooks.md` (finding 4). The grep found only one
count, the "Twenty-one ... twenty-second" pair in `docs/examples/index.md:7-8`, which the plan
covers. README lists a subset of the examples and needs no change.

**Remediation.**

- Add `EX + "ranking-exposures.ipynb"` to that area's `see=`.
- Add `example-notebooks.md` to section 7.
- Expect `tests.docs_impact` to list `validation-methods.md#variable-importance`. That page needs
  no change, so waive it with that reason.

### 12. Minor: the main-path word budget is at risk

**Evidence.** The main path has ten landmarks, including an extra one, within 2,000 words.

**Remediation.** Measure the budget with `scripts/render_for_reader_review.py` after the first
readings. Move the sensitivity section under Go deeper only on the outline's condition: `interpret`
says what it found and which conditions no check covers.

### 13. Minor: method-evidence links

**Evidence.** Summary note [1] says the intervals come from log-odds intervals. The page also runs
refutations and the omitted-variable bound.

**Remediation.** Consider linking `asymmetric-wald-intervals.md`, `refuter-calibration-point.md`
and `omitted-variable-bound-standard-error.md`, besides the point-treatment CV-TMLE study, when
resolving the table.

### 14. Minor: the refit timing was measured on 4 cores

**Evidence.** The plan's 15.7 s for `refute` came from a 4-core run. The kernel caps OpenMP and
BLAS at one thread.

**Remediation.** Time the refit cells under `scripts/execute_notebook.py`, and keep them under 5
minutes in total.

## Answers to the open questions

1. **Protocol.** Agree: report to X123 and print no protocol. Also amend the outline exception
   (finding 4). The `plan` cell can still state the population, time zero and outcome in prose.
2. **Stem.** `ranking-exposures` is fine.
3. **Toctree.** "One treatment, other designs" is acceptable, since each row is a point-treatment
   fit.
4. **`keep_fits=False`.** Agree: leave it out. The user guide covers it, and the budget is tight.
