# Fix-8 plan review (plan rev 1)

**Verdict: amend then implement.** Blockers 4, majors 6, minors 9, nits 1.

Reviewer: adversarial statistical and code review, 2026-11-12. Code read at cleverly-tmle
`1136744` (HEAD of `claude/project-thread-vd8dst`, clean tree). Scratch runs are in
`/tmp/claude-0/fix8-review/` (`necessity.py`, `nec_correct.out`, `nec_wrong.out`, `contrast.out`,
`binary.out`). Each ran in one process with one BLAS thread, under 5 minutes.

The direction holds: the residual-widened interval is valid, the per-part rows are the right
shape, and the linear-remainder verdicts are right. Four things must change before code: the
Part A necessity control cannot fail as designed, the "corrected" printed bound is still not a
bound, one red-cell clause lets a gated cell pass for the wrong reason, and deleting
`stopping_conditions` silently licenses `step_bound=`/`iterate=` fits under a rule that no gated
cell measures.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| Option conditions at `_option_support.py:45-144`; calls at `tmle.py:2602`, `iptw.py:1169`, `longitudinal/estimator.py:5179` | verified |
| Longitudinal key records `ratio_trim` and `markov_order` (`_support.py:945-946`); no row declares either (`_support_rows.py:3101-3116`) | verified. Note the key records the `markov_order` *value* today |
| `G31.isotonic` at `_support_rows.py:3638-3646`, one cell `isotonic_t2`; non-binding stated at `point-survival-curve.md:210-221` | verified |
| `rule_thresholds` formulas (`fluctuation/_score.py:403-423`): `scaled_var` = sd_j/(sqrt(n_u) min(log n_u, 10)), `sample_size` = 1/n_u | verified. c_n = 1/min(log n,10) >= 0.1; 0.1316 at n = 2,000 |
| `wald_coverage_bound` prints Phi(z-b) - Phi(-z-b) (`_score.py:466-511`), used at `_point_summary.py:726-760`, `longitudinal/_summary.py:819-850`, text `vocabulary.py:644-648`, `validation/score.py:867-897`, `_score_summary.py:282-289` | verified |
| `ParameterEstimate.score` is the mean of the influence curve (`influence.py:1065-1071`); `_wald_interval` at `:814`, tests at `:869`, `:891`, `plugin_interval` at `:996` | verified |
| Numbers: printed 0.9480 vs 2Phi(z-b)-1 = 0.9325 at c = 0.1316; `wald_coverage_bound(0.5)`: 0.8557 vs old 0.9209 | verified (scipy, see finding 2 command) |
| Arm-mean a-priori bound c_n, contrast has none small (`validation/score.py:84-89`, `:980-998`) | verified |
| `point_key` options at `_support.py:748-776`; `support_for` nearest-row text at `:1294-1311` | verified |
| `default_options` `_support_rows.py:59-100`; `POINT_ROWS` `:3064-3073`; `LONGITUDINAL_ROWS` `:5248-5260`; `OPTION_ALLOWLIST` `:5370-5384`; `C01.greedy` `:1904-1915`; `G31.survival` `:3557-3567` (hazard, one-step); `G23.*` `:3756-3759` | verified |
| Patience counter `ctmle.py:1785-1830`, selection argmin `:2749-2756` | verified |
| `outcome_by_arm` fit `_nuisance.py:1623-1680`, branch `:2253` | verified |
| `treatment_adjustment` theory `point-treatment-tmle.md:934-1027`, cases A/B, exact witnesses -1/75 and -0.0138815 | verified |
| Ratio trim rule `ratio_trim.py:1-35`, `longitudinal-tmle.md:1672-1722`; status `_inference_status.py:402-436`, `estimator.py:4017-4038` | verified |
| Markov windows `data.py:244-265`, `:3185-3225` (mechanisms and outcome read A_{t-k-1}..A_{t-1}, `data.py:3448-3456`, `sequential.py:2740-2768`) | verified |
| PAVA moves levels only, IC and SE stay (`estimator.py:3617-3651`); pointwise claim only for strictly increasing truth (`longitudinal-tmle.md:1385-1391`) | verified |
| Sizing numbers (single-cell 0.977 at 2,400 ... family 0.980 at 3,200 for 8 cells; bias 0.9997 at 0.10 SD, R = 1,600; discrimination >= 0.9999 at 0.45 SD) | verified by running `pilots/sizing.py` |
| `bound_check` false-fail 0.0049 at R = 3,200 | computed at the **two-sided** 99% (one-sided 99.5%) CP limit, not the stated 99% one-sided (finding 15) |
| Reserved ids `T52`-`T54`, `C12`, `G55`-`G57` | free: not in `_support_rows.py` at `1136744` nor on any of the 23 remote branches; no plans file reserves `G52`-`G54` for X91 |
| Pilot: one-step residual "near the threshold in 88-93% of fits" | misread: the pilot column is the share of `b > 0.01` SE; mean b is 0.045-0.076 against c_n = 0.13 (finding 16) |
| Sources: van der Laan & Rubin (2006) s.4.2, Westling et al. (2020), Ju et al. (2019) are recorded first-hand in `docs/references.md:19-25`, `:1711-1716`, `:1103-1116`; van der Laan & Gruber (2016) listed unread at `:372` | verified; R1 does not carry any argument |

## Findings

### 1. Blocker: the Part A necessity control (`residual_necessity`, L2) cannot show its failure

Section 5.1 sets K "the smallest integer with predicted plain coverage <= 0.88 (expected 6-10)" on
L2 with a correct `LinearRegression` outcome. With a correct outcome model the initial score is
already small, so a K-fold threshold makes the walk stop **earlier**, not leave a K-fold residual:
the residual stays at the size the initial fit leaves. The direction of what remains is also
favourable: the walk stops on the side of the initial score, which is positively correlated with
the leading term, so the stopped error is a soft-thresholded version of the full one and its SD
shrinks.

Evidence (`necessity.py`: monkeypatched `rule_thresholds` x K, one-step, `scaled_var`, n = 2,000):

```text
$ python necessity.py 8 300 correct
K=8.0 R=300 wrong=False
      cov    covw  mean_b  mean_absb    bias      sd  corr_b_err
ate  0.93  0.9533 -0.0038     0.0632 -0.0693  1.0526      0.0335
ey1  0.94  0.9533  0.0037     0.0533  0.0024  1.0210      0.0602
$ python necessity.py 8 300 wrong      # outcome regression on (A, W2) only
ate  0.9733   1.0 -1.4061     1.4061  1.3813  0.2794     -0.2090
ey1  0.9067   1.0 -0.9769     0.9769  0.9764  0.7560     -0.0645
```

At K = 8 the correct-Q residual is 0.05-0.06 SE (8 c_n = 1.05) and plain coverage 0.93-0.94: no K
reaches 0.88. With a wrong outcome model the residual does scale (about 1 SE on `ey1`, plain
coverage 0.907), but there the ATE's plug-in SE is about 3.6 times its SD (sd 0.28), so the ATE
reads 0.973 and is no witness either. The same mechanism explains the pilot's "plain coverage
0.95-0.97 in every cell" (`contrast.out`: `sv1` sd_err 0.921 against `rel` 0.924).

Remedy: rebuild the N cell on a misspecified initial outcome model whose IC-based SE is close to
calibrated (a bias the targeting must remove, with a prognostic term g does not see, so the
projection gain is small), read on an arm mean, and compute K in the design test from a pilot of
that law. Keep the widened-interval positive on the same fits. State in 2.1 that the defect is a
missing guarantee whose size depends on the dependence between the residual and the leading term,
and that on correctly specified laws it is favourable; the shipped widening is still justified
because no argument gives the plain interval its level. Apply the same redesign to the L4 N cell
in 5.2.

### 2. Blocker: the "corrected" bound 2 Phi(z - b) - 1 with the fit's own b is still not a coverage bound

Section 2.1 replaces the printed formula with 2 Phi(z - b) - 1, calls it "the sharp bound for
arbitrary dependence", and 3.2 documents it as "the coverage of the unwidened interval for any
dependence". That is a bound only when |B| <= b holds on every draw with b fixed. The summary
plugs in the realized residual of one fit; across draws B is random and can be largest exactly
where |Z| is near z, so the per-fit number bounds nothing. The `bound_check` gate (5.1, 5.2)
compares plain coverage with the **mean** of these per-draw numbers, which is not a bound either.
It passes on any law where plain coverage is near 0.95, so it measures nothing. (Nit: the extreme
case is B = -b sign(Z), not +b sign(Z), since the error is se(Z - B).)

```text
$ python -c "...norm.cdf(z-c)-norm.cdf(-z-c), 2*norm.cdf(z-c)-1"
c 0.1    printed 0.9489 worst 0.9371
c 0.1316 printed 0.9480 worst 0.9325
c 0.217  printed 0.9446 worst 0.9187   # n = 100: c = 0.217, so "up to 1.75 points" holds only at n = 2,000
```

Remedy: the shipped interval is the widened one, so the summary should say the interval adds the
remaining score to its half-width and print the residual. Drop the coverage-bound sentence. If a
bound for the plain interval is kept in `score_check`, compute it from the a-priori cap
`rule_bound_se` (arm means under `scaled_var`, `validation/score.py:980-998`), which is a valid
deterministic bound, and print nothing where no cap exists. Delete the `bound_check` family, or
replace it with a reported plain-coverage row.

### 3. Blocker: the declared red-cell reading lets a gated calibration cell pass for the wrong reason

Section 5.0: "A SE ratio above the band with coverage inside it on a widened or residual cell reads
conservative, not red." The widening adds |r_n| to the half-width and never changes the plug-in
SE, so the SE ratio of a K cell has nothing to do with the option. This clause would excuse an
overstated plug-in SE, which is a real calibration miss of the law or the fit. It adds a reading
that `guide/studies.md` ("Red cells") does not allow.

Remedy: delete the clause. K cells take the standard reading. The N positive keeps its one-sided
coverage-floor reading, which is declared as such.

### 4. Blocker: after Part A, `step_bound=`, `step_search=` and `iterate=` under a declared rule are licensed with no gated evidence

Today every rule fit carries the `stopping_conditions` label. `step_bound`/`iterate` keep "the
label of the fit" only under `stopping="relative"` (`_option_support.py:23-27`; roadmap X76 text).
Part A deletes `stopping_conditions` (3.2), and neither option is in `point_key`
(`_support.py:748-776`) or `OPTION_ALLOWLIST`. So a `sample_size` + `step_bound=0.05` fit (the
`tmle3` pairing) matches `T52.sample_size.iterative` and reads `supported`. Its only evidence is
the `step_bound` cell, which 5.1 declares "reported". A bounded walk can stop at `max_iter`
without meeting the rule (`methods.py:654-680`), so its residual is not the rule's.

Remedy, pick one and state it: (a) key `step_bound` (declared or not) and `iterate` when
`stopping != "relative"`, so those fits match no T52 row; or (b) gate the `step_bound` cell as a
calibration positive with its own widened-interval reading. In either case add the
`iterate="best"` composition, or keep it experimental by key.

### 5. Major: widening must reach every derived estimate, or supported derived intervals stay unwidened

3.2 sets `rule_widened=True` only in "the estimate builders of point and longitudinal fits". Derived
estimates are built elsewhere: `make_estimate` (`influence.py:1349`) is called at 23 sites,
including `result.contrast` (`estimators/base.py:876`, `longitudinal/estimator.py:1983`), strata
and bootstrap paths. `point_row` adds the `derived` kind to every row with families P1 and P2
(`_support_rows.py:176-177`), so every T52 row will license derived estimates whatever 1.1 says
("kinds Wald (not band, not bootstrap)"). A contrast built from widened estimates would then carry
`supported` and a plain interval. The fix is sound arithmetic: the derived curve's mean is the
derived residual.

Remedy: derive the flag (any input widened implies output widened) in `make_estimate` and the
delta-method and transform paths, not in the fit builders. Add exact tests for `result.contrast`
under a rule, with and without `transform=`, and for a stratified estimate. Correct 1.1's kinds to
say `derived` is included. Also test that `relative` fits are unchanged against a committed
fixture, or assert `ci == plugin_interval` there. "Byte-equal before and after" has no "before"
inside a test.

### 6. Major: the `late_confounder` control's size ignores that a mixture inflates the SD

5.5 sets the control's "exact-law limit" to p_stop x bias_given_stop >= 0.45 SD. The bias gate is in
**empirical** SDs of the cell (`Margins.standardized_bias`, `registry.py:38-39`). The early-stopped
estimator is a mixture, so with base SD 1 its standardized bias is p b / sqrt(1 + b^2 p (1-p)), and
that is capped at sqrt(p/(1-p)) however large b is.

```text
p 0.15 cap 0.420  b=3: plan p*b=0.45 actual=0.307
p 0.2  cap 0.500  b=3: plan p*b=0.60 actual=0.384
p 0.3  cap 0.655  b=3: plan p*b=0.90 actual=0.529
```

A design that passes the plan's check (p = 0.15 to 0.2, b = 3) gives a control that fails to fail.
p_stop also comes from a pilot, not from an exact law. Remedy: size the control on the mixture
formula with the pilot's p_stop at its lower confidence limit, and require p_stop >= 0.3 or more.
Alternatively, gate the stop share and the conditional bias on stopped draws as separate
declared readings. Add greedy-with-patience on LC3 as a gated positive. It is the direct contrast
that 2.3 argues (greedy takes W1 first) and costs one fit per replication. Check positivity of the
whole-path ordered fit on LC3 in the pilot: three strong instruments plus W1 can make the
"whole-path positive" red for reasons unrelated to patience.

### 7. Major: the "correct Q" positives of Parts E and F use iterated regressions a GLM cannot fit correctly

With continuous W and binary L, an iterated regression Q_t(W, L) = sum_l expit(.) P(L_{t+1} = l |
.) is not logistic-linear in W. "Correct windowed GLMs" (5.7, LF1 nodes 1-3) and "correct Q"
(5.6, LE node 1) are therefore misspecified.

- Part E: under trimming the remainder is first order in the Q error on the trimmed share (2.5),
  so the `trim_point` positives carry a non-vanishing bias exactly where the trim bites (low W).
  The positive can go red for a reason the plan attributes to a defect.
- Part F: K calibration rests on correct mechanisms with a misspecified Q, where the IC-based SE is
  typically conservative. The SE-ratio gate can go red for the law, not the option.
- Part A's L3 changes `canonical-ltmle` from known mechanisms to fitted ones
  (`canonical_ltmle.py:241-262`), so the relative fit on that law is not a registered calibrated
  configuration either.

Remedy: make Q correct by construction. Use discrete W (a few levels) with saturated cell-mean
node regressions, as the competing-risk rows do, or a learner whose class contains every iterated
regression. For L3, keep known mechanisms or show in the design test that the relative fit is
calibrated at R >= the cell's R. The design test must report each positive's exact-law limit at
the declared learners, not only the controls'.

### 8. Major: Part G's binding cell binds immaterially, so it cannot test an interval after a move

By the plan's own bound (2.7), the horizon-1 move is at most half the increment's estimation error.
With about 1.5 expected node-2 events per regimen, sigma_D is about sqrt(1.5)/n_followers, roughly
0.001 at n = 2,000, against sigma_1 of about 0.01 to 0.02. Moves are therefore about 0.05 SE or
less. The K cells then read the same interval as the existing `isotonic_t2` cell. A projection
defect (for example an interval centred at the unprojected level) would pass them. Dropping the
"does not bind" limitation (6, `point-survival-curve.md`) would then overclaim.

Remedy: declare in the design test the predicted distribution of |move|/SE on binding draws.
Either find a two-node law where it is material (mean >= 0.25 SE on binding draws; for example,
heavy informative censoring before node 2 so that sigma_D is comparable to sigma_1), or keep the
limitation reworded as "binds, with moves of at most X SE", and claim only that. Declare what
happens if the pilot cannot reach the 0.3 binding share.

### 9. Major: the trimmed point estimate is `supported` beyond its evidence

2.5 shows that a binding trim leaves a bias first order in the outcome-regression error. With any
nonparametric Q this bias decays at the Q rate, so in SD units it grows like sqrt(n) r_n. The
study uses parametric Q only. The `G56` keys do not record learners, so a default-learner fit
would read `supported`.

Remedy: set `learners=` on the four `G56` rows to the study's classes (the `SupportRow.learners`
mechanism exists, `long_row(..., learners=)`), or state in the limit that the point is root-n
only with a parametric-rate outcome model. The first is preferred: the key then enforces it.
Reword "consistent if and only if the outcome regressions are" to "consistent when ...": the
converse is not shown.

### 10. Major: the docs list is incomplete

`grep` for the options over `docs/` finds pages the plan omits:

- `docs/technical-reference/dr-tmle/targeting.md:160-190`: the rule in DRTMLE. Part A widens
  DRTMLE rule intervals too.
- `docs/development/example-notebooks.md:364`: says the four point options "carry the experimental
  label".
- `docs/technical-reference/conditional-effects.md:532`: `outcome_by_arm=True` on projections.
  Part B deletes the effect-modification condition.
- `docs/technical-reference/method-evidence/learned-regimen-ltmle.md:107`, `:218`, and the `G47`
  limit text in `_support_rows.py:4978-4980`: "a stopping rule reads experimental through its fit
  condition" goes stale when Part A deletes the condition. The rule fit then stays experimental
  through the key, and the text must say so.
- `docs/architecture-invariants.md:57-58` (option defaults), `:664-676` (trim, Markov).
- `docs/technical-reference/method-evidence/validation-grid.md`: the grid is this file, not
  `index.md`.
- `docs/technical-reference/evidence.md:416-440` table rows for each option.
- `tests/unit/test_option_support.py`: rewritten per part, not "passes unchanged" after A to D.

Remedy: add these to section 6 against the part that changes each.

### 11. Minor: Part D's exact test uses the delta formula, which holds only under the linear fluctuation

Section 4 row D: "the perturbation learner reproduces P_0[(1 - g_0/g_bar) delta_n k] ... at 1e-10".
`point-treatment-tmle.md:996-1001` says that identity is exact only for `fluctuation="linear"`.
Under the default logistic fluctuation the exact identity uses Q*. Remedy: test the Q* formula, or
run the witness with `fluctuation="linear"`.

### 12. Minor: LR reference (i) cannot use "the same perturbed Q"

With Z removed from `adjustment=` the outcome learner never sees Z, so a perturbation in
k n^(-1/4) Z cannot be applied. Remedy: declare reference (i) with a W_g-only perturbation
(the term is then 0, as the `k = W_1` exact row shows), or drop it. Reference (ii) suffices to show
the term belongs to the restriction.

### 13. Minor: Part D's interval-under-restriction rule deserves one sentence of argument

`guide/science.md` ships a linear-remainder interval "only where the term vanishes (H1, H2 or a
known mechanism)". The plan's case (a declared model restriction) fits that rule: in the
restricted model D* lies in the restricted tangent space, so it is the EIF there and the
remainder is a product. But 2.4 justifies it only "as every identification assumption does".
Remedy: state the tangent-space argument, which is the analogue of a declared known mechanism, and
note that the restriction is testable (A independent of Z given W_g). Markov order (2.6) gets the
same sentence.

### 14. Minor: the greedy-patience asymptotic claim has no source

The claim that the early stop is "asymptotically harmless" on the greedy path (2.3) is a heuristic.
Joint-only confounding, which no single step reduces at O(1), is a counterexample class. Remedy:
call it a heuristic, keep the row's claim to the measured cell, and cite R2 once read. Finding 6
adds the LC3 greedy cell.

### 15. Minor: the CP level does not match its computation

`sizing.py` `bound_fail` uses `tail = (1 - conf)/2`, which is a one-sided 99.5% limit. 5.1 says
"99% one-sided". Moot if finding 2 removes the gate; otherwise make the two agree.

### 16. Minor: the pilot is misreported

"Left the residual near the threshold in 88-93% of fits" reads the `share_b_gt_01` column (share
of b > 0.01 SE). Re-run:

```text
contrast.out: ey1 sv1 meanb 0.0448 maxb 0.1281 share_b_gt_01 0.8825
binary.out:   ey1 sv1 meanb 0.0761 maxb 0.1303
```

Mean residuals are a third to a half of c_n, which fits a fixed-step walk that overshoots inside
the threshold. Widening therefore costs about 2E|r| = 0.1 to 0.15 SE of width. Fix the sentence
and the OQ1 cost.

### 17. Minor: the A-ltmle budget is under its own rule

3.35 s x 2,800 = 2.6 CPU-h, times 2 for the harness, is 5.2, against a stated budget of 5. Round up
to 6.

### 18. Minor: iterative-rule K cells measure the relative estimator

The Newton walk lands under 5e-5 SE (`binary.out`, `contrast.out`: `sv`/`ss` meanb 0.0000). The
four iterative T52 cells are licensing evidence, not a test of the rule. Say so on the page, and
record the share of fits that met the rule within `max_iter` (one-step walks at `max_iter=200`)
in every rule cell.

### 19. Minor: coordinate PR 0 with X91 part G

PR 0 changes `long_row`'s signature, `_x33_options` and the `longitudinal_key` options tuple. X91
part G adds longitudinal rows and estimator code. The plan lists X91 G only against Part G.
Remedy: list it against PR 0 too (rebase only).

### 20. Nit: the rejection of the shifted interval argues about the point, not the interval

The interval psi_hat + r_n +/- z se, with the point unchanged, is asymptotically exact at
Wald width and can be clipped to known bounds. The table rejects it for "leaving the parameter
space", which concerns the centre. The widened interval is still a fine choice (simpler, contains
it, robust to the sign of r_n). Say that instead.

## Check-by-check

1. Code claims: all opened; see the table. Two misreadings (findings 15, 16).
2. Theory: (a) widened interval valid: |psi_hat - psi0| <= se|Z_n| + |r_n| + o_P, conservative by
   at most |r_n| per side. It is a better choice than continuing to `tol`, which would make the
   option a no-op, and than a bias-aware critical value. The printed bound is findings 2 and 1.
   (c) Pre-ordered permanent experimental: agreed. (d) Linear-remainder verdict correct (finding
   13). (e) Point only: agreed, with the learner restriction (finding 9). (g) Finding 8.
3. Sources: no claim rests on an unread source except the greedy heuristic (finding 14).
4. Scope: no finding beyond finding 4.
5. Tests: findings 4, 5, 11. Row-id assertions are a real mutation control (a dropped option makes
   the fit match `T01`/`G01` and the test fails).
6. Studies: findings 1, 3, 6, 7, 8, 17, 18. The trim binds by construction (top 1% at
   q = 0.99), so `trim_witness` is trivially met. `trim_necessity` is the real witness, and it is
   adequate.
7. Docs: finding 10.
8. Parts and PR order: no conflict besides finding 19. Ids free (table).
9. Open questions:
   - **OQ1.** Yes, ship the widened interval, with findings 2, 5 and 16 applied.
   - **OQ2.** Permanent experimental: yes.
   - **OQ3.** Key a flag: yes. The study measures k = 1 and 2, and the restriction text records k.
   - **OQ4.** `roadmap=None` is accepted for `INFERENCE_GAP`: `tests/unit/test_refusal_codes.py`
     requires a roadmap id only for `IMPLEMENTATION_GAP` (`unnamed_gap_findings`, `:243+`;
     `GAP_CODES`, `:191-193`). No F41 needed. Note that `INFERENCE_GAP` describes the
     uncertainty calculation (`_refusal.py:43-45`), while this condition concerns the point's
     consistency. Keep the code (no better one exists) and let the text carry the reason.
   - **OQ5.** Yes, with `learners=` on the rows (finding 9).
   - **OQ6.** Agreed, with finding 4.
   - **OQ7.** Agreed. With tiny units, 1/n_u in outcome units is many SEs, and the widened
     interval absorbs it, so an exact unit test of the threshold arithmetic plus the widening
     identity is enough.
   - **OQ8.** `T52`-`T54`, `C12`, `G55`-`G57` are free on main and on every remote branch. No
     plans file records `G52`-`G54` for X91, so the gap is the plan's own caution; confirm with
     that thread anyway.
