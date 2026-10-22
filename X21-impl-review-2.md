# X21 implementation review 2 (remediation and docs)

Reviewed: branch `claude/project-thread-alognj` at `d8a423e4`, commits `8bce9254` (remediation of
`X21-impl-review-1.md`) and `8650f929` (docs and roadmap, E1-E2). Plan: `X21-plan.md` rev 3.9.
Out of scope: the study module, the method-evidence page and the validation-grid row.

The repo was read only. Probes ran from `/tmp/claude-0/x21/review2-scratch` with the repo venv,
`OMP_NUM_THREADS=1`, one process. `nox -s docs` was not run (a fast suite holds the machine); the
progress log records a clean `-W` build at `8650f929`.

## Verdict

**Fix then ready.** Every finding of review 1 is fixed or accepted, and no probed path returns an
interval on an estimated mechanism. One contract claim is wrong as stated (M1): the one-step
remainder is called second order without the H1/H2 condition, which contradicts the page's own
validity section. Every other finding is wording, evidence locators, or an edge.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 1 |
| minor | 5 |
| nit | 6 |

No finding moves the declared study's results. m1 and m2 are `src` findings. m1 changes output
only on a sample where an arm mean sits within about 1e-10 of 0 or 1; m2 changes only
`variable_importance`, which the study does not call.

Carry-over from review 1: M2 (the full fast suite on the final head) is still open in
`X21-progress.md`. Every recorded run after `fbcb6d32` is a subset. The coordinator owns it.

## Findings

### M1 (major). "So the remainder is second order" for the one-step form holds only under H1 or H2

Where: `docs/technical-reference/adaptive-iptw.md:107` (contract row "one-step form"),
`docs/technical-reference/natural-extension-verdicts.md:65` (part (ah): "which makes the remainder
second order"), and the source of both, `X21-plan.md:371`.

The identity is right: $P_0 D(g) - P_0 D_{Q_r/g}(g) - \psi_0 = P_0[(Q_{r,0,g} - Q_r)(g_0 -
g)/g]$, with $Q_{r,0,g} = E_0(Y \mid A = 1, g_0, g)$. The conclusion does not follow. At the
initial nuisances, $Q_{r,n}$ estimates $E_0(Y \mid A = 1, g_n)$, not $Q_{r,0,g_n}$. The page's own
step 3 (line 173) shows that $Q_{r,0,g_n}$ can be replaced by $Q_0$ inside this product, and that
the factor does not shrink with $g_n - g_0$. For $\operatorname{logit} g_n =
\operatorname{logit} g_0 + \delta h$ with $h$ informative about $Q_0$ beyond $g_0$,
$Q_{r,0,g_n} - E_0(Y \mid A = 1, g_n) \to Q_0 - Q_{r,0} \ne 0$ as $\delta \to 0$. The remainder is
then $-\delta E[(Q_0 - Q_{r,0})(1 - g_0) h] + o(\delta)$: the same linear term as the Theorem 1
condition. Under H1 ($Q_0 = Q_{r,0}$) the factor tends to 0 and the remainder is second order.
Under H2 ($g_n$ a function of $g_0$) it is identically 0.

The shipped behaviour is right, because the status rule withholds the one-step interval under
the same H2 rule. The contract states a false reason, and part (ah) uses it as the step that
makes the one-step form qualify.

Fix: in the contract row, replace "So the remainder is second order, and the curve is the
Theorem 1 curve" with "The remainder is second order under H1, and identically 0 under H2.
Otherwise it carries the linear term of [the validity condition](#the-validity-condition), so the
one-step form takes the same H2 rule." Apply the same change to part (ah) and to plan row 371.
Also write $A = 1$, not $A = a$, in $Q_{r,0,g}$ (line 107), as the rest of the page does.

### m1 (minor, src, not result-moving). The range rule passes an arm mean of `1 - 6.5e-11`, and the fit reports an odds ratio of 2.1e10

Probe `probe_range.py`: n = 400, `Y = 1` on every treated row, logistic `g`, `LinearRegression`
reduced learner, `cross_fit=False`.

```
explicit or returned 0.9999999999350419
{'ey1': (0.9999999999350419, 3.45e-18), ..., 'or': (20925823531.985153, 0.14355870216256814)}
```

The rule tests `0.0 < psi < 1.0` exactly (`iptw.py:1403`). At convergence the solved score makes
the all-event arm's mean `P_n[I/g*]`, which lands within rounding of 1 on either side. So the
outcome of the rule on such a sample is decided by rounding, as the remediation log itself notes
for the upper-side test. The fit then reports `or` of 2.1e10 with a plug-in log-scale SE of 0.14.
On a known-mechanism fit that interval is shown.

Fix: test the domain with a margin, for example `psi > tol_r` and `psi < 1 - tol_r` with
`tol_r` near `1e-8`, or detect an arm whose observed outcomes are constant. Add the all-event
sample to W12 as the upper-side case. The study's laws have moderate event rates at n of
hundreds or more, so no cell is expected to reach this. Before the post-run review, check that no
recorded arm mean lies within `1e-8` of 0 or 1.

### m2 (minor, src, not result-moving). `variable_importance` preflights the status of the template's list, then fits another list

`variable_importance.py:289-291` calls `template._inference_status(candidate_data)`, which reads
the template's `estimands`. Lines 295-297 then set `fitted_estimator.estimands = estimand` and fit.
For `AdaptiveIPTW(estimands=["ey_obs"])` the preflight sees the closed form and passes. The fit of
`"ate"` then has an estimated mechanism, and the call fails later on `.pvalue`:

```
VI CapabilityError .pvalue is not defined here. An AdaptiveIPTW fit with an estimated ...
VI2 CapabilityError variable_importance() is not defined here. ...   # template estimands=["ate"]
```

No interval leaks. But the refusal comes after every candidate fit, under a less specific
operation name. The remediation log says that this site "reads the template's own list for the
same fit it then runs", which is not so.

Fix: pass the names: `template._inference_status(candidate_data, (estimand,))` for an
`AdaptiveIPTW` template, or set the copy's `estimands` before the check. Add the `["ey_obs"]`
template case to the variable-importance refusal test.

### m3 (minor). The user guide says that only declared, complete-data fits report an interval

`docs/user-guide/capabilities.md:17-18`: "It reports the influence-curve interval only when the
treatment probabilities are declared and the data are complete. Every other fit takes the status
`estimated_mechanism_plugin`." `docs/user-guide/methods-learners.md:34` says the same of the
standard error. Three cases contradict the code and the contract page (lines 18, 216, 221-225):

| fit | status (probe `probe_b1b.py` or contract page) |
| --- | --- |
| complete-data `ey_obs` alone, mechanism not declared | `influence_curve`, interval shown |
| declared mechanism, complete data, weights declared estimated | `estimated_weight_plugin`, interval shown under `experimental` |
| declared mechanism with `id=` and few clusters | `few_cluster_plugin` or `no_cluster_variance_plugin` |

Fix: say "The arm means and the targets built from them report an interval only when ...", and
replace "Every other fit takes" with "A fit with an estimated mechanism takes".

### m4 (minor). Three numbers on the contract page cite evidence that is not in the repository

`adaptive-iptw.md:193-194` cite "verifier simulation" values (SE ratio 1.08 to 1.11, coverage
0.96 to 0.97; bias over SD -0.61 to -1.25, coverage 0.93 to 0.82). `adaptive-iptw.md:247` cites
"A Monte Carlo SD of 0.78 for arm 1". `docs/roadmap.md:876` cites "The verifier simulation of the
plan". These are runs in the private plans repository (`_x21_validity_sim.log`,
`X21-plan.md:370`). CLAUDE.md asks each material claim to name a source, test or artifact that a
reader can check.

Fix: for the sign, cite `tests/unit/test_adaptive_iptw_exact.py::TestW3CurveSign`. It pins the
closed-form SD (arm 1 0.7623) against the plus-sign SD (1.228). For the two simulation rows,
either state "a planning simulation outside the repository" and name the registered study cells
that will measure the same quantities, or replace the numbers with the study's values when the
method-evidence page lands. Do the same in X36.

### m5 (minor). The `AdaptiveIPTWMethod` example fits nothing, and the stated reason does not hold

`methods.py:1556-1562` constructs the method and lists keyword names. The progress log
(stage 3, decision 4) says a fit "costs too much for a fast doctest". Measured, one process:

```
methods-learners.md block with AdaptiveIPTWMethod(models=parametric), explicit learners: 0.23 s
adaptive-iptw.md example, two AdaptiveIPTW fits at n = 600: 1.5 s
```

The class is not on the task spine (`test_documentation_api.py:39-95` lists `DRTMLEMethod` but
not this class), so an example is not required. `DRTMLEMethod`'s spine example also constructs
only (`methods.py:1449-1457`), so the shape has precedent. But the CLAUDE.md rule asks for the
smallest normal use with explicit learners, and the normal use of a method is
`effect.estimate(method=...)`. That costs 0.23 s.

Fix: either add a three-line `CausalStudy` fit with `ModelSpec(treatment_learner=LogisticRegression(),
...)` that prints `estimated_mechanism_plugin`, or keep the construction example and correct the
reason in the progress log.

## Nits

| id | where | finding | fix |
| --- | --- | --- | --- |
| n1 | `adaptive-iptw.md:120` (S4); `natural-extension-verdicts.md` part (aj) | "the remainders are $O_P(1/n)$". The term $P_0[(H_n - H_0)(g_0 - g^*_n)]$ is $O_P(n^{-1/2}) \lVert H_n - H_0 \rVert$, so it is $o_P(n^{-1/2})$ under C2, not $O_P(1/n)$ | "the remainders are $o_P(n^{-1/2})$ under C2" |
| n2 | `adaptive-iptw.md:196`; `references.md` Williamson entry | the source says sandwich variances that ignore the estimated propensity are "typically conservative, sometimes greatly so", for plain IPTW with a parametric propensity | add "typically" and "for plain IPTW with a parametric propensity" |
| n3 | `capabilities.md:21` | quotes an evidence label, "Python property evidence, with the registered study pending", that appears nowhere else verbatim. `index.md:47` says "Python property evidence only, with the registered study pending" | drop the quotation marks or quote `index.md` exactly |
| n4 | `roadmap.md` X36 acceptance | plan E2 lists "a contract row" first; the roadmap omits it | add it |
| n5 | `iptw.py:1418-1420` | `defaulted` also holds for a `retarget` that names exactly the default list, which then drops with a warning. The comment says a call that names a target raises | say "a call whose names differ from the default list raises", or compare against the call's origin |
| n6 | `X21-plan.md:376` | the plan gives vignette lines 1340-1344 for "further study is needed". The docs give 1345-1348, which is right (`grep -n "We expect" using_drtmle.Rmd` gives 1345) | correct the plan row |

## Checks

### 1. Statistical claims

Finding M1, minors m4, nits n1 and n2. Otherwise no finding.

| claim | where | result |
| --- | --- | --- |
| validity condition and four-step derivation | `adaptive-iptw.md:161-187` | matches `X21-validity-verification.md` section 2. Step 4's linearization checked by hand: $g_n - g_0 \approx \delta g_0 (1 - g_0) h$, so the term is $-\delta E[(Q_0 - Q_{r,0})(1 - g_0) h]$ |
| H1, H2, $c = 0$, saturated fit not H2 | 178-187 | correct. $\operatorname{Cov}(IC, X(A - g_0)) = E[X(1 - g_0)(Q_0 - Q_{r,0})] = c$, so the projection row (193) is consistent |
| intervals only under H2 | 9-18, 157-159, S1-S11, (ag)-(ao), `inference.md` row | consistent everywhere. No sentence claims a valid interval with an estimated mechanism. Line 193 describes the withheld spread, not a shipped interval |
| per-fit status | 203-228 | matches the code and the probes below |
| WP302 sign and the two other defects | 243-249, `references.md` | consistent with the plan and the verification. drtmle `cov.t` at `adaptive_iptw.R:297` uses `DnoStar - DngoStar` |
| one-step identity | 107, (ah) | identity correct; conclusion wrong (M1) |
| S1-S11 | 115-127 | consistent with the plan's 2.8 table. S5 inherits (S) open from `dr-tmle/targeting.md:250-258`, verified |
| conditions (E) and (S), C1-C5 | 135-153 | match plan row 375 |
| unread 2014 article | `references.md:1021`, `2269`, `2440`; `adaptive-iptw.md:255` | each says only that it is unread or not cited. `grep -rn "2014" docs` finds no new locator from it. The Ertefaie quotation is attributed to Ertefaie |
| drtmle locators | `references.md` | `grep -n` on the pinned tarball: "can be computed as" 1317, "Both this estimator" 1323, "We expect" 1345, "not recommended" `confint.R:181`, "Theory does not support" `confint.R:250`, `PnDgn` `adaptive_iptw.R:208`, `cov.t` 297. All match |

### 2. Docs against code

No finding apart from m3. Each row of the `scope-and-refusals.md` table was checked against
`iptw.py:192-430`, `methods.py:130-134` and `study.py:4244-4248`: classes, codes, roadmap owners
and parts (F5; X61 (d); X55 (d); X81 (a), (b), (c); X67 (f); X66 (e)) agree. `DataError`'s
default code is `invalid_declaration` (`exceptions.py:97`). The `AdaptiveIPTWFit` fields
(`iptw.py:594-634`) carry every item that line 90 names. The surface test has nine fits
(`test_adaptive_iptw_surface.py:28-38`). The contract-page example prints
`estimated_mechanism_plugin influence_curve`, and its `std_error`, `ci` and `pvalue` raise
`CapabilityError` (probe `ex2.py`).

### 3. Documentation and docstring rules

Minor m5, nit n3. `python -m tests.prose --path docs/technical-reference/adaptive-iptw.md` reports
two advisory sentences (27 and 26 words) and nothing gated. No em dash or `--` in any added line
(`git diff fbcb6d32 8650f929 -U0 -- docs src | grep "^+" | grep "—\| -- "`: empty). Tables carry
the parallel content. Docstrings are numpydoc. `pytest tests/unit/test_documentation_links.py
tests/unit/test_inference_status_registry.py tests/unit/test_documentation_prose.py -n 0`:
`3146 passed in 10.20s`. `test_documentation_runtime.py` filtered to the two pages: passed (`70
passed, 3140 deselected`, the filter applied to all three files).

### 4. Roadmap

No finding apart from n4. `grep -rni x21 docs tests src` (outside `_build`) finds no link to the
removed section; the remaining hits are study-module docstrings that name the plan. The BP row and
the section are gone. F21 carries the plan's sentence, the X53 (c) citation for the mechanism only,
and the triage question. X36 has the plan's heading, curve, base result, part (b) for
`PARAMETER_STATUSES`, readiness and `reopened_by`. X81 parts carry base results. The F5 row and
sentence carry the controlled direct effect. X55 (d) now has four cells.

### 5. Remediation `8bce9254`

| review-1 finding | status | evidence |
| --- | --- | --- |
| B1 | fixed | `_retarget_detailed` passes `requested` (`iptw.py:1342`). Probe `probe_b1.py`: an `["ey_obs"]` fit is `influence_curve`; `retarget(["ey1", "ate"])` makes `std_error`, `ci`, `pvalue` raise on both. W18 (k) tests it. Status is decided from the reported names on every `AdaptiveIPTW` path; the one outside caller, `variable_importance`, is m2 |
| M1 | fixed | `test_the_one_step_equals_the_test_side_value_at_the_initial_mechanism` compares with a numpy IRLS value at `g1` (1e-7) and asserts a 1e-4 gap to the test-side value at `g*` (measured 1.4e-3). A one-step at `g*` therefore fails against a test-side value |
| M2 | open | carry-over, see above |
| m1 | fixed, with m1 of this review | monkeypatched upper side, drop-with-warning tested for `None` and `"all"`, and a named `retarget` raises. The drop is documented in `adaptive-iptw.md:95-97`, the range-rule row of `scope-and-refusals.md`, and `_apply_range_rule`'s docstring |
| m2 | fixed | F5 row and sentence |
| m3 | fixed | X55 (d) has four cells inside the table |
| m4 | fixed | `settings_refusal` refuses `intermediate_learner` with R4; test added |
| n1 | fixed | X36 heading |
| n2 | accepted | the treatment fit stays for `retarget`; the code comment says why |

`pytest tests/unit/test_adaptive_iptw_exact.py tests/unit/test_adaptive_iptw_status.py
tests/unit/test_adaptive_iptw_refusals.py -n 0`: `98 passed, 57 warnings in 27.62s`.

Interval probes on an estimated mechanism (`probe_b1.py`, `probe_b1b.py`):

| path | result |
| --- | --- |
| fit | `estimated_mechanism_plugin`; accessors raise |
| `retarget` from an `["ey_obs"]` estimator | accessors raise |
| `contrast(lambda p: p[0] - p[1], ["ey1", "ey0"])` | accessors raise |
| `wald_test()` | `CapabilityError` |
| default `simultaneous` | status withheld; summary prints "no simultaneous bands" |
| `summary()` | column `estimated-mechanism se`, with the status text |
| `sensitivity.evalue("ate")` | refused |
| `to_frame()` | plug-in columns only |
| mixed `["ey_obs", "ey1"]` | `estimated_mechanism_plugin` |
| estimated `g` and estimated weights | `estimated_mechanism_plugin` |
| declared `g` with missing outcome; `ey_obs` with missing outcome | `estimated_mechanism_plugin` |
| declared `g`, complete, estimated weights | `estimated_weight_plugin`, values shown (intended) |
| `variable_importance` | refused, late (m2) |
