# X90 plan review (plan rev 1, code at `b7e799cb`)

**Verdict: amend then implement.** The theory in sections 2.1 to 2.8 holds. The engine design can
start once M1 to M3 are amended. The study design in section 5 cannot be declared as written: two
gates (B1, B2) can pass for the wrong reason.

Counts: **2 blockers, 6 majors, 11 minors, 4 nits.**

Reviewer: adversarial statistician and code reviewer, cloud session, 2026-11-05. Read:
`AGENT-BRIEF.md`, `X90-plan.md`, `X90-sources.md` (both reads), `LINEAR-REMAINDER-AUDIT.md`,
the X90 roadmap section (`git show origin/claude/project-thread-r45xys:docs/roadmap.md`, lines
1966-1993), and every cited file:line at `b7e799cb`. Scratch checks are in
`/tmp/claude-0/x90-review/` (scripts and logs named per finding). arxiv.org and api.crossref.org
are blocked from this machine (`curl ... api.crossref.org/works/10.1515/jci-2024-0025` returned
`CONNECT tunnel failed, response 403`). Source locators are judged against `X90-sources.md` only.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| 2.1 identification of Psi and Psi_2 under A1-A3 (Psi_2 needs only A2) | holds (sources §1) |
| 2.2 pointwise Lemma 2: Q(1,W,a) = Qt + Pi(0\|W,a) tau_S, tau_1 = tau_A - tau#; controls-only drops tau_S(W,1) | holds (checked algebraically) |
| 2.3 beta_A = I_A^{-1} E[g(1-g) phi tau_A], beta_S analogue, Psi_w and Psi_2,w | holds (Qt - theta = (A-g) tau_A; Q - Qt = (S-Pi) tau_S) |
| 2.3 "tau_A in span(phi) and tau_S in span(psi) gives Psi_w = Psi" | holds as a sufficient condition; it is far from necessary (B1) |
| 2.4 D_A, D_# (Lemma 5, Lemma 8 form, C with pooled g) | holds. Pi-component re-derived: the derivative of E_W[Pi(0\|W,a) f] in the law of S given (W,A) is -I(A=a)/g(a\|W) f (S-Pi) |
| 2.4 D_2 for Psi_2, including the pi(W)/p factor and the p-estimation term | holds. S h/p - E[Sh]/p - Psi_2 (S-p)/p = S(h - Psi_2)/p. Matches atmle's form in SR(4) |
| 2.4 Neyman orthogonality of the beta_A equation in (g, theta) and of the beta_S equation in (Pi, Qt) | holds. d/dPi = -E[dPi psi E(r_S\|W,A)] + E[dPi psi psi'b E(S-Pi\|W,A)] = 0 since E(r_S\|W,A) = 0; likewise for g. No saturation needed |
| 2.5 logistic Pi submodel has score C(S - Pi) at e = 0 | holds |
| 2.5 atmle's two-epsilon weighted step solves the combined score | holds (each arm's score is zeroed, so their signed sum is) |
| 2.5 remainder is a sum of products; not the linear-remainder pattern | holds. No regression on an estimated index; beta_A bias at (g, theta) = E[dg dtheta phi] - E[dg^2 phi phi'b], Pi part = E_W[sum_a s_a (Pi0 - Pi)(1 - g0/g) f]. Nit N2 on the stated form |
| 2.5 CV form vs SR(1): training-only nuisances and selection, validation refit, pooled epsilon (option b), fold-average estimate, SE sqrt((1/V) sum sigma_v^2 / n) | holds, with M2 (V = 2) and N3 (attribution of the refit) |
| 2.5 pair-excluded nuisances for selection read only T_v | holds for V >= 3; undefined for V = 2 (M2) |
| 2.7 shipped missing-outcome TMLE with Delta = S targets Psi; clever covariate equals Lemma 1's Y-weight | holds. g(A\|W) P(S=1\|A,W) = P(A, S=1\|W) = pi(W) g(A\|S=1,W); `point-treatment-tmle.md:103-125` defines the target as E{m(X)} with m = E(Y\|Delta=1,X) |
| 2.8 App B's literal IPCW form leaves a term linear in the g^Delta error | holds. P0 of the IPCW score at g^Delta_n adds E[(A-g) phi (g^Delta_0/g^Delta_n - 1)(Q - theta - (A-g) phi'b)], first order |
| 2.8 augmented form leaves only (g^Delta - g^Delta_0)(Q - Q0) products; it is the AIPW map of the full-data IF | holds |
| 2.8 external missingness may depend on Y | holds. E[Delta Y/g^Delta \| S=0,W,A] = E[Y \| S=0,W,A,Delta=1] for any mechanism, and Lemma 2 is algebraic in Q(0, .) |
| 3.1 to 3.5 anchors: `crossfit.py:155` (`fold_strata_refusal` at :156), `_inference_status.py:57,156`, `study.py:182,440,1729,3999,4097,4194,4740`, `causal_data.py:229,335,1398`, `methods.py:1648`, `crossfit.py:1210,1273`, `_l1_logistic.py:204 kkt_residual`, `serialize.py:188,246`, `assessment.py:317`, `test_registry.py:568` (EVIDENCE path), `repeated_sizing.py:725`, `property_verdicts.py:99` (`power_cell_pass_probability`), `capabilities.md:73-75` | all opened; each points at the named object (off by one or two lines at most). `available_methods` starts at `study.py:4250`, not 4320; the cited range is its body |
| 3.5 structural capability entries at `assessment.py:493-571` | holds (the structural rows run from about :494 to :580) |
| 5 truths Psi = Psi_2 = 1.5 in (a), (b), positivity law; 4.2 in (c), (d) | holds (SR(5)); contradicts the plan's own A3 row (B2) |
| 0 / 2.x source locators (Sec 2.1-2.5, Lemmas 1-8, Sec 6 Thm 1, Sec 7 Alg 1 lines 14, 15, 18, App B, App C Thm 2, ref [9] v2 Thms 3, 5, 6, 10, Example 5) | each says what the plan says, per `X90-sources.md`. Publication status contradicts `docs/references.md` (M4) |
| 2.6 the new shown status fits `StatusRecord` | holds in shape; the registry test needs more fields than the plan names (m5) |
| separate result family `augmented_trial` rather than `TMLEResult` | right call; plan underspecifies the wiring (M3) |

## Findings

### B1 (blocker). The bias-outside-the-model cells and controls K2 and K4 cannot fail on the App B laws

**Evidence.** The projection bias Psi_w(P0) - Psi(P0) is a product of two approximation errors,
not the tau_A or tau_S error alone. For Psi~: since w (proj tau - tau) is orthogonal to span(phi)
under the weight w = g(1-g), Psi~_w - Psi~ = E[w (proj tau - tau)(1/w - Proj_w(1/w))]. Psi# has
the same form with its own representer. This is the shape of ref [9] Theorem 4 (SR(7)). On the
App B laws, S is independent of W, the external treatment depends on W1 only, and g(1-g) and
Pi(1-Pi) are nearly constant. So the representer is almost in every span, including the
intercept alone, and the bias vanishes whatever the dictionary.

`proj_bias.py` (10^6-draw panel, population projections) gives, with a main-terms dictionary:

```text
law=c p=0.5 n=2000 dict=main       Psi_w-Psi=-0.0000 ... bias/SE_regTMLE=-0.00
law=d p=0.5 n=2000 dict=main       Psi_w-Psi=-0.0001 ... bias/SE_regTMLE=-0.00
law=d p=0.25 n=4000 dict=main      Psi_w-Psi=-0.0001 ... bias/SE_regTMLE=-0.00
```

`proj_bias3.py` (4x10^5 draws) gives, even with an **intercept-only** working model:

```text
(c) App B   p=0.50 Psi_w-Psi=-0.0023 bias/(Lemma-1 SE at n=4000)=-0.05
(d) App B   p=0.50 Psi_w-Psi=+0.0047 bias/(Lemma-1 SE at n=4000)=+0.10
(x) S, ext A strong in W2; B step in W2  p=0.42 min pi=0.047 Psi_w-Psi=-0.0547 bias/SE=-0.73 (intercept-only), -0.0234, -0.31 (main terms)
```

Consequences:

- K2 ("main-terms dictionary on (d): Psi coverage fails") has power near the nominal 0.05.
- K4 ("|bias for Psi|/SE grows with n" on A2d) has nothing to grow.
- A2c and A2d cannot separate the two truths. The roadmap acceptance ("a bias outside" the
  working model) is not met.
- The source read's note (§4, "the bias between them is exactly what the paper's scenarios (c),
  (d) probe") is wrong for any fixed dictionary.

**Remediation.**

1. Design a separating law. Make g(1|W), Pi(1|W,a) and Pi(0|W,a)/g(a|W) vary strongly with the
   same covariate as a non-span bias term: S and the external A both steep in W2, near the
   enrollment-positivity edge, with a step or kink bias in W2. Law (x) above is a starting point
   and is still too weak.
2. In the design test, compute Psi_w(P0) - Psi for K2's dictionary, and for the default
   dictionary at the model the pilot selects. Require |bias| / SE_eff >= 3 at K2's n, using the
   A-TMLE's own SE from the pilot, not the Lemma 1 SE. That gives coverage-failure power of at
   least 0.9, computed before declaration.
3. Run K4 on that law.
4. Keep A2c and A2d as the paper's scenarios, labelled "bias outside the span but projection bias
   below 0.1 SE (computed)". Do not present them as the bias-outside cells.
5. Add the product form of the projection bias to section 2.3 and to the contract page. It is
   also the honest reading of the status (`working_model_projection`): Psi_w = Psi when either
   the tau or the representer lies in the span.

### B2 (blocker). The Psi_2 gate is blind to the averaging population

**Evidence.**

- Plan line 375 says Psi = Psi_2 = 1.5 in the positivity law. Line 389 says the same law has
  "Psi != Psi_2".
- SR(5): in S = 1 the effect is the constant A coefficient on every App B law, so Psi = Psi_2 on
  all of them.
- P2 runs on A1b (S independent of W, so pi(W)/p = 1) and A3 (constant effect).
- So a Psi_2 estimator that averages over the pooled W, drops the pi(W)/p factor, or reports Psi
  under the Psi_2 key covers 1.5 just as well. A gate that passes for the wrong reason is a
  blocker.

**Remediation.**

- Give the P2 law a heterogeneous trial effect, for example Y += gamma A W1 or A sin(2 W1), with
  S depending on W. Size gamma so that |Psi - Psi_2| >= 3 SE at the P2 n, computed by quadrature
  in the design test.
- Add a mutation control: the Psi_2 path with S/p replaced by 1, or with the pi(W)/p factor
  dropped from C and D_2. It must fail with power of at least 0.9.
- Fix line 389.

### M1 (major). The default dictionary is rank-deficient by construction and silently degenerate on binary covariates

**Evidence.** `spline_check.py` (sklearn 1.9.1):

```text
include_bias=True: columns=9 rank=7
include_bias=False: columns=8 rank=7
binary column: ok, columns 7 rank 2
```

- A cubic B-spline basis spans the linear function. So [1, standardized W_j, B-splines of W_j] is
  collinear for every covariate. Adding `include_bias=True` adds the partition of unity as well.
- On a binary column, quantile knots collapse. sklearn raises nothing and returns 7 columns of
  rank 2 with the intercept.
- "Constant columns dropped" (3.3) catches neither case. Section 3.4 step 3 then raises
  `CapabilityError` on a rank-deficient refit. That happens on any trial with a sex indicator,
  and whenever the lasso keeps a main term together with its splines.
- Also, psi(W, A) = [1, A, phi(W), A phi(W)] with phi_0 = 1 duplicates 1 and A (m9).

**Remediation.**

- Per covariate, use B-splines with `include_bias=False` and no separate main term. Or keep the
  main term and drop one spline column so the span is unchanged.
- Give a covariate with fewer than (knots + degree) distinct values indicator columns, minus a
  reference level, instead of splines.
- Drop exactly collinear columns before the lasso with a pivoted QR on the selection rows, and
  record what was dropped.
- Build psi from phi without its constant.
- Add a unit test on a frame with a binary and a three-level covariate showing the full
  dictionary has full column rank.

### M2 (major). CV-form fold count, the pair scheme at V = 2, and the refit cap are undeclared for the studies

**Evidence.**

- Step 2's pair-excluded nuisances, for a row of fold u, use the folds other than u and v. At V = 2
  that set is empty. The section 1 refusal nevertheless says "Use n_folds of 2 or more".
- `CrossFitting.n_folds` defaults to 10 (`methods.py:583`). At
  n = 2,000 that leaves |V_v| = 200, so the plan's cap |V_v|/10 is 20 columns. The bias
  dictionary has about 2 + 2 x 27 = 56 columns for three covariates.
- Section 5 names no V. It does not say what a replicate whose refit raises `CapabilityError`
  counts as, so a study could silently drop the hardest replicates.

**Remediation.**

- Require V >= 3 for `form="cv"`, or fit the selection nuisances by inner cross-fitting inside
  T_v on `learner_folds`. Fix the refusal text either way.
- Declare V per study cell.
- Have the pilot measure the refusal rate.
- Declare before the run that a refused replicate counts as a non-covering, failed replicate. It
  is reported, never dropped.
- If the pilot refusal rate is above about 1%, choose V or the cap from the source's condition
  ("n/V large enough"), not from study time.

### M3 (major). Separate result family: right, but the plan wires only two of the family branches

**Evidence.** Reusing `TMLEResult` (`estimators/base.py:466`, `assessment_family = "point"` at
:610) would hand the result to every point-family sensitivity tool. It also carries
`data: CausalData`, `config: TMLEConfig` and `repeats`, none of which describe this fit. Point
consumers include `evalue.py:539`, `omitted_variable.py:345`, `missingness.py:129` and
`_parameters.py:166`. So a new family is the right call, as `"structural"` did for
`StructuralNestedMeanResult` (`longitudinal/structural.py:2117`).

The code treats any family that is not `"longitudinal"` or `"structural"` as point, and reads
`result.data` and `result.config`:

- `sensitivity/marginal.py:341-350`
- `assessment.py:4414-4417` (`_declared`, which returns `_STRUCTURAL_SENSITIVITY` for structural
  only)
- `assessment.py:1486-1499` (`replayability`)
- `validation/_interpretation.py:265-267`

`tests/unit/test_assessment_contract.py:261-282` fixes the family set to
`{"point", "longitudinal", "structural"}` and requires the six operations `support`,
`nuisance_models`, `score_equations`, `corrections`, `truncation_curve` and `refute` for each.
Section 3.5 names only `_FAMILY_METHODS` and a diagnostics table in non-matching vocabulary
("overlap, omitted-variable bounds, E-value, ... bootstrap").

**Remediation.**

- List each family branch above and add an explicit `augmented_trial` branch to each: a
  sensitivity table modelled on `_STRUCTURAL_SENSITIVITY`, a `replayability` record and the
  interpretation branch.
- Map the six diagnostic operations. `score_equations` can be available: the fit solves
  P_n U_A = P_n U_S = P_n C(S - Pi*) = 0.
- Update the contract test.
- Add a test, parametrized over every public sensitivity and validation entry point, that an
  `AdaptiveTMLEResult` is refused with a reason and never reaches point code. Add a mutation in
  which the family falls through to `"point"`, which must fail that test.

### M4 (major). Publication status, and an unread source that reports undercoverage

**Evidence.** `docs/references.md:1136-1145` at `b7e799cb` (added by PR #493, 2026-10-24) lists
"van der Laan, Qiu, Tarp & van der Laan (2026), ... *Journal of Causal Inference* 14:20240025,
DOI 10.1515/jci-2024-0025". The plan and `X90-sources.md` say "preprint, no journal". The brief
requires citing the published DOI version with read locators, and warns that preprint and
published section numbers differ.

The same file lists Karim (2026), arXiv:2607.02787, which "reports undercoverage for
selection-unaware standard errors" for A-TMLE in this RCT-augmentation setting. That bears
directly on `form="pooled"` (F1) and on the Algorithm 1 Wald interval. The plan does not mention
it. I could not verify either entry (DOI lookup blocked).

**Remediation.**

- Settle the status: read the JCI version and re-check every locator, App C above all, or record
  why references.md is wrong and fix it in this row.
- Read Karim (2026) and state its implication.
- If it reports undercoverage of the pooled form, declare before the run that a red F1 is the
  predicted selection term, read under the brief's red-cell rule. Consider whether `form="pooled"`
  should carry a withholding status, or ship at all, rather than `working_model_projection`.
- Section 6 should edit the existing references.md entry rather than add one.

### M5 (major). The truth-panel computation is unbudgeted and its use of fold transformers is unstated

**Evidence.** `panel_time.py`, one thread:

```text
features (1000000, 25) build 2.10s; one 20-col weighted Gram 0.68s; RAM of P 0.20 GB
```

Each fold needs phi on the panel, psi at a = 0 and a = 1, and about four weighted Grams and
right-hand sides. That is about 5 s per fold, or 25-50 s per replicate at V = 5-10, against the
plan's "about 3 s per CV fit". The truth cost would be about 10 times the fit budget, and the
budget section omits it.

Separately, data-learned quantile knots and standardization do not break the truth, because App C
lets M_{w,n,v} be any function of T_v. But that holds only if the panel is transformed by **each
fold's fitted transformer**: knots and means from T_v, or from all rows for `form="pooled"`.
Refitting the transformer on the panel gives a different span. Standardization matters too:
centring changes the span of a product column selected without its main terms. The plan says
only "the replicate's selected columns".

**Remediation.**

- State that each fold stores its fitted transformer and selected column indices, and that the
  truth applies them to the panel.
- Replace the 10^6 Monte Carlo panel with tensor Gauss-Legendre quadrature on the U(0,1)^3 laws,
  with a node break at W2 = 0.5 for law (c), or Gauss-Hermite for (a) and (b). Or use a smaller
  panel whose error is measured by halving.
- Put the truth cost in the pilot's seconds per replicate before sizing the run.

### M6 (major). Binomial outcomes ship without a study cell

**Evidence.** Section 1 item 1 ships "gaussian and binomial outcomes". Every section 5 law is
gaussian.

**Remediation.** Add one binomial cell (Psi coverage and SE ratio, with bias inside the default
span) sized from the pilot, or refuse binomial in this row with a pre-fit refusal.

### Minor

- **m1. Remainder-slope tests must perturb jointly.** With only g^Delta perturbed, the augmented
  remainder is identically 0, because the product with (Q - Q0) is zero, and the log-log slope is
  undefined. The same holds for theta alone, Qt alone, or Q alone.
  Fix: perturb (g^Delta, Q), (g, theta) and (Pi, Qt) along one t. Replace "uses g in place of
  Pi's clever covariate denominator" with an exact mutation: g(a|S=1,W) in place of pooled
  g(a|W) in C. That has slope 1 because the external arm share differs in F.
- **m2. MAR wording.** The plan's MAR is Y independent of Delta given (S=1, W, A). App B as
  transcribed (sources §3) is (Y1, Y0) independent of Delta given (W, S=1). Neither implies the
  other once Delta depends on A. Say which one the design prints, and that it differs from App B.
- **m3. Option refusals are listed, not enforced as a rule.** Unlisted fields include `q_bounds`,
  `algorithm`, `submodel_alpha`, `target_weights`, `step_size`, `max_iter`, `tol`, `step_search`,
  `iterate`, `ratio_trim`, `nuisance_bound`, `n_bootstrap`, `bootstrap_resampling`,
  `n_multiplier`, `split_plan`, `screen_treatment`, `screen_threshold`, `min_retain`, and the
  intermediate, pseudo and censoring learners (`methods.py:526-760`, `ModelSpec` at :422).
  Fix: an allowlist (refuse every field outside the used set) and a test that enumerates
  `dataclasses.fields`.
- **m4. Method catalog.** `available_methods` (`study.py:4250-4380`) builds one record list for
  every design. The plan must say whether `atmle` appears on `PointTreatment` (unavailable, with
  a redirect to the new design) and what the trial design's default `method=` is. It must also
  update `_summary/vocabulary.py:186-209` (`METHOD_NAMES`, `METHOD_SHORT_NAMES`),
  `tests/unit/test_capability_row_predicates.py:2236-2259` and
  `tests/unit/test_causal_study.py:948-957`.
- **m5. Status registration and doc list.** `tests/unit/test_inference_status_registry.py` needs:
  - `reason` containing "<F id> in docs/roadmap.md", and `assessment_note` containing "<F id> in
    the roadmap";
  - a roadmap heading for the F id (:93-99);
  - a row in the `inference.md` "Inference status" table in precedence order (:155-174);
  - the `PRECEDENCE` and `SHOWN` tuples (:42-57);
  - every `StatusRecord` field: `bootstrap_note`, `diagnostic_noun`, `alternative` and `code`
    (`_inference_status.py:156-223`).

  Add `docs/technical-reference/inference.md`, `docs/api/methods.md`, `docs/api/estimands.md`,
  `docs/api/results-assessment.md` and `docs/examples/index.md` to section 6. "transport" appears
  in `capabilities.md:73-75`, `architecture-invariants.md:176-178`, `scope-and-refusals.md` and
  `point-treatment-tmle.md`. X90 is not transport, so those sentences stay, but
  `capabilities.md` needs the new row.
- **m6. K3 power.** With a near-correct parametric Pi, dropping the Pi step changes the variance
  (conservative SE), not the bias. The design test must compute the expected SE ratio under the
  mutation (var D against var of D minus the projection of C(S - Pi) on the Pi model's score) and
  show that the SE-ratio rule rejects with probability of at least 0.9.
- **m7. Efficiency gate.** "Margin set from the pilot" invites tuning. Declare the contrast (RMSE
  ratio below 1) before the pilot. Let the pilot size R only, through `power_cell_pass_probability`.
- **m8. Lasso scaling for parity.** cv.glmnet with weights (A - g)^2 standardizes phi by its
  weighted SD, not the columns of (A - g) phi. Frisch-Waugh partialling must keep the original
  column scales in the penalty, or the selected sets differ from atmle at equal lambda. State the
  scaling.
- **m9.** psi = [1, A, phi(W), A phi(W)] with phi_0 = 1 repeats 1 and A. Use phi without its
  constant (see M1).
- **m10. Controls-only detection.** "Detected from the data" needs a rule for a handful of external
  treated rows. Pi(0|W,1) is then near 0 and the A columns of psi are barely identified. Give a
  floor or a warning.
- **m11. Psi_2 in the CV form.** Say whether p and pi are per validation fold or pooled.

### Nits

- **N1.** "Efficient influence functions" (2.4): D_w is the nonparametric influence function. The
  model knows the trial randomization, and D_w is not orthogonal to its scores, so it is a
  gradient and the estimator's influence function, not that model's EIF. Say so.
- **N2.** The remainder term (g - g0)^2 tau_A is (g - g0)^2 beta_A'phi, and likewise for Pi. Also,
  App B's IPCW term is plain non-orthogonality rather than the index pattern of
  LINEAR-REMAINDER-AUDIT.md; the conclusion is unchanged.
- **N3.** Step 3 of the CV form refits beta on V_v with T_v's nuisances. That is a per-fold
  targeting of the beta directions (SR(1) step 4(a)) more than step 5's full MLE "not using an
  initial estimator". Cite it that way.
- **N4.** The stopping rule sd/(sqrt(n) log n) is 10^4 times looser than atmle's
  1e-4 sd/(sqrt(n) log n) (SR(6)). Name it among the comparator differences.

## Checks with no finding

- K1 (naive pooled TMLE on (b)) can fail. Psi# = +0.100 at p = 0.5 and +0.059 at p = 0.25
  (`proj_bias.log`), so the naive bias is about 2 SE at n = 2,000. The design test must still
  compute its power.
- A5's MNAR external mechanism leaves Psi = 1.5 (see 2.8 above).
- The fold-role spy test, the Lemma 1 reduction test and the controls-only mutation are sound.
- The finite law F (W in {0,1,2} x {0,1}, S depending on W, external arm share differing) makes
  every D_w and D_2 component nonzero at a non-saturated dictionary. Saturation is not needed for
  m_A'U_A or m_S'U_S to be nonzero, and S depending on W makes pi(W)/p non-constant. The default
  spline dictionary cannot be used on F (M1), so the test must declare its own dictionary, for
  example [1, W1, W2] and psi = [1, A, W1, W2, A W1].

## Answers to Q1-Q7

- **Q1.** `TrialWithExternalData`: agree.
- **Q2.** `population` required: agree. The two targets differ exactly when the trial effect is
  heterogeneous and S depends on W (B2).
- **Q3.** Ship Psi_2: agree. D_2 re-derived above and matches atmle's form. The ship is
  conditional on B2's separating law and mutation.
- **Q4.** Detect external arms from the data: agree, with m10's floor.
- **Q5.** Missing outcomes in the augmented form: agree. The IPCW defect and the MNAR-external
  claim both check out. Fix m1 and m2.
- **Q6.** New future-investigation F id: agree. It must be a `docs/roadmap.md` heading that stays
  after X90 leaves, and the record must meet m5.
- **Q7.** Spline plus pairwise dictionary: agree on richness, but not as specified (M1). Note from
  B1 that the projection bias is second order in (representer error) x (tau error). A small
  dictionary is therefore less dangerous on smooth, overlapping laws than Q7 implies, and more
  dangerous near the positivity edge.

## Scratch files cited

`/tmp/claude-0/x90-review/proj_bias.py` and `proj_bias.log`, `proj_bias3.py` and
`proj_bias3.log`, `spline_check.py` and `spline_check.log`, `panel_time.py` and `panel_time.log`.
All were run with `/home/user/cleverly-tmle/.venv/bin/python -I <script> > <log> 2>&1`, exit 0.
`proj_bias2.py` and its log (intermediate variants, all biases below 0.07 SE) are also kept.
