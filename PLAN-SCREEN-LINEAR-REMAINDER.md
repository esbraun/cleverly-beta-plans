# Plan screen: the linear-remainder pattern in the planned rows

Reviewer report, 2026-10-12 (TRACKER row 8c). Plans read at `claude/project-thread-wgkluv` of the
plans repo. Code read at `cleverly-tmle` main `287a1fb` (RM40a merged). No code was changed and no
simulation was run. Follows `AGENT-BRIEF.md` ("Check every interval against the linear-remainder
pattern"), `LINEAR-REMAINDER-AUDIT.md`, `X21-validity-verification.md`, `DRTMLE-dr-validity.md`,
`X17-red-diagnosis.md` and the X17 "Orchestrator decision (study red)".

## Verdict

**One plan must be amended before implementation: X22, part (h).** Its pinned text claims an
interval in a case where the remainder is linear in the outcome-regression error. Every other
screened interval rests on a product remainder or is already withheld.

| row | intervals screened | exposure | required action |
| --- | --- | --- | --- |
| X16 | (a) `lasso` and (b) `learners`: withheld (`working_mechanism_plugin`). The empty-`learners` fit: TMLE status | no for every shipped interval. **unclear** for the withheld selector curve (F18) | none for the code. Amend checklist 9: the F18 edit carries the audit's reopening condition (section X16) |
| X30 | every `derivative` fit: `influence_curve` under condition (ii), both nuisances consistent | no | none. Recommended: the step 9 F18 sentence names the linear term for the collaborative reading |
| X4 | SDR levels, contrasts, bands and MSM; in sample and training-fold cross-fit; the known-ratio interval (6.3) | no | none |
| X14 | (a) per-horizon hazard TMLE, (b) one-step whole-curve TMLE and band, (c) isotonic levels and projected band | no | none. Should-fix: the S-mono expected SE ratio uses the projected curve (section X14) |
| X19 | `IPSI` pointwise intervals, contrasts, bands, MSM; known-`π` route | no | none |
| X22 (part I) | (a), (b), (c), (f): unchanged statuses. (g): withheld. **(h): `influence_curve` under the I-2.6 text** | **yes, (h)**: the instrument case and the "outcome regression consistent" branch | **amend before implementation**: rewrite the I-2.6 text, extend it to the admitted C-TMLE fits, add a nonzero witness. Orchestrator decision 4 must be revisited (section X22) |
| X33 (part II) | (d): withheld (`trimmed_ratio_plugin`). (e): `influence_curve` under a declared restriction. (i), (j): unchanged | no. The (e) text is already right | none |
| X26 | the four omitted-variable limits and the three `plugin_interval_*` diagnostics | no | none for this pattern. A composition flag with X22 (h) is recorded (section X26) |
| X29 | none: rev 3 ships points only | no (every `oat` fit withholds) | none; rev 3 section 1.6 states it |

## The test applied

The pattern (`LINEAR-REMAINDER-AUDIT.md`, "The pattern"): a reduced regression or mechanism is
fitted on an index, and the theory calls the swap to the true index second order. The swapped
term is `P_0[(F_0 − E[F_0 | index]) · (nuisance error)]`. It is linear in one nuisance's error. It
vanishes only under H1, H2, both nuisances consistent, or an accidental orthogonality.

For each interval the screen asks four questions.

| question | where the answer sits |
| --- | --- |
| Does the estimator fit any regression or mechanism on an index (`g_n`, `Q̄_n`, a fitted score, or a declared covariate subset)? | the plan's design section |
| Does the cited theorem's remainder condition hold only as a product of two shrinking errors? | the plan's contract table, per the plan's quote of the source |
| In which case does the plan publish the interval? | the plan's status row and its pinned texts |
| Does a registered cell or an exact-law witness see the term? | the plan's evidence section |

I did not read the papers. Every source locator below is **per the plan's quote**, unless a code
file is named.

The house standard for a plain TMLE is the audit's: the interval is claimed only when both
nuisances are consistent at a product rate (`src/cleverly/estimators/tmle.py:28-36`). A
one-wrong case that keeps the `influence_curve` status, and whose docs do not claim the interval,
is not an exposure. A plan text that claims the interval in a one-wrong case **is** an exposure.

## Orchestrator notes already in the plans

Each of the seven screened plans ends with the same "Orchestrator note (2026-10-08):
linear-remainder check" (X16:665, X30:540, X4:768, X14:608, X19:748, X22:586, X26:500). It tells
the implementer to check every interval, record the result in the progress file, and stop and
report if an interval is exposed.

| row | is the note adequate? | why |
| --- | --- | --- |
| X16, X30, X4, X14, X19, X26 | yes, as a stop gate | no shipped interval is exposed. The implementer can record this screen's row as the check |
| X22 | **no** | the exposure is in the plan's own pinned text (I-2.6) and in orchestrator decision 4. The note would stop the implementer mid-row. The plan must be amended first |

None of the notes asks for a detecting cell or for roadmap reopening conditions. This screen
supplies both where they are needed.

## X16: C-TMLE candidate sequences (rev 2)

**Intervals the plan would ship.**

| fit | status | locator |
| --- | --- | --- |
| `strategy="lasso"`, `strategy="learners"` with one or more declared entries | `working_mechanism_plugin`: no `ci`, `pvalue`, `std_error`. The plug-in curve stays a diagnostic (`plugin_std_error`, `plugin_interval`) | X16-plan 1.2, 2.4 (`ci` row at line 339) |
| `learners` with an empty declared list: one candidate, `treatment_learner` on all covariates | the TMLE status, through `declares_no_selection` | X16-plan 1.2.3 "Admitted fit" |

**Cited theory and remainder condition.** The plan's "why no interval" row (1.3) quotes Ju,
Chambaz and van der Laan (2018), Theorem 1 and Corollary 4: the influence function is
`D*(Q1, G0) + Delta(P1)`. Lemma 2 gives `Delta(P1) = 0` when the outcome regression is consistent
and the product rate holds. The paper gives no estimator of `Delta(P1)` otherwise (per the plan's
quote; X16-plan-review finding 13 corrected the wording).

**Does the pattern apply?**

| interval | verdict | argument |
| --- | --- | --- |
| the admitted empty-`learners` fit | **no** | the estimator is the ordinary TMLE. `g_n` and `Q̄_n` are regressions on `W`. The remainder is the product `R2` (`src/cleverly/fluctuation/submodel.py:85-91`). The shipped key for the analogous `discrete` fit is `ctmle.py:839-840` |
| the withheld `lasso` and `learners` curve | **unclear** | the working mechanism adapts to `Q̄_n` through the selector loss. `Delta(P1)` is where a term linear in `g_n − g_0` (when `Q̄` is wrong) would sit. The plan's quote says it is zero only in the both-consistent regime. This matches the audit's "selector paths: unclear" row |

**Study.** `canonical-ctmle-sequences` is `reporting`. F18 owns its coverage and SE cells
(X16-plan 3.4, red-cell policy). The `double_robustness/*_treatment_correct` cells use a
`DummyRegressor` outcome, so `Q̄` is wrong there. No interval ships on these paths, so any coverage
read there is a reading of the plug-in diagnostic under F18. No detecting cell is needed.

**Action.**

- Code: none.
- **Amend checklist 9 (the F18 roadmap edit).** The audit recommends that F18 state the
  reopening condition (`LINEAR-REMAINDER-AUDIT.md`, C-TMLE selector row). The merged F18 section
  (`docs/roadmap.md:1178-1260` at `287a1fb`) does not carry it, and no other plan adds it. X16 is
  the next row that edits F18. Add one sentence: "A result that reopens a selector path, including
  `lasso` and `learners`, must bound the adaptive-mechanism term, or Ju et al. (2018)'s
  `Delta(P1)`, without conditioning on the pair `(Q̄_n, Q̄_0)`, or must show that the term is a
  product. A term that is linear in `g_n − g_0` when `Q̄` is wrong does not qualify."

## X30: C-TMLE0, the derivative clever covariate (rev 2)

**Intervals the plan would ship.** Every `derivative` fit takes `super()._inference_status(data)`:
`influence_curve`, or `estimated_weight_plugin` or `few_cluster_plugin` as for `TMLE` (X30-plan
1.3). `derivative_plugin` exists only through the revert rule (3.4).

**Cited theory and remainder condition.** The base is van der Laan and Rubin (2006), and Zheng and
van der Laan (2011) for the cross-fitted pooled fluctuation (X30-plan 1.3, per the plan's quote).
The expansion is `psi_n − psi_0 = (P_n − P_0) D*(Q*, g_n) + R2(Q*, g_n)` with the product `R2`
of `submodel.py:85-91`. Condition (ii): `Q̄_n` and `g_n` converge to the truth, and the product of
the rates is `o_P(n^-1/2)`. The plan states that the interval is **not** claimed when `Q̄_n` is
inconsistent (1.3, "what is not claimed" and "the reported curve").

**Does the pattern apply? No.**

- The `2K` fluctuation is a parametric regression of the outcome on `h_a` and
  `dh_a = h_a (g_a − g+_a)/g_a`. When `Q̄_n` is consistent, the derivative coefficients tend to 0,
  because `P_0[dh_a (Y − Q̄_0)] = 0`. No regression conditions on a pair `(index_n, index_0)`.
- `lambda_cv` minimizes a treatment deviance, so `g_n` is a regression of `A` on `W` (1.3, "why
  `lambda_cv` is not an F18 selection").
- The claimed case is both-consistent. There `R2` is a genuine product.

**Study.** `ctmle-derivative`: every `interval_calibration`, `type_i_error` and `power` cell has a
correct GLM outcome (X30-plan 3.4 property table). The three `double_robustness` cells gate bias and
`UNION_MODEL_SE_BAND`, which is `(0.1, 10.0)` (`tests/studies/evidence/property_verdicts.py:134`).
So no cell gates coverage in a one-wrong case. That matches the claim.

**Action.** None required. Recommended for step 9: the F18 sentence "the collaborative reading of
JCvdL Section 5.3 for an inconsistent one stays here" should name the term the reading must remove.
With `Q̄` wrong, the TMLE leftover `P_0[(1 − g_0/g_n)(Q* − Q̄_0)]` is linear in `g_n − g_0`.
Solving `P_n d_h D* = 0` can remove only its component along the derivative direction, as
targeting on `Qr` removes only the `g_0`-measurable part in X21 step 2. A reopening must show that
the remainder vanishes for an error off that direction.

## X4: sequentially doubly robust longitudinal estimation (rev 2)

**Intervals the plan would ship.** The SDR curve `w(φ_1 − ψ̂)` with its empirical variance,
`_inference_status` unchanged (X4-plan 2.7). Section 6 is binding: the training-fold recursion
ships inferential (6.1). The known-ratio interval is a standard step (6.3). MSM uses the identity
link, or logit and log when the projection converges (6.6).

**Cited theory and remainder condition.** Díaz, Williams, Hoffman and Schenck (2023), Lemma 3 and
Theorem 4 (per the plan's quote, X4-plan 1.2 (iii)): `Σ_t ‖r̂_t − r_t‖ ‖m̌_t − m̃_t‖ = o_P(n^-1/2)`,
with `m̃_t = E[φ_{t+1}(Z; η̂_t) | A_t, H_t]`. Lemma 4 gives consistency only, and the plan claims no
interval under the Lemma 4 patterns (2.7; orchestrator decision 2026-10-07; 6.8).

**Does the pattern apply? No.**

- The data-dependent target `m̃_t` conditions on the observed history `(A_t, H_t)`, not on a fitted
  index. Both factors of each product are errors of regressions on that history.
- The shipped LTMLE regressions have the same form (`src/cleverly/longitudinal/sequential.py:4-10`
  and `:80`, `Q̄_t(H_t) = E[Z_t | H_t, A_t = a_t, C_t = 1]`). The audit rates them not exposed.
- 6.3, known ratios: `Rem_0 = 0` for any outcome learner. That is H2 for the whole mechanism.

**Study.** `longitudinal-sdr`: the P_A, P_B and P_D cells report coverage without a verdict (6.8).
No detecting cell is needed.

**Action.** None. The implementer records this row in the progress file.

## X14: hazard-based and monotone survival curves (rev 2)

**Intervals the plan would ship.**

| part | interval | locator |
| --- | --- | --- |
| (a) per-horizon hazard TMLE | the shipped IC variance | X14-plan 1.3 "inference" |
| (b) one-step whole-curve TMLE | the IC variance and the max-t multiplier band | 1.3 |
| (c) isotonic projection | projected band limits (Westling Theorem 1 (iv)-(v)); pointwise intervals only where the true curve is strictly increasing | 1.3 (vi) |

**Cited theory and remainder condition.** Inherited condition (iii) (X14-plan 1.3, per the plan's
quote of Moore and van der Laan (2009) Section 4.1.2 and Cai and van der Laan (2020) Section 4.3):
the remainder is a sum of products of `ĝ − g_0` or `Ĝ − G_0` with `λ̂ − λ_0`.

**Does the pattern apply? No.**

- The hazards are binary regressions on `(A, W)` per node and cause. The fluctuation moves them
  along clever covariates. No regression conditions on a fitted index.
- Part (c) is PAVA over the horizons, not over `W`. Its flat-region issue is a different
  non-regularity, and the plan already restricts the claim (1.3 (vi)).

**Study note (should-fix, not this pattern).** The S-mono cells fit a misspecified hazard GLM with
correct saturated cell mechanisms (X14-plan 3.5, S-mono rule step 1). That is the "`Q̄` wrong,
correct `g`" case, where the reported SE is conservative by a projection (X21 verification, step 5
for saturated discrete fits). Step 6 takes the expected coverage "from the limit ICs". Make step 6
explicit: the expected sampling SD is the SD of the limit IC minus its projection on the saturated
treatment and censoring scores. The reported SE is the SD of the unprojected limit IC. Compute both
in the design test, so the predicted SE ratio is a number written before the run. Step 5 (the
isotonic prediction from `Σ̂`) needs the same projected covariance for its expected SD ratio.

**Action.** None for this pattern. The should-fix above.

## X19: incremental interventions over time, part (a) (rev 2)

**Intervals the plan would ship.** `IPSI` pointwise intervals, contrasts, the multiplier band over a
fixed grid, MSM, and the known-`π` route (X19-plan 1.3, 2.3, 6.5).

**Cited theory and remainder condition.** Kennedy (2019), Theorem 3, condition 4, and Kim, Kennedy
and Naimi (2021), Theorem 5.1 (per the plan's quote, X19-plan 1.3 "inherited conditions"):
`sup_D(‖m̂_t − m_t‖ + ‖π̂_t − π_t‖) ‖π̂_s − π_s‖ = o_P(n^-1/2)`, with `‖ω̂ − ω‖` terms under dropout.

**Does the pattern apply? No.**

- Every remainder term carries `π̂ − π`. The point IPSI has the same property
  (`src/cleverly/interventions/incremental.py:60-65`: "the second-order remainder carries
  `(ĝ − g_0)` as a factor in every term").
- Each outcome regression regresses the pseudo-outcome on `(H_t, A_t)` (X19-plan 2.3). No
  regression is on a fitted index.
- The plan does not claim double robustness (1.3, objection search).
- With a known `π` the mechanism term is absent, which is H2.

**Action.** None.

## X22 and X33: targeting and fitting options (rev 2, both parts)

### Part I (X22)

| part | status in the plan (I-1.2) | exposure | argument |
| --- | --- | --- | --- |
| (a) best iterate | unchanged | no | a numerical choice of the reported iterate |
| (b) stopping rule | `influence_curve` with a realised-residual line | no | the residual is a score residual with a stated bound, not a nuisance remainder |
| (c) step bound | unchanged | no | numerical |
| (f) per-arm outcome fit | unchanged | no | one regression on `W` per arm |
| (g) patience | `working_mechanism_plugin` | no interval ships | |
| **(h) treatment-mechanism covariates** | **`influence_curve`, with the I-2.6 text** | **yes** | below |

**(h): what the plan claims.** The treatment mechanism is fitted on `Wg`, a declared subset of the
adjustment set. The outcome regression keeps the full set (X22-plan I-2.6). The pinned text for
`TMLE` and `DRTMLE`:

> "The fit is consistent when the outcome regression is consistent, or when {W minus Wg} holds no
> confounder given {Wg}: either {A} does not depend on them given {Wg}, or the outcome regression
> does not depend on them given {A} and {Wg}. The second case covers instruments. The interval
> needs that condition and the usual product-rate condition."

**The term.** Write `Z = W ∖ Wg` and `ḡ(Wg) = P(A = 1 | Wg) = E[g_0(W) | Wg]`. A fit on `Wg` has
`g_n → ḡ`. For the arm-1 mean, the TMLE remainder (`submodel.py:85-91`) splits as

```text
R2 = P_0[(1 − g_0/ḡ)(Q̄* − Q̄_0)]  +  P_0[(g_0/ḡ − g_0/g_n)(Q̄* − Q̄_0)].
```

The second part is a product. In the first part `E[1 − g_0/ḡ | Wg] = 0`, so it equals

```text
P_0[(1 − g_0/ḡ) · {(Q̄* − Q̄_0) − E[Q̄* − Q̄_0 | Wg]}].
```

This is the audit's form with the **declared** index `Wg`. The factor `1 − g_0/ḡ` does not shrink.
The term is linear in the part of the outcome error that varies with `Z` given `Wg`.

| case | `g_0` vs `ḡ` | `Q̄_n` fitted on | first part of `R2` | interval |
| --- | --- | --- | --- | --- |
| A: `A` does not depend on `Z` given `Wg` | equal | full `W` | 0 (the H1 analogue: `g_0` is a function of the index) | valid under the product rate |
| B: instruments, `Q̄_0` does not depend on `Z` given `(A, Wg)` | differ | full `W` (the plan) | linear in the `Z`-varying part of `Q̄_n − Q̄_0` | **not covered** |
| B, outcome also fitted on `Wg` only | differ | `Wg` | 0 (the H2 analogue: the other error is index-measurable) | valid: this is the TMLE of `(Wg, A, Y)` |
| `Q̄` consistent, `Z` holds confounders | differ | full `W` | linear, as in case B | **not covered** |

For a parametric `Q̄_n` that includes `Z`, the term is `O_P(n^-1/2)` and changes the variance with
no fixed sign (`DRTMLE-dr-validity.md` step 4 argument). For a data-adaptive `Q̄_n` whose bias
varies with `Z`, it is a first-order bias of order `√n r_n` SDs (audit, "The pattern").

**Why the plan's text is wrong.** Strictly, "the usual product-rate condition" needs
`‖g_n − g_0‖ → 0`, which fails in case B. So the sentence holds only in case A. But the sentence
names case B ("covers instruments") as satisfying "that condition", and a reader reads the product
rate against the fit's own limit `ḡ`. That reading treats the reduction to `Wg` as harmless. The
plan's own review disposition states the term (X22-plan section 9, finding 7: "the remainder
`P_0 (g_Wg − g_0)/g_Wg (Q − Q_0)` is first order in `Q − Q_0`"). The pinned text does not carry it
through. The shipped docstring agrees with the term: one inconsistent nuisance leaves the point
consistent "but the influence-curve standard error generally is *not*" (`tmle.py:34-36`).

**Paths that inherit the text.**

| path | effect | locator |
| --- | --- | --- |
| `TMLE(…)` with `treatment_adjustment=` | the case table above | X22-plan I-2.6 |
| `DRTMLE` with `treatment_adjustment=` | case B is the mechanism-wrong branch. Its H1 needs `1/ḡ − 1/g_0` to be a function of `Q̄_0`, which fails for instruments. The term is `R̃_5`, linear in `Q̄_n − Q̄_0` | `docs/technical-reference/dr-tmle/theorem.md:504-513` at `287a1fb` |
| C-TMLE fits that take the TMLE status: a `discrete` fit with one candidate equal to `Wg` ("X18 (j) compares with it"), and X16's empty-`learners` fit | an ordinary TMLE with `g` on `Wg`, so the case table applies. The plan gives these fits only the C-TMLE text "collaborative candidate pool" | X22-plan I-2.6; `ctmle.py:372` (`declares_full_adjustment_only`), `:839-840` |
| the omitted-variable bound guard | admits the same C-TMLE fits | `src/cleverly/sensitivity/omitted_variable.py:348` |

**Detecting evidence.** Part I has no registered study. The (h) witness in I-3.2 is case A only
("exact law with `A` on `W1` only: saturated `Wg={W1}` returns the truth"). Nothing sees the term.

**Required amendment (before implementation).**

1. Revisit orchestrator decision 4 (X22-plan section 8, D-d). Rewrite the I-2.6 `TMLE` and `DRTMLE`
   text as a statistical-model restriction on the mechanism, in the form of the (e) text, which is
   already right (II-2.2). Proposed text:
   "treatment-mechanism covariates: a statistical-model restriction: the treatment mechanism
   depends on the covariates only through {Wg}. The fit is consistent when this restriction holds
   or when the outcome regression is consistent. The interval needs the restriction. When it fails,
   the remainder is first order in the outcome-regression error. To exclude instruments, omit them
   from adjustment= instead: the outcome regression and the mechanism then both use {Wg}."
   For `DRTMLE`, add a pointer to the one-wrong table of `dr-tmle/theorem.md`.
2. The admitted C-TMLE fits (a `discrete` candidate equal to `Wg`, the empty `learners` fit) carry
   the same `TMLE` text, not only the "candidate pool" text.
3. Status. Two options for the orchestrator:

   | option | what ships | precedent |
   | --- | --- | --- |
   | keep `influence_curve` and correct the claims (recommended) | the interval under the declared restriction only. Case B users get a covered route by omitting the instruments from `adjustment=` | RM40a kept the DR-TMLE status because the both-consistent case is valid. X33 (e) keeps the status under a declared restriction |
   | a withholding status when `treatment_adjustment` differs from `adjustment` | points only | the brief's literal rule, because a fit cannot tell case A from case B |

4. Add a nonzero witness to I-3.2 (CLAUDE.md "Scientific changes"). An exact law with a binary
   instrument `Z`: `g_0` depends on `(Wg, Z)` and `Q̄_0` on `(A, Wg)` only. Give the fit
   `Q̄ = Q̄_0 + δ k(Z, Wg)` and the exact `ḡ`. Assert that the estimate error equals
   `P_0[(1 − g_0/ḡ) δ k]` to 1e-10, that it is nonzero, and that it vanishes when `k` depends on
   `Wg` only or when `g_0 = ḡ`. The witness pins the text. A registered study is not required,
   because the recommended option ships no interval in the exposed case.

### Part II (X33)

| part | status in the plan | exposure | argument |
| --- | --- | --- | --- |
| (d) ratio trim | `trimmed_ratio_plugin` when the trimmed share is above 0 | no interval ships | X22-plan II-2.1 step 5 |
| (e) Markov order | `influence_curve` under a declared restriction | no | the window is a declared index. The pinned text says "The interval needs it for both", that is, for the mechanisms and the outcome regressions. That is the condition under which the remainder is a product (II-2.2) |
| (i) node bounds | unchanged | no | a bounded fluctuation on a declared scale. The remainder is the TMLE product |
| (j) pooled hazards | unchanged | no | one regression on `(node time, A, W)`. No fitted index |

In `survival-node-bounds` (II-3.4) every nuisance is a GLM on `(A, W)` or on `(A, W, t)`. No cell
fits a regression on a fitted index, so no cell needs to detect the term. No action.

## X26: plug-in omitted-variable limits with a declared parametric mechanism (rev 2)

**Intervals the plan would ship.** The four limits (`ci_lower`, `ci_upper`, `robustness_value_ci`,
`rva`) and the three `plugin_interval_*` diagnostics, under `nu2_estimator="plugin"`, only when the
fit's own treatment learner is a qualifying `LogisticRegression` (X26-plan 1.1, 2.1).

**Cited theory and remainder condition.** Chernozhukov et al. (2026), Theorem 4, and Saul and
Hudgens (2020), Equation (2), the stacked sandwich (per the plan's quote, X26-plan 1.2). The
mechanism score is stacked with the second-moment equation, and the curve carries the mechanism
term `ψ^γ` (1.2; 3.4). Inherited condition (1): a correctly specified mechanism model.

**Does the pattern apply? No.** The plug-in `ν²` is an M-estimator over a fixed-dimension `g`
model. The plan includes the first-order effect of estimating `g` in the curve (`ψ^γ`). That is
the projection term of X21 step 4, carried explicitly, not assumed away. No regression conditions
on a fitted index. The TMLE estimate inside the bound keeps its own product conditions (1.2,
condition (6)).

**Composition flag (not this pattern).** X26 implements after X22. Under X22 (h) the fit's own
treatment model is fitted on `Wg`. In case B it converges to `ḡ ≠ g_0`, so condition (1) fails and
the plug-in `ν²` reads `E[α(ḡ)²]`, not `ν_0²`. The qualifying-learner rule (2.1) does not look at
`treatment_adjustment`. The X26 implementer should add a check: refuse the limits when
`treatment_adjustment` differs from `adjustment`, or state that condition (1) then means the X22
restriction.

**Action.** None for this pattern. The composition flag above.

## X29

Screened against `X29-plan.md` rev 3 by the X29 session. Rev 3 ships point estimates only. Every
`oat` fit keeps `generated_design_plugin`, and `per_arm_design_admits` keeps its exclusions of
strata and missing data. The per-arm design has the pattern (`R24`, linear in `Qbar_n - Qbar_0`;
`X17-red-diagnosis.md`), and the rule's response, withholding, is already in force. The point claim
needs consistency only. Rev 3 section 1.6 states this. **Action:** none.

## Plan statements a later implementer must change

| plan | statement | change | blocking |
| --- | --- | --- | --- |
| X22 | I-2.6 pinned `TMLE`/`DRTMLE` text ("The second case covers instruments. The interval needs that condition and the usual product-rate condition.") | rewrite as above | **yes** |
| X22 | I-2.6 C-TMLE text for fits that take the TMLE status | carry the `TMLE` text | **yes** |
| X22 | section 8, D-d ("the either/or condition, instruments named (decision 4)") | orchestrator revisits decision 4 | **yes** |
| X22 | I-3.2 (h) witness covers case A only | add the case-B nonzero witness | **yes** |
| X22 | I-1.2 (h) row: "consistency holds when …" | add: "the interval needs the restriction" | yes |
| X16 | checklist 9, F18 roadmap edit | add the reopening condition sentence | no (no interval ships), but do it in the X16 PR |
| X30 | step 9, F18 sentence on the collaborative reading | name the linear term | no |
| X14 | 3.5 S-mono rule steps 5 and 6 | use the projected curve for the expected SE ratio and SD ratio | no |
| X26 | 2.1 learner rule | refuse or qualify under `treatment_adjustment` | no |

## What this does not cover

- I read no paper. Each source claim is the plan's quote, or the three source notes named at the
  top.
- I did not run a simulation or a probe. The X22 (h) term is derived above. Its size on a concrete
  law is for the witness to measure.
- X29: none (rev 3 section 1.6).
- X21, X32 and X31 are not in this screen.
