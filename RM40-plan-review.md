# RM40 plan review (rev 1 + orchestrator decisions)

Reviewer: plan reviewer, 2026-10-08. Read: `AGENT-BRIEF.md`, `DRTMLE-dr-validity.md` and its
`_drdr_*` scripts, logs and raw rows, `RM40-plan.md` rev 1 with "Orchestrator decisions". Repo
read only through `git show origin/main:<path>` at `572501b8` (unchanged since the plan), plus
`origin/agent/beta-x15` (`124d8aaa`) and the archive tag `drtmle-validation-archive-2026-08`
where the plan touches them. Nothing in the repo or the plan was edited.

Reviewer probes (one process each, numpy/pandas only, under 300 MB, each under two minutes),
saved beside this file:

| script | what it computes |
| --- | --- |
| `_rm40rev_lawL.py` | law L truths, the Q-GLM limit, `L2(F)`, the predicted conservative SE ratios, the slow-g predictions, and the cubic-reduction variant. Independent code: Monte Carlo 1e6 draws plus Gauss-Hermite conditioning; shares nothing with `_drdr_predict.py` |
| `_rm40rev_finite.py` | a 4-cell exact law that shows which finite-support configuration exposes `R_{3,n}` and which does not (finding T3) |
| `_rm40rev_se.py` | SE ratios, bootstrap spreads, bias/SD and exits from the investigator's raw `_drdr_runs/*.csv` |

Severity scale: **Blocker** (the PR cannot meet its own acceptance as written), **Major** (a wrong
claim or design would ship, or a binding rule is missed), **Minor** (precision, wording, cost),
**Note**.

---

## 0. Summary

| # | severity | area | one line |
| --- | --- | --- | --- |
| T1 | Major | theory §2.2, §2.6 | the mirror H1 example "ḡ constant on the level sets of `Q̄_0`" is false; the correct condition is that `1/ḡ − 1/g_0` is a function of `Q̄_0` |
| T2 | Minor | theory §2.1, §2.3 | "linear" is right for `R_{3,n}`; the estimator-level consequence needs the fitted reduction to converge to `Q̄_{0,r}` (the paper's `R_{4,n}` premise), and "error at rate `r_n`" must mean the *bias* along `F/g_0`, not the stochastic error |
| T3 | Blocker (RM40a acceptance (d)) | fast witness §4 | the specified finite-law witness ties `ĝ` instead of `g_0`; on that law `R_{3,n} = 0` exactly and the test would witness a different term, which `test_remainder_drtmle.py`'s `TIED_G` already covers |
| T4 | Minor | theory §2.3 release paragraph | "established only for a known mechanism ... conservative for a parametric one" contradicts the table's own H1 row and omits the `g_n = φ(g_0)` case, the one case where DR-TMLE beats TMLE |
| S1 | Minor | orchestrator Q2 | the status decision is sound, but "the same both-consistent conditions as TMLE" is imprecise: DR-TMLE adds reduced-regression rate/entropy conditions and a three-equation solve |
| C1 | Major | completeness §1, §3 | at least nine claim sites are missing, three of them on `dr-tmle/index.md` and one in `influence.py` that defines the DR interval as a finite-law identity |
| C2 | Minor | overcorrection | two drafted rewrites state a sufficient condition as necessary; none denies DR point consistency |
| W1 | Major | study §5.6 | the in-sample C cell's pass probability is 0.88, not 0.93, once the probe's own bootstrap spread is used; the §4 design test would certify it at the contradicted prediction 1.185 |
| W2 | Minor | study §5.9 | the C-cell red reading departs from the brief's 2026-10-08 rule (coverage "consistent with 0.95") without saying so |
| W3 | Minor | study §5.5 | rule F passes on a bias of either sign, so an unrelated defect can make a control "fail correctly" |
| W4 | Minor | study §5.7, §5.10, §4 | fit count 13,200 not 15,600; the mirror non-H1 of law L is not pinned by a test; X15's registered known-mechanism DR-TMLE study is not cited |
| W5 | Minor | study §2.3/§8 claims | "the witness study shows its failure" for data-adaptive learners overstates a fixed-offset control |
| D1 | Major | drift probe §6 | the `g-drift` mechanism limit is the additive projection of `g_0`, so the cell is both-wrong in the limit; calling it `R_{3,n}` mislabels it. The "or SE ratio" disjunct can confirm a coverage-shortfall attribution that only bias can cause |
| D2 | Minor | drift probe §6 | the refuted branch is nearly unreachable; no Monte Carlo error on the archived numbers; the "few CPU-minutes" budget needs grid evaluation of the additive components |
| Z1 | Minor | step 0c / Q7 | the composite route needs no 0c (Benkeser Theorem 1 applies directly) and should be corrected unconditionally; Outcome A text omits the parametric case and that the observation mechanism is estimated in practice |
| R1 | Minor | references draft §3.5 | cites PMC image IDs as locators; says "RM40 read" Appendix A rates that no RM40 reader saw; "source defect" needs a quoted false sentence or should be "limitation" |
| P1 | Major | RM40a/RM40b split | fast tests, step 0b and step 0c are unassigned; RM40a's claims cite RM40b's study; the archived-attribution text depends on RM40b's probe; the orchestrator's RM40a file list omits four DR pages |

**Verdict: revise to rev 2, then RM40a can start.** Details and remediations below.

---

## 1. Theory (§2)

### What I re-derived and confirm

**`R_{3,n}` identity (plan §2.1).** With `Q̄_{0n,r}(w) = E_0{Y − Q̄_n | A = 1, g_n, g_0}`: on a level
set of `(g_n, g_0)` the tilt `P(A = 1 | W) = g_0` is constant, so conditioning on `A = 1` does not
change the law of `W` there and `Q̄_{0n,r} = E_0[Q̄_0 − Q̄_n | g_n, g_0]`. The factor `(g_0 − g_n)/g_0`
is `σ(g_n, g_0)`-measurable, so the tower rule gives exactly
`R_{3,n} = P_0[(Q̄_0 − Q̄_n − Q̄_{0,r})/g_0 · (g_0 − g_n)]`. **Correct, no approximation.** Note that
`theorem.md:360` transcribes `Q̄_{0n,r}` without `A = 1` while the plan adds it; the two are equal by
the argument above, but the implementer must reconcile the transcription with images M386-M391
(step 0).

**Mirror (§2.1, M424-M428).** The sign chain `P_0{(Q̄_n − Q̄_0)(g − g_0)/g} = −P_0{(Q̄_n − Q̄_0)(A − g)/g}
= −P_0{g_{2,0n,r}(Q̄_n − Q̄_0)}` is correct. My own reduction of the estimator's leftover after
equation (10) is `P_0[h·(Q̄_0 − Q̄_n)]`, `h = r − g_0 E[r | Q̄_0]/E[g_0 | Q̄_0]`, `r = (g_0 − ḡ)/ḡ`,
`E[h | Q̄_0] = 0`, which matches the investigator's form and the M428 bracket's limit. **Linear in
`Q̄_n − Q̄_0`: correct.**

**Full expansion.** For arm 1 with both equations solved:
`ψ_n − ψ_0 = (P_n − P_0)(D* − D_A) + P_0[(g_0 − g*)/g* · (Q̄_0 − Q̄* − Q_r)]`. The last term is
`R_{3,n} + R_{4,n}` up to second order. So the case structure is right **provided `R_{4,n}` is
second order**, which needs the fitted reduction to converge to `Q̄_{0,r}` (T2).

**Projection (§2.4).** I recomputed both covariances: `Cov(D*, S) = E[(1 − g_0)(Q̄_0 − Q̄)X]`,
`Cov(D_A, S) = E[Q̄_{0,r}(1 − g_0)X]`, so `Cov(D^{*,#}, S) = c`, `Var(S) = I`, and the curve is
`D^{*,#} − c'I^{-1}S`, the `L_2` residual on the score span. For arm 0 the sign flips in both the
covariance and the added term, so the ATE curve is again a projection residual. **Correct.** Two
facts the plan can add, both from the same algebra:

- The argument holds for **any** fixed reduction limit, not only `Q̄_{0,r}`, because
  `D* − D_A(Q_r)` has mean zero at every `g` in the model. So the conservative case does not need
  the reduction to be consistent. (`_rm40rev_lawL.py`: the cubic-in-`g` reduction is within 0.0008
  in `L_2` of `Q̄_{0,r}` on law L, so this does not move any law-L number.)
- Cross-fitting: `(1/V) Σ_v P_{n,−v} S = P_n S` exactly, so the cross-fitted GLM gives the same
  projection. The probe's cross-fitted excess (1.231, projected 1.047, R = 400) is within noise of
  that; the page must not claim the projection explains all of it until RM40b measures it.
- By Anderson's inequality a PSD excess in the reported covariance also makes the simultaneous
  band conservative. Worth one sentence, because `simultaneous=` exists.

**Case table rows I confirm:** both consistent valid (`|R_{3,n}| ≤ 2‖Q̄_n − Q̄_0‖‖g_n − g_0‖/δ`, the
TMLE product); `Q̄` wrong, `g` known valid (`R_{3,n} ≡ 0`; equation (9) moves `g*` along `Q_r/g_0`, a
function of `g_0`, so `R_{3,n}` stays 0, as X15 C5 also records); `Q̄` wrong, parametric `g`
conservative; `Q̄` wrong, level-set-breaking slow `g` biased; mirror slow `Q̄` biased; parametric
`Q̄`, `g` wrong: no fixed sign (I checked: `Cov(D^{*,#}, S_Q) = E[(1 + h)σ²X] ≠ E[hσ²X]`, so the
variance change is `−2b'I^{-1}E[σ²X] − b'I^{-1}b`, sign indeterminate).

**Paper law H1 (§2.6).** The map `(W1, W2) → (−W1, 1 − W2)` leaves `L = −W1 + 2W1W2` and the law of
`W` invariant; the GLM argument `(b_0 + b_2, b_A, −b_1, −b_2)` plus strict concavity gives
`b_1 = b_2 = 0`. **Correct.** The stratified law keeps the symmetry with `V` fixed and the pooled
misspecified GLMs `(A, W1, W2, V, AV)` and `(W1, W2, V)` have zero `W` coefficients by the same
argument, so it is H1 per stratum. The missing-data drift cells use exact law tables (H2).
`multi_arm_drtmle` is non-H1 with a correct multinomial GLM. No other registered study fits
`DRTMLE` with one nuisance wrong (I checked every `tests/studies` module that mentions it: the
clustered and default-band studies use both-correct fits). **"No registered study's verdict can
detect the term" is right**; "no registered study has a nonzero term" would be wrong
(multi-arm), so keep the §8 wording on *detect*.

### T1 (Major): the mirror H1 example is false

- **Location.** Plan §2.2 table, H1 row: "mirror: the M428 bracket's limit is zero, for example
  `ḡ` constant on the level sets of `Q̄_0`". Echoed by the investigator (§2 table: "mirror: `r` is a
  function of `Q_0`") and by plan §2.6 ("`ḡ` [is a function] of `L`, hence of ... `Q̄_0`: H1").
- **Evidence.** `h ≡ 0` iff `r/g_0 = 1/ḡ − 1/g_0` is a function of `Q̄_0`. If `ḡ` is constant on
  `Q̄_0`'s level sets, `h = g_0/E[g_0 | Q̄_0] − 1`, which is zero only when `g_0` is itself a function
  of `Q̄_0`. Numeric check on law L with `ḡ = E[g_0]` (constant, so trivially constant on every level
  set): `L2(h) = 0.305` and `P_0[h·d] = 0.0426` for a perpendicular logit offset `d`, i.e. a
  nonzero mirror term. The paper law is H1-mirror for a different reason: `g_0 = expit(L)` and
  `Q̄_0(a, ·) = expit(0.2a + L)` share the index `L`.
- **Remediation.** State the mirror H1 condition as "`1/ḡ − 1/g_0` is a function of `Q̄_0`
  (univariate reduction)". For the bivariate reduction the conditioning set includes `g_n`, so
  state its condition separately or say the table is for the univariate reduction. Rewrite §2.6's
  mirror sentence: "`ḡ` is constant and `g_0`, `Q̄_0(a, ·)` are both functions of `L`, so
  `1/ḡ − 1/g_0` is a function of `Q̄_0`". Have the symmetry test pin `L2(h) = 0` on the paper law
  and `L2(h) > floor` on law L, not only the GLM coefficients (see W4).

### T2 (Minor): two premises the "linear" consequence needs

- **Location.** §2.1 last paragraph, §2.3 row "`g` data-adaptive ... at rate `r_n`".
- **Evidence.** (a) `R_{3,n}` alone is linear. The estimator's leftover is `R_{3,n} + R_{4,n}`, and
  `R_{4,n}` is second order only when `Q̄_{n,r} → Q̄_{0,r}`, i.e. when `E[F | g_n]` converges to
  `E[F | g_0]`. That holds on continuous laws (a rotated index moves the conditional mean by
  `O(r_n)`) and fails on finite-support laws, where a tie-breaking `ĝ` makes the exact reduction
  recover the whole residual and `R_{4,n} = −R_{3,n}` (T3). (b) The stochastic part of a learner's
  error is mean zero and acts like the §2.4 projection (variance, not bias). Only the *bias*
  component along `F/g_0` creates the first-order bias; the investigator's controls are pure
  offsets, so they test exactly that.
- **Remediation.** Add one sentence to §2.1: "with the paper's own `R_{4,n}` condition (the fitted
  reduction converges to `Q̄_{0,r}`), `R_{3,n}` is the first-order leftover". Reword the §2.3 row to
  "a bias of order `r_n ≫ n^{-1/2}` along `(Q̄_0 − Q̄ − Q̄_{0,r})/g_0`". Add a finite-support note:
  on discrete covariates a tie-breaking estimate can make the exact reduction remove the whole
  remainder, so the table is stated for laws where the conditional mean given `g` is continuous.

### T3 (Blocker for RM40a acceptance (d)): the finite-law witness exposes the wrong term

- **Location.** Plan §4, first row; §8 acceptance (d) "where the estimated mechanism ties two
  cells".
- **Evidence.** The plan ties `ĝ` on two cells and says the leftover equals "the Appendix A
  identity with `Q̄_{0n,r}` conditioning on `(ĝ, g_0)`". If `g_0` takes distinct values on the cells,
  `σ(g_0) = σ(W)`, so `Q̄_{0,r} = Q̄_0 − Q̄` and `R_{3,n} = 0` exactly. The nonzero leftover on that
  law is `P_0[(g_0 − ĝ)/ĝ · (F − E[F | ĝ])]`, the coarse-reduction term (the `R_{4,n}` side), which
  `tests/unit/test_remainder_drtmle.py` already pins through `TIED_G` ("the g-guard no longer
  removes everything"). `_rm40rev_finite.py`: plan-style law gives `R_3 = 0.0` with leftover
  `5.9e-3`. Conversely, with `g_0` tied on two cells and `ĝ_t = g_0 + t·h` breaking the tie, the
  *exact* reduction `E[· | ĝ_t]` gives leftover `≈ 1e-19` for every `t` (finite-support artifact),
  while the limit reduction `E[· | A = 1, g_0]` gives leftover `= R_3 + O(t²)` with `R_3/t = 0.1875`
  constant over `t ∈ {1e-3, 1e-2, 5e-2}`, the linear behaviour the docs claim.
- **Remediation.** Specify the witness as: (i) a finite law where `g_0` ties two cells whose
  `Q̄_0 − Q̄` differ; (ii) `ĝ_t = g_0 + t·h` with `h` splitting the tie; (iii) the reduction handed as
  the limit object `Q̄_{0,r} = E_0[Y − Q̄ | A = 1, g_0]` (the analogue of a consistent univariate
  reduction on a continuous law); (iv) assert leftover `= R_3 + R_4` in closed form at `rtol 1e-12`,
  and `R_3(t)/t` equal at two values of `t` and above a named floor. Controls: H1 law (`Q̄_0 − Q̄`
  constant on the tied cells) gives `R_3 ≡ 0`; H2 (`ĝ = φ(g_0)`, keeping the tie) gives leftover
  `≡ 0`; the exact `E[· | ĝ_t]` reduction gives leftover `≡ 0` and is documented as the
  finite-support artifact. Mirror: tie `Q̄_0` and split it with `Q̄_n`. Also correct §3.2's
  proposed index.md sentence "These exact laws give `ĝ` a distinct value in every cell": the
  property that zeroes the term on the Gateaux laws is that the *consistent* nuisance (`g_0`, or
  `Q̄_0` in the mirror) separates every cell.

### T4 (Minor): the release paragraph contradicts the case table

- **Location.** §2.3 "What DR-TMLE establishes" paragraph; §3.2 index row 1; §3.6 class docstring.
- **Evidence.** "Established only for a declared known mechanism ... conservative for a ...
  parametric mechanism" omits the table's H1 row and the H2 clause "`g_n` a function of `g_0`".
  That clause is the only one-wrong case where DR-TMLE's interval holds and plain TMLE's fails
  (TMLE's leftover `P_0[(g_0 − g_n)/g_0 · E[Q̄_0 − Q̄ | g_0]]` is first order there; DR-TMLE removes
  it).
- **Remediation.** "... and valid where the consistent estimate keeps the level sets of its truth
  or where H1 holds; no fit can check either."

---

## 2. Orchestrator's status decision (Q2)

### S1 (Minor): sound, but not "the same conditions"

- **Evidence.** Under both-consistent nuisances `|R_{3,n}|` is bounded by the TMLE product, so the
  core rate condition is TMLE's. DR-TMLE adds conditions TMLE does not have: rates and an entropy
  or cross-fitting condition on two or three reduced regressions (`R_{4,n}`, `R̃_{6,n}`, `M_{1,n}`,
  `M̃_{2,n}`; `nuisance-conditions.md` counts five estimated functions), and a three-equation
  alternation that `drtmle.py` item 3 says is not guaranteed to converge. So there are
  configurations where TMLE's interval holds and DR-TMLE's need not: a random-forest reduction
  outside condition (E) on the routes that force `cross_fit=False` (missing data), an extrapolating
  reduction that explodes `D_A` at small `g` (the investigator's spline draft: 185/1,000 SEs above
  3x, 39% non-converged), or a non-converged alternation. Each is visible or avoidable by the
  learner choice; none is a structural asymptotic failure. I found no case where TMLE's interval
  is valid, the reductions meet their conditions, and DR-TMLE's is not. Option A is therefore
  right, and the X21 distinction is right.
- **Remediation.** Word the decision and the release paragraph as "valid under TMLE's
  both-consistent conditions **plus** the reduced-regression and solve conditions", not "as for
  the ordinary TMLE". Do not adopt the investigator's §5 row text "valid under the ordinary TMLE
  conditions" verbatim.

---

## 3. Completeness of the claim corrections

Grep on `origin/main` across `README.md`, `docs/`, `src/`, notebooks and `pyproject.toml` for
doubly robust / union model / survive / protect / weaker / one (bad|inconsistent|wrong) nuisance /
valid / interval. There are no release notes on main (only `docs/development/release-notes-template.md`,
no DR text). README 117-118, 155 make no DR-inference claim. `technical-reference/index.md:34`
and `references.md`'s section title use "Doubly-robust inference" as the source's title; the plan
keeps that naming in `drtmle.py:1`, which is defensible, but the plan should say so once
(naming decision) so the prose reviewer does not chase it.

### C1 (Major): claim sites the plan misses

| site (origin/main) | text | why it needs the correction |
| --- | --- | --- |
| `docs/technical-reference/dr-tmle/index.md:41-42` | "Ordinary TMLE is doubly robust for consistency and singly robust for inference, and that distinction is the whole of what this variant is for." | asserts the variant is doubly robust for inference. The plan's §3.2 table edits 27-31 and 64-78 but not 41-42 |
| same `:102-104` | "That fixed dimension is the whole argument: the reduced regressions can be estimated fast enough whether or not the primary nuisances can." | the term that matters conditions on `(g_n, g_0)`, which is not an estimable univariate regression; this is the repo's version of the source gloss |
| same `:131-135` | heading "**One guard removes the whole first-order remainder; two over-correct.**" and "Asymptotically at most one of the two errors fails to vanish, so at most one projection is non-negligible" | true only on finite laws where the projection is onto all of `σ(W)`; in general one guard removes the projection onto `σ(ĝ)` and leaves `R_{3,n}` |
| `src/cleverly/inference/influence.py:1440-1458` | "In each half of the union model ... the corrected curve *is* the efficient influence function row for row ... That is what 'an interval valid when only one nuisance is consistent' means, written as an identity" | the identity holds because the consistent nuisance separates every cell of `tests/discrete_law.py` (H1). The plan lists only 1412 and 2155 |
| `src/cleverly/estimators/drtmle.py:5-17` (module warning) and `:22-25` (item 1) | "valid **conditional on** the caller obtaining adequate primary *and reduced-regression* fits"; "with **exact** reductions the estimator recovers the truth despite misspecified primary nuisances" | with one nuisance wrong, adequate fits do not suffice; the oracle-reduction result holds because `WRONG_G`/`WRONG_Q` take distinct values on three cells (`σ(ĝ) = σ(W)`) |
| `docs/technical-reference/dr-tmle/diagnostics.md:55-59` | "the estimator recovers the truth *despite misspecified primary nuisances*, which is the whole point of the variant" | same finite-law artifact presented as the point of the method |
| `docs/technical-reference/evidence.md:224-228` | "keeps the deliberately misspecified-outcome/correct-observation half of the union model as repeated-sampling evidence" | the "correct" half is an exact law table (H2); same note as the plan's §3.4 for the missing-data pages |
| `docs/technical-reference/dr-tmle/supported-estimands.md:176-179` and `point-treatment-tmle.md:526` | "The marginal estimate is therefore valid"; "states why it stays valid" | valid under Theorem 1's conditions; the one-wrong limits apply per stratum |
| `src/cleverly/methods.py:790`, `:881` | See Also "The other correction for a mechanism that is hard to fit"; `guard` "Nuisance components protected by the correction" | routes a hard-to-fit mechanism to DR-TMLE, which is the mirror case the plan shows is not established |
| `src/cleverly/validation/score.py:439-443` (comment beside the runtime text) | "that is exactly the case the variant is not for" | the comment the plan's runtime change sits under |
| `docs/examples/dr-tmle.ipynb` cell 25 | "A passing check therefore does not show that the extra equations protect the interval." | presupposes protection; cell 32's cited canonical cells also need "H1 law" |
| `docs/roadmap.md` row with steps 1-4 near line 1410 (DR-TMLE natural-course mean) | step 4 "a registered study with one-wrong and both-wrong coverage cells" | a future one-wrong coverage cell needs a declared reading from the case table and a non-H1 or H2 design; add one sentence |
| `tests/unit/test_oracle_reductions.py` docstring, `tests/unit/test_remainder_drtmle.py:12-16` ("Doubly robust inference ... repairs that") | test prose | result-neutral; same correction as the plan's other test docstrings |
| X15 branch (not main yet): `docs/technical-reference/point-treatment-tmle.md:628` and X15 plan C3 ("the docs then route the user to the known array or to `DRTMLE`") | routing | Q5 covers `:628`; check C3's other landing sites when X15 merges |

- **Remediation.** Add every row above to §1 and §3 with drafted text. For index.md 131-135, keep
  the finite-law arithmetic but retitle: "On a finite law whose nuisances separate every cell, one
  guard removes the whole first-order remainder". For drtmle.py item 1 and diagnostics.md 55-59,
  add "on a law where the estimated nuisances separate every cell; on a continuous law the exact
  reduction conditions on less than `W`".

### C2 (Minor): two drafts state a sufficient condition as necessary; no draft denies point DR

- `nuisance-conditions.md` new bullet (§3.3): "Its error must keep the level sets of the truth" is
  sufficient, not necessary (orthogonality row; an error whose bias along `F/g_0` is
  `o(n^{-1/2})`). Write "Its bias must keep the level sets of the truth, or be negligible in the
  direction the theorem page names."
- `diagnostics.md` 73-75 draft omits the parametric (conservative) case. Add it.
- I found no draft that withdraws DR **point** consistency. Cell 31's rewrite keeps it; index.md
  27-31 keeps it. Good.

---

## 4. The witness study (§5)

### Law L and truths: confirmed

`_rm40rev_lawL.py` (independent code, 1e6 draws, about 90 s):

| quantity | plan / investigator | reviewer |
| --- | --- | --- |
| `ψ(1)`, `ψ(0)`, ATE | 0.5422909862, 0.4717756171, 0.0705153691 (run CSVs) | 0.5422909862, 0.4717756171, 0.0705153691 |
| Q-GLM `(1, A, W1)` limit | — | (−0.3075, 0.6732, −0.6733) |
| `L2(Q̄_0 − Q̄ − Q̄_{0,r})` arm 1 / arm 0 | 0.266 | 0.2653 / 0.2656 |
| predicted ATE SE ratio, GLM `g` | 1.185 | 1.1849 |
| predicted arm SE ratios | 1.074 | 1.0739 / 1.0744 |
| slow `g`, `√n R_3/SD` at 1k/4k/16k | −0.84 / −1.07 / −1.35 | −0.842 / −1.067 / −1.349 |

Law L is non-H1 in the outcome branch. `g_0` stays inside `[0.01, 0.99]` (index SD 0.67).

### W1 (Major): the in-sample C cell is under-sized

- **Location.** §5.6 first row; §4 design-test row ("predicted ... ≥ 1.15, computed 1.185, and its
  pass probability at the declared R").
- **Evidence.** (a) The plan uses `sd = ρ/√(2R)`. The probe's own bootstrap spread of the ratio is
  larger: 0.0277 vs 0.0254 at n = 1k, 0.0274 vs 0.0257 at n = 4k (`_rm40rev_se.py`), a 7-9%
  inflation; the brief's 0.16/0.80/0.95 table implies the same. With 1.07 × the normal sd at
  R = 2,400 and the plan's planning value 1.136, the pass probability is Φ(1.18) = **0.88 < 0.90**.
  (b) The prediction 1.185 is contradicted by the data: the three in-sample ratios pool to
  1.144 ± 0.015 (2.7 SE below 1.185; reported SE·√n is 0.958-0.965 against 0.978 predicted, and
  the empirical SD·√n 0.84 against 0.825). A design test that computes the pass probability at
  1.185 returns about 1.00 and certifies nothing. (c) At the pooled lower 90% bound 1.124 the pass
  probability is about 0.69.
- **Remediation.** In the design test, use the planning value = the pooled measured ratio's lower
  90% bound (about 1.124) and the bootstrap-inflated sd, and declare R from that. R ≈ 4,000 for the
  in-sample GLM/known pair gives about 0.92 (sd 0.0135, threshold 1.105). Budget: +1,600 paired
  fits ≈ +0.33 CPU-h. The cross-fitted C cell can stay at 2,400 (lower 99% bound of its probe ratio
  1.138 already gives about 0.90; point value 1.231 gives about 1.00), but compute it the same
  way. Record the 1.185 vs 1.144 gap as an open diagnostic in the declaration commit.

### W2 (Minor): the C-cell red reading departs from the brief

- **Location.** §5.9 rows 1 and 5.
- **Evidence.** The brief's 2026-10-08 rule calls a red calibration row finite-sample only when
  the SE-ratio interval contains 1 and coverage is consistent with 0.95. A conservative cell has
  predicted coverage about 0.975 (2Φ(1.96 × 1.145) − 1; probe 0.969-0.984), which is
  *inconsistent* with 0.95 at R = 2,400. The plan substitutes "the predicted value" for 1 but keeps
  "coverage agrees with nominal".
- **Remediation.** Declare the adapted reading explicitly: for rule C, finite-sample only when the
  SE-ratio interval contains the declared planning value, coverage is consistent with the predicted
  coverage from that ratio, and the diagnosis finds no defect. State that this is the brief's rule
  with the predicted calibration target in place of nominal.

### W3 (Minor): rule F passes on a bias of the wrong sign

- **Evidence.** F is `bias_discriminated` (99% interval outside ±0.25 SD) and the SE screen. A
  defect that biases the estimate the other way would pass F; G uses `|bias/SD|` and would pass too
  if the defect grows with n.
- **Remediation.** Add to F: the sign of the bias equals the sign of the design test's predicted
  `√n R_3/SD` (both controls predict negative on law L). Keep the proxy comparison reported.

### W4 (Minor): smaller study items

- §5.7 says "about 15,600" fits; the table sums to 4,800 + 2,400 + 3,000 + 3,000 = 13,200. §0 says
  2.3 CPU-h, §5.7 2.2. My recomputation from the probe's per-fit seconds gives 2.17 CPU-h, so the
  budget is right; fix the count and make §0 agree. The per-fit times come from bare `DRTMLE`
  calls; the smoke pilot should record framework seconds per fit.
- The mirror's non-H1 on law L rests on the investigator's log only. Add `L2(h) > floor` on law L
  (with the `W2`-only GLM limit) to the symmetry/design test (see T1).
- X15's registered `known-treatment-mechanism-drtmle` study (on `origin/agent/beta-x15`: guards
  `Q`, `Qg`, `g`, none at a wrong outcome regression, SE ratios 0.97-0.98) is the H2 evidence for
  the known-`g` row once X15 merges. Cite it in the case table; keep RM40b's `q_wrong_g_known`
  only as the paired attribution arm.
- The multi-arm sentence "measured SE ratios of 1.00 to 1.04 agree" claims agreement with a
  magnitude nobody computed. Write "do not contradict" or compute `c'I^{-1}c` on that law.

### W5 (Minor): evidence wording for the data-adaptive row

- **Location.** §2.3 paragraph "the witness study shows its failure"; §8 row "A probe found a bias
  that grows with `n`".
- **Evidence.** The controls are fixed logit offsets (§5.3 says so), not learners. The only real
  learner (HGB) is unexplained and deliberately excluded (§5.11).
- **Remediation.** "A constructed level-set-breaking error of order `n^{-1/3}` produced a bias that
  grows with `n` (witness controls)".

### Controls, growth rule, pilot: fine

F and G pass with probability about 1.00 on the probe numbers (F: lowest `|bias/SD|` 0.66 against
a 99% half-width of about 0.08; G: difference ≥ 0.46 against a half-width of about 0.15 even with
the mirror's heavy n = 1k tail, bootstrap SD of its SE ratio 0.155). The smoke pilot rule (read
direction and scale only) is right. Keeping non-converged fits in the cells is declared before the
run, which is right.

---

## 5. The drift-attribution probe (§6)

The rule is declared in the script header before the run, so it is fixed in advance. It can
support or contradict a first-order reading of the archived numbers without refitting
`DRTMLE`. Two defects make its "confirmed" outcome unsafe.

### D1 (Major): the `g-drift` limit is both-wrong, and the confirm rule has a variance-only path

- **Evidence.** (a) The archived `_Additive` backfit smooths `A` on the probability scale
  (`benchmarks/drtmle_tier2.py`, `_backfit`). `g_0 = expit(γ·W + c)` is not additive there, so as
  `h_n → 0` the fit converges to the additive projection of `g_0`, not to `g_0`. The plan's own
  §6 bullet says so ("the additive backfit's limit is the additive projection of `g_0`"). With `Q̄`
  wrong by design, the cell is **both-wrong in the limit**: Theorem 1's union condition fails and
  the non-vanishing part is not `R_{3,n}` (which is defined for `g_n → g_0`). The docs text "matches
  the first-order conditioning term `R_{3,n}`" would mislabel it. (b) "Confirmed" accepts "the
  predicted SE ratio lies within 0.05 of 1.157" as an alternative to the bias match. A long SE
  cannot produce a coverage shortfall; only bias can. A variance-only match would "confirm" an
  attribution of the shortfall that the probe has not explained.
- **Remediation.** Split `E ĝ_n − g_0` into the `n → ∞` additive-projection error and the vanishing
  smoothing bias, and report the predicted `√n`-scaled contribution of each. Make "confirmed"
  require the bias criterion; report the SE-ratio match as a separate variance finding. Docs text
  for a confirmed outcome: "The `g-drift` shortfall is consistent with a first-order mechanism
  error: the additive fit does not converge to `g_0` (outside Theorem 1), and its smoothing bias
  adds a conditioning term of order `h_n²`."

### D2 (Minor): calibration of the rule and its cost

- "Refuted" requires the predicted SE ratio within 0.03 of 1, but the §2.4 projection predicts a
  ratio above 1 whenever `c ≠ 0`, so a probe with a negligible predicted bias lands in
  "inconclusive", whose text names the conditioning term as a candidate. Base "refuted" on the bias
  alone.
- The archived bias and SE ratio carry Monte Carlo error. State it from the archived tables and use
  `max(30%, 2 MC SE)` for the bias band. Name the estimand (ATE or arms) and the table and line read.
- "A few CPU-minutes" is not realistic for a Nadaraya-Watson backfit at n = 200,000 evaluated on
  1e6 points. Evaluate each additive component on a grid and interpolate (the fit is additive), and
  bin the training points. Keep the one-process, under-1-GB bound.

---

## 6. Step 0c and the missing-data scope (Q7)

### Z1 (Minor): handle the composite route unconditionally and sharpen Outcome A

- **Evidence.** (a) The composite route's base result is Benkeser et al. Theorem 1 applied to
  `(W, C_a, C_a Y)` (`theorem.md:232`). The RM40 correction therefore applies to it directly; step
  0c is not needed for it. (b) In the randomized missing-outcome route the reduction
  `e = E[Y − Q̄_a | A = a, Delta = 1, g_A g_Delta]` conditions on an estimated product. Even with
  `g_A` known by design, `g_Delta` is estimated, so the structure is almost certainly Outcome A.
  The drafted Outcome A sentence ("established when the observation mechanism is known") names a
  case that rarely exists and omits the parametric (conservative) case.
- **Remediation.** Correct the composite contract, `observational-missing-data-dr-tmle.md` and the
  composite part of `supported-estimands.md` in RM40a without waiting for 0c. Extend the case-table
  header beyond "binary complete data" with one sentence on the composite indicator. For Outcome A,
  write: "established when the observation mechanism is known, conservative when it is a correctly
  specified parametric model, and not established for a data-adaptive learner. Trials estimate the
  observation mechanism." If Outcome A holds, add the same note to the Díaz & van der Laan entry in
  `references.md`, citing the arXiv v1 page the implementer reads.

---

## 7. The `references.md` defect record (§3.5)

### R1 (Minor): locators and label

- **Evidence.** (a) The draft cites "M424-M428": these are PMC formula-image IDs, not article
  locators. The existing entry cites sections and appendices and says who read them. (b) The draft
  attributes the Appendix A "for example" rates to the source, but those images (M408-M410) were
  read by neither the plan author nor the investigator; only RM19's transcription saw them. The
  draft's last sentence ("The RM40 review read these locators") is true only if step 0 succeeds.
  (c) The plan itself says the paper's implication is correct and only its premise fails in the
  generic case. Without a quoted false sentence, "source defect" overstates it, and it sits beside
  a real error (the §3.1 sign).
- **Remediation.** Cite "Appendix A, the display defining `R_{3,n}`" and "Appendix B, the display
  of `R̃_{5,n}`" with the published page, and give the PMC image IDs in parentheses at most.
  Attribute each locator to its reader: "RM19 read Appendix A's rate list; RM40 read Appendix B"
  unless step 0 reads both. Call it a "source limitation" unless the implementer quotes a published
  sentence that claims one-wrong validity under the univariate rates (for example in the abstract
  or §3). Cite the Section 5.1 symmetry as the repository's derivation pinned by the new test, not
  as a source locator.

---

## 8. The RM40a / RM40b split

### P1 (Major): RM40a does not yet stand alone

| gap | evidence | remediation |
| --- | --- | --- |
| fast tests unassigned | the decisions list RM40a's docs and RM40b's study and probe; §4's witness and symmetry tests are in neither. Acceptance (d) and the H1 sentences of §3.4 need them | put the conditioning-term witness (fixed per T3) and the symmetry test in RM40a; the design and rule tests in RM40b |
| steps 0b and 0c unassigned | 0c decides RM40a's missing-data text; 0b is a defect-suspect probe | 0c in RM40a (composite part needs none, Z1); 0b in RM40b, or as its own investigation if the orchestrator wants it before the machine frees |
| RM40a's claims cite RM40b's study | §2.3, §3.1 item 4 (evidence column "linking the witness study page"), §3.2 and the §8 row cite witness cells | RM40a cites the derivation, the RM40a witness test and X15's known-mechanism study (after X15 merges), and says the repeated-sampling witness is pending under RM40b. Do not name `drtmle_one_wrong` in RM40a |
| archived-attribution text depends on RM40b's probe | §3.3 and §3.6 replace the attribution "by the section-6 outcome text" | RM40a withdraws the second-order attribution with neutral text ("not attributed; this page no longer reads it as a second-order remainder"); RM40b replaces it after the probe |
| roadmap row acceptance not split | §8 parts (c), (e) belong to RM40b; (a), (b), (d), (f), (g) to RM40a | write the row with RM40a and RM40b parts so RM40a's delivery leaves only the RM40b part open, per the brief's "delivered rows leave" rule |
| RM40a file list incomplete | the decisions name "theory.md" (the file is `theorem.md`) and omit `dr-tmle/index.md`, `nuisance-conditions.md`, `diagnostics.md`, `supported-estimands.md`, `evidence.md` | list them, plus the C1 sites |
| double work on the tutorial | RM40a rewrites `dr-tmle.ipynb` markdown and RM40b redesigns it | keep RM40a's notebook edit to the false sentences (cells 0, 1, 10, 16, 25, 29, 31, 32 phrases), not a restructure. The interim page then states that its own design is not established, which the "working workflows" rule tolerates only briefly; RM40b's redesign should name its established case (a declared known mechanism, or a correctly specified parametric mechanism) and say that TMLE's interval is also valid there |

With these changes RM40a is a self-contained claims PR. Its result-neutrality is right: markdown
cells are outside the gated notebook digest (`tests/notebooks.py:36-39`), the package-source
digest sits in the recorded half, and no notebook output prints the `score_check` sentence. The
pins are `tests/unit/test_drtmle_fit.py:245` and `:764` (keep "Validity is not efficiency") and
`tests/unit/test_estimated_weight_status.py:84`.

---

## 9. Verdict

**Revise to rev 2 before implementation.** The theory is sound in its core: I confirm the
`R_{3,n}` identity, the mirror reduction, the projection derivation, the conservative,
known-mechanism and slow-learner cases, the paper-law symmetry, and law L's numbers to three
decimals. The orchestrator's no-status-change decision is right, with S1's wording fix.

Required for RM40a: T1 (mirror H1 condition), T3 (witness redesign), C1 (missed claim sites), P1
(assignments and evidence dependencies), Z1 (composite route), R1 (locators). Required for RM40b:
W1 (R sizing at a planning value the data support, with the bootstrap spread), W2 (declared C-cell
reading), D1 (both-wrong limit and the bias-only confirm rule). The rest are minor and can be
folded by the implementer.
