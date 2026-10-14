# X40 plan review, rev 2

**Verdict: amend then implement.** Rev 2 closes the rev 1 blocker and six of the eight majors (M2,
M4, M5, M6, M7, M8). Two closures are incomplete, and each is a new major below: M1's tie check
(N1, N2) and M3's construction (N3). All three amendments are small, and none of them reopens the
design. Steps A and B can start now. N1 and N2 must land before step C, and N3 before step E.

| severity | count |
| --- | ---: |
| blocker | 0 |
| major | 3 |
| minor | 7 |
| nit | 1 |

Reviewer: focused re-review, 2026-10-14. Plan rev 2 in `X40-plan.md`; erratum notes in
`X40-erratum-notes.md`. Code at cleverly-tmle `bb7a0ce`. I re-ran every rev 2 probe from a copy in
`reviews/x40/review-rev2/`, with the command
`/home/claude/cleverly-tmle/.venv/bin/python -I <script>.py > <script>.log`. Each log is
byte-identical to the planner's in `reviews/x40/rev2/` (`diff -q`): `lawB2`, `lawP2`,
`lawP_wrong`, `pilot_rev2`, and `lawQ` (2.5 min). One new probe of my own is
`clf_misspec.py`, described under M8.

---

## 1. Closure of the rev 1 blocker and majors

| rev 1 finding | rev 2 disposition | closed? | evidence |
| --- | --- | --- | --- |
| B1: existence condition; closed forms wrong at atom nodes | full condition `P^d ≪ P` (2.3); R-b3; one lowered mixed ratio for every branch kind; closed forms kept at no-atom nodes; T-b5, T-b6, M-b5 | **closed** | 2.3 checked below (section 2) |
| M1: undeclared atoms | R-b4 tie check, share > `_TIE_EXCESS` (1%) and ≥ 20 rows | **not closed** | the rule misses the realistic case and conflicts with the exact oracles: N1, N2 |
| M2: T-e4 blind on the discrete oracle | T-e4 on continuous law Q, a pathwise identity along tilts | **closed** | `lawQ.log`: `SD(term)/SD(D_Φ)` = 0.2457/0.3251 = 0.756 and 0.1182/0.3658 = 0.323, above the 0.1 floor |
| M3: full-sample θ in the training nuisances | construction (i); the review's `O_P(1/n)` corrected to `O_P(n^-1/2)` | **partly closed** | the correction is right; the ratio half of the argument is not: N3 |
| M4: R-e2 false for a linear quantile regression | (e2) extended (pseudo-true β, Z-estimator curve, Powell's J, vector derivative) | **closed** | section 2 |
| M5: controls cannot fail on law P | (e1)/(e2) cells moved to law Q; derived controls read by the shipped "below" rule | **closed** | `lawQ.log` reproduced: control SE ratio 0.612 and 0.832. At R = 2,000, `s = 1.0692 · 0.832/√4000 = 0.0141`, so P(99% interval below 0.93) = Φ((0.93 − 0.832 − 2.576 · 0.0141)/0.0141) = Φ(4.4) ≈ 1.000. The 2.4 identity `(1/V) Σ_v P_{T_v} IF = P_n IF` at equal folds is exact. So "(e1) scored on Ψ_0 has the ratio SD(D_Φ)/SD(D_Ψ)" holds |
| M6: R too small; no pilot | pilots of 3,000 per arm (S1) and 2,000 per arm (S2); shared pilot-mean term in the rule | **closed** | `pilot_rev2.log` reproduced: S1 at 3,000 per arm gives R = 6,000 / 6,400 / 8,000 at m = 1.000 / 1.005 / 1.010; S2 (16 arms) at 2,000 per arm gives 6,000 / 6,800 / 8,400. The cost argument also holds: S1 at 2,000 per arm needs R = 8,400 to 12,400, and pilot plus run is about 40 CPU-h against 35 CPU-h at 3,000 per arm |
| M7: laws miss their own assertions | laws B, B' and P retuned; W1 truncated; SD stated | **closed** | `lawB2.log`: P2 binding share 0.245 and 0.255; P4 overlap 0.579 and 0.571; P5 preimage 0.270; p(h) in [0.130, 0.378]; outcome bounds [0.060, 0.899] (exact on the bounded box). `lawP2.log`: up-12% binding 0.195 to 0.204, down-15% floor 0.176 to 0.189 at every node t = 1 to 5 |
| M8: learned positives and controls undesigned | learners declared; 320-bin density; 2,000-draw screen; `classifier_split` by bias with a learner pilot; ratio-necessity pairs at τ = 3, 5 | **closed** | `lawP_wrong.log` reproduced: a wrong-GLM bias of +0.0961 (4.6 SE) at τ = 3 and +0.1281 (3.9 SE) at τ = 5. The probe's claim that a unit-ratio TMLE equals the wrong-GLM plug-in is right: the intercept already solves the unit-covariate score. My probe `clf_misspec.py` asks whether the declared degree-2 classifier is misspecified on law P's capped ratio, which would make the DR positive and the declared necessity arms biased. It is not: relative L2 ratio error 0.030; region means 0.784 against 0.781 (shifted) and 2.325 against 2.326 (held); DR bias under the wrong GLM −0.0006 = **0.04 SE**, against a wrong plug-in bias of 3.9 SE (`clf_misspec.log`, τ = 1, 2 × 200k stacked rows) |

---

## 2. New theory in rev 2

| item | verdict |
| --- | --- |
| Existence: `r` exists iff `P^d(·\|h) ≪ P(·\|h)`, split into (1) every atom of P^d a declared atom with `p_k > 0` (collapse targets and atom images) and (2) the continuous part of P^d absolutely continuous against the continuous part of P | **correct.** For maps built from smooth invertible pieces, collapse pieces and an atom map, P^d's atoms arise only from collapses and atom images, and its absolutely continuous part comes only from the smooth pieces. So (1) and (2) are necessary and sufficient. A smooth image through an atom location has measure zero, so it needs no refusal. Condition (2) relies on JASA Assumption 1 when no `Support` is declared; `evidence.md` already lists "a wrong declared support" as unseen |
| The mixed ratio at an atom, `[(1 − Σp) ∫_{C_k} f + Σ_{j: α(a_j) = a_k} p_j] / p_k`, and elsewhere Equation (3) over `(1 − Σp) f` | **correct.** The continuous part receives no atom mass, because atoms map only to atoms, so `(1 − Σp)` cancels off the atoms |
| One lowered form for every branch kind | **correct.** A capped `Shift` lowers to a moved piece and a held identity piece, with the atom map `a ↦ a + δ` if `a + δ ≤ c`, else `a`, which matches `Shift.apply` (`policy.py:224-235`). A `Randomizer` gives `g^d = Σ π_j g^{d_j}`, so `r = Σ π_j r_j`. Checking each branch with π_j > 0 is right, because an atom image off the atom set in any such branch gives P^d an atom of mass `π_j p_k` that P lacks. T-b6 (lowered form equals the closed form to 1e-12 at no-atom nodes) guards T-r1. Nit n1 below |
| R-b4 thresholds (1%, 20 rows) | **insufficient**: N1. It also conflicts with the planned exact witnesses: N2 |
| M3: `θ^{(−k)} − θ_n = O_P(n^-1/2)` | **correct**, and my rev 1 `O_P(1/n)` was wrong. `θ^{(−k)} − θ_n = (P_{T_k} − P_n) IF + o_P = (1/V)(P_{T_k} − P_{V_k}) IF + o_P = O_P(n^-1/2)` |
| M3: "the perturbation enters the remainder only multiplied by the other nuisance's error, so it is o_P(n^-1/2) whenever both nuisances are consistent" | **true for the regression, false as stated for the ratio**: N3 |
| (e2) for `LinearQuantileRegression`: pseudo-true β solving `E[H̃(q − F(β'H̃\|H)) \| at risk] = 0`; `IF = J^{-1} H̃ (q − 1{A ≤ β'H̃}) 1{at risk}/π`; `J = E[f(β'H̃\|H) H̃H̃' \| at risk]`; Powell's kernel J; vector derivative `E[W g(e(H)\|H) \|e'\| {m(c(H)) − m(e(H))} H̃]` | **correct, built from standard steps, and free of a linear remainder.** The check-loss Z-estimator curve holds under misspecification when f is continuous and positive at the boundary and J is nonsingular. I differentiated the derivative from `Φ = E[∫_{a≤e(H)} m(a+δ) g + ∫_{a>e(H)} m(a) g]`, and `∂e/∂β = H̃·\|e'\|` matches the plan's product. `lawQ.log`'s pseudo-true β equals the generating coefficients, (0, 0.499) and (−0.0006, 0.2985, 0.5982, 0.3977), as it should for a correctly specified median. No regression conditions on `β_n'H̃`: the boundary enters only the map, and the map enters through a finite-dimensional delta method. Powell's J and the kernel `∂Φ_n` enter only the variance, so consistency suffices (minor m5 asks for the finite-sample size). Source: m3 |
| (e1): the per-fold validation fluctuation is recorded as this plan's derivation | correct as stated (2.4) |

---

## 3. Findings

### N1 (major). R-b4's per-value 1% share misses the realistic undeclared-atom case

**Evidence.** R-b4 refuses a value only when it holds more than 1% of the at-risk rows and at least
20 rows (1.2; 2.3). Take a price recorded on 50 list points, each with 0.8% of the rows. Then 40% of
the mass sits on atoms, no single value passes 1%, and R-b4 is silent at every n. This is
arithmetic, not a simulation: 50 × 0.008 = 0.40, and 0.008 < 0.01. A `Shift(0.5)` that moves list
prices off the list then gives a ratio of no law on 40% of the rows. That is condition 1 of 2.3
broken silently, the exact failure M1 named. X42's pricing tutorial is that application.

The absolute share also fails the other way. One value carrying 0.5% of the mass is a real atom
that never trips the check at n = 10^5 (500 rows, 0.5%). The ratio is then wrong on 0.5% of the
rows, so the bias does not shrink with n while the interval does.

R-b4 also runs at every continuous node, including nodes where every plan is the natural course or
an identity piece. There the ratio is exactly 1 whatever the atoms, so the refusal is not needed.

**Remediation.**
1. Detect an atom by its excess over the local density, not by an absolute share. Flag a value v
   when `count(v) ≥ 20` and `count(v) ≥ K × ` the median count of the distinct values within a
   window around v (or the binned-density mass at the recording resolution), with K declared (for
   example 5).
2. Also refuse when the flagged values together hold more than 1% of the rows.
3. Keep the recording-resolution case passing: a dose rounded to 0.01 on a range of 6 at n = 10^5
   has flat counts, so nothing is flagged.
4. Run R-b4 only at nodes where some branch moves a dose.
5. Witnesses: the 50-point list-price law is refused, the rounded dose passes at n = 2,000 and
   10^5, and M-b6 on the list-price law misses the declared-atom oracle by more than `CAUGHT`.

### N2 (major). R-b4 makes the central (b) witness impossible at the fit level, and it repurposes the X12 tests

**Evidence.** T-b1 is the main witness of part (b). It needs the exact estimate and curve on "a
mixed atom law on a geometric grid" (4 preamble, oracle (ii)), through `LTMLE.fit`, `SDR.fit` and
`TMLE.fit`, on the density route. The continuous part of a grid oracle is itself a few grid points,
each holding at least 1/8 of the rows (`discrete_law_longitudinal_mtp.py:18-50`), so R-b4 refuses
them. Declaring them as atoms, as rev 2 does for the X12 tests (4 preamble), removes the continuous
part. T-b1 would then test an all-atom node, with no binned density and no Equation (3) beside an
atom, so the mixed ratio that (b) adds would have no exact fit-level witness.

The same move turns six shipped exact tests from the binned-density route into the discrete-formula
route. T-r1 still guards the binned route through the committed studies, and T-b7 guards it at the
density layer. But the fit-level exact check of the binned path is lost, and the binned path is the
one X40 edits.

**Remediation.** Give R-b4 a private seam that exact-law tests disable through `monkeypatch`, for
example a module constant read by the check. Keep the X12 tests and T-b1 on the continuous route
with the seam off. Witness the check itself on its own laws (N1). Record the seam in
`X40-progress.md` as test-only, and add a test that the public API cannot reach it.

### N3 (major). The M3 argument holds for the regression but not for the ratio

**Evidence.** 2.5 says that `m_0(·; θ) − m_0(·; θ')` is O(‖θ − θ'‖) in L2, and that "the same holds
for the ratio". The first part is right: the map moves on a band of width O(Δ), and the regression
integrates over it. The second part is wrong. A capped ratio carries the indicators `1{a ≤ c}` and
`1{a > e}` (`_shift_ratio`, `policy.py:829-831`; `ratio()` in `lawQ.py`), so `r(·; θ) − r(·; θ')`
is O(1) on a band of probability O(Δ). That is O(Δ) in L1 but O(Δ^{1/2}) in L2. With
`Δ = O_P(n^-1/2)`, the ratio shift is `O_P(n^-1/4)` in L2. Its product with the regression error
is then bounded in one of two ways:
- by `‖r-shift‖_1 · ‖m − m_0‖_∞ = O_P(n^-1/2) · o_P(1)`, which needs sup-norm consistency of m on
  the band;
- or by `O_P(n^-1/4) · ‖m − m_0‖_2`, which needs `‖m − m_0‖_2 = o_P(n^-1/4)`.

"Whenever both nuisances are consistent" is not enough for the interval. Also, no study cell runs
the cross-fitted (e2) construction: every (e2) cell on law Q is in sample ("Q, one" in the 5.3
table), so the new θ^{(−k)} device has only the fast-tier locality witness T-e7.

**Remediation.**
1. On the density route, evaluate fold k's ratio at θ_n. The density is fitted on T_k alone and the
   map is a finite-dimensional index, so the VC argument of 2.5's last bullet covers it, and no
   ratio shift arises.
2. On the classifier route (the stacked design depends on the map), keep θ^{(−k)}. State the
   condition `‖m − m_0‖_2 = o_P(n^-1/4)` (or sup-norm consistency of m near the boundary) in the
   (e2) contract and in `natural-extension-verdicts.md`.
3. Add a five-fold law-Q cell, `interval_calibration/population__dose_quantile__crossfit__tau2`,
   with its derived controls. Recompute R with 17 arms. At about 10 s per replicate it adds about
   19 CPU-h at R = 6,800.

### Minor

- **m1. (d) wording.** The LMTP-SI row says "every common cause of the dose at t and the next
  covariates". JASA Assumption 2 is `U_{A,t} ⊥ U_{L,t+1} | H_t`, and at the last node `L_{τ+1}` is
  Y. Write "the next covariates, which at the last node are the outcome". The MTP-effect row
  matches the erratum's wording ("exposure, outcome, and future covariates and exposures"). "A
  bounded ratio" is an estimation condition, not an identification one; keep it under
  `dr_condition`, not in the shared identification assumptions.
- **m2. The `references.md:1520-1524` rewrite** matches the erratum notes: only exchangeability
  changes, and consistency and positivity are unchanged. Two changes:
  - Add the locator: reproduced Section 2.2 "Identification", Assumption 2, pp. 365-367.
  - Say that the read was a relayed full read of PMC13155344 by a local session, so a later reader
    knows that no cloud session read it first-hand.

  "It does not change the targeting construction" is supported: the erratum corrects "only the
  identification assumptions", and the sequential-regression formula is unchanged.
- **m3. Q10 source.** Koenker (2005) Section 4.2 may not treat a misspecified quantile regression.
  The pseudo-true β and its J under misspecification are Angrist, Chernozhukov and Fernández-Val
  (2006), *Econometrica* 74(2), Theorem 3. Read whichever covers the misspecified case before
  citing it. Law Q's regression is correctly specified (pseudo-true equals the truth), so no cell
  exercises the pseudo-true claim. Add one misspecified feature set (`["W"]` at node 2) to T-e4's
  pathwise identity in the fast tier.
- **m4. Per-arm contingency.** The pilot rule's off-mean contingency (5.2 item 2) reads the pooled
  mean. One arm off by 0.04 inflates τ's upper bound and makes R infeasible for the whole family.
  Before pooling, screen each arm against a declared band. Diagnose an arm outside it individually,
  and move it to n = 4,000 or to `reporting`, before R is set for the rest.
- **m5. Kernel bias at n = 2,000.** On law Q the derivative term carries most of the curve's
  variance (`SD(term)` 0.2457 against `SD(D_Φ)` 0.3251, correlation 0.75), so a relative bias b in
  the kernel `∂Φ_n` or `f_t(θ)` moves the SE by a comparable fraction of b. The kernel expectation
  can be computed exactly by quadrature. The design test should report it at the declared
  bandwidth, and the plan should say before the pilot what happens if it exceeds 1% (for example an
  undersmoothed bandwidth). I did not compute it.
- **m6. T-e4 tilts.** Tilting the A_t and L_2 laws checks those score components only. Also tilt
  the W law, which moves both the dose quantile and β.
- **m7. Q11 budget.** I re-did the arithmetic: 16 arms ≈ 139 s per replicate (9 + 34 + 17 + 5 +
  4 + 20 + 50); pilot 77 CPU-h; run 263 CPU-h at R = 6,800; total 386 CPU-h. Every cell and pilot
  maps to a row part or an acceptance bullet:

  | cell or pilot | what it serves |
  | --- | --- |
  | oracle, learned-density and learned-classifier cells at τ = 2, 3, 5 | learned ratios with price feedback and several follow-up lengths |
  | revenue cell | (f) |
  | (e1) and (e2) cells | (e) |
  | cross-fitted cells | the shipped cross-fitted path under learned ratios |
  | pairs | the wrong-ratio controls |
  | learner screen | the declared selection rule |

  I recommend no cut. N3 adds one cell (about 19 CPU-h).

### Nit

- **n1.** The 2.3 lowering writes the moved piece of a capped `Shift` as `(−∞, c − δ)`. `apply`
  moves `a` when `a + δ ≤ c`, so the piece is `(−∞, c − δ]`. This has no effect on continuous mass,
  and the atom map already uses `≤`. Make the text match for T-b6.

---

## 4. Q9-Q11

| id | answer |
| --- | --- |
| Q9 | Agree: a margin-read `reporting` row labelled comparator evidence for the learning step, only once X31's M5 alignment check has landed |
| Q10 | Agree that (e2) for `LinearQuantileRegression` does not wait on a citation, because the Z-estimator and chain-rule steps are standard. Read and cite the source that covers the misspecified case (m3) |
| Q11 | Acceptable, and nothing in it is surplus (m7). It is about 405 CPU-h with the N3 cell. Splitting it across resumable cloud sessions is fine |
