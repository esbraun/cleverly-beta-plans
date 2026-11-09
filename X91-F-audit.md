# X91 part F audit: the drift-corrected survival TMLE of Díaz (2019)

Audit note required by X91-plan.md section 8 before PR-F. Written 2026-11-09 in a cloud thread.
Code read at cleverly-tmle `4058b57d` (part C review head). Nothing in either repository was
edited except this file.

## 0. Source access and how to read this note

**arXiv was not reachable.** `arxiv.org` fails DNS resolution in this container and
`export.arxiv.org` is refused by the proxy (403). The paper was therefore not read here. The
audit rests on three things only:

- X91-sources.md section 6a (first-hand read of arXiv:1709.00401v3 on Eric's machine): data
  coding, estimand, nuisances, Remark 1, the statement shape of Theorems 1 to 3, conditions C2
  to C4.
- LINEAR-REMAINDER-AUDIT.md and its successor in code, the case table in
  `docs/technical-reference/dr-tmle/theorem.md` ("The conditioning terms are linear in one
  error", "A data-adaptive mechanism", "The release claim").
- This note's own derivation of the discrete-time remainder, marked **[derivation]**.

Section 6a records that the drift weights "come from auxiliary univariate regressions (eqs (7),
(8))" but not their exact conditioning variables. Every statement below about what eqs. (7) and
(8) condition on is a reconstruction by analogy with Benkeser et al. (2017) and is marked
**[confirm]**. Section 7 lists the passages the local paper-reading thread must check. The
verdicts in section 3 do not depend on the exact index, only on the fact (recorded in 6a) that
the regressions are on an *estimated* index; the H1 conditions in the case table do depend on it.

## 1. Estimand, data and assumptions

| item | content | source |
| --- | --- | --- |
| data | `O = (W, A, Δ, T̃)`, discrete `T ∈ {1, …, K}`, censoring `C`; coded `(W, A, R_0, L_1, R_1, …, R_{K−1}, L_K)` with `R_t` censoring and `L_t` event indicators | 6a, Sec 2, eq (1) |
| estimand | `θ_0 = P_0(T¹ > τ)`, survival at one `τ` under `A = 1` with censoring set to `K`; `A = 0` symmetric | 6a, Sec 2 |
| nuisances | `g_A(w) = P(A = 1 \| W = w)`, censoring hazard `g_R(t, w)`, event hazard `h(t, w)` (under `A = 1`) | 6a, Sec 2 |
| identification | consistency, no unmeasured confounding of `A`, censoring at random given `(A, W)`, positivity `g_A(W) G_R(t, W) > 0` for `t ≤ τ` | standard; **[confirm]** the paper's own list |
| scope | binary point treatment, right censoring, one survival probability; no competing events, no time-varying covariates | 6a |
| rate condition | C3: `‖ĝ_A − g_{A,1}‖, ‖ĝ_R − g_{R,1}‖, ‖ĥ − h_1‖ = o_P(n^{−1/4})` toward their *limits* | 6a, Thm 1 |
| Donsker | C4, needed by Theorem 2 (in sample), dropped by Theorem 3 (cross-fitted) | 6a, Thms 2, 3 |

Notation (library convention, `longitudinal/hazard.py` module docstring): `S(k, W) = Π_{s≤k}(1 − h(s, W))`,
`G_k(W) = Π_{s≤k} c_s(W)` the retention through node `k`, and the observation index

```text
π_k(W) = g_A(W) · G_k(W),    k = 1, …, τ.
```

`R_k` below is the library's at-risk indicator (uncensored through `k`, event-free before `k`),
not the paper's censoring indicator. **[confirm]** whether Díaz censors at `k` before or after the
event at `k` is seen; it changes `G_k` by one node, not the argument.

The efficient influence function of `θ` (Moore and van der Laan 2009; matches the one-cause case
of `hazard.py`, where the risk's clever covariate reduces to `S(τ)/S(k)/π_k`):

```text
D(η) = − Σ_{k≤τ} A R_k / π_k(W) · S(τ, W)/S(k, W) · (dN(k) − h(k, W)) + S(τ, W) − θ.
```

## 2. The drift terms and the auxiliary regressions

**The exact remainder [derivation].** With `R(η̂) = θ(η̂) − θ_0 + P_0 D(η̂)`, the identity
`E_0[A R_k (dN(k) − ĥ(k)) | W] = π_{0,k} S_0(k−1)(h_0 − ĥ)(k)` and the discrete Duhamel identity
`Ŝ(τ) − S_0(τ) = Σ_k S_0(k−1)(h_0 − ĥ)(k) Ŝ(τ)/Ŝ(k)` give, with no approximation,

```text
R(η̂) = Σ_{k≤τ} P_0[ (π̂_k − π_{0,k})/π̂_k · S_0(k−1) Ŝ(τ)/Ŝ(k) · (h_0 − ĥ)(k) ].
```

It is a sum over `k` of products, so the plain hazard TMLE is already doubly robust **consistent**:
`R → 0` when either `π̂` or `ĥ` is consistent. Remark 1 (6a) is the point that this does not make
it √n-normal. With one nuisance set inconsistent, one factor has a nonzero limit and `R` is of
the order of the other factor's error, which is slower than `n^{−1/2}` for a data-adaptive fit.

**The two drift terms [derivation; shape confirmed by 6a, form [confirm]].** Let `π̄`, `h̄` be the
limits.

| branch | consistent | inconsistent | first-order drift | linear in |
| --- | --- | --- | --- | --- |
| G (eq. (7) side) | `(g_A, g_R)`, so `π̂_k → π_{0,k}` | `h`, `h̄ ≠ h_0` | `Σ_k P_0[(π̂_k − π_{0,k})/π_{0,k} · B_k]`, `B_k = S_0(k−1) S̄(τ)/S̄(k) (h_0 − h̄)(k)` | `π̂ − π_0` |
| H (eq. (8) side) | `h`, so `ĥ → h_0` | `(g_A, g_R)`, `π̄ ≠ π_0` | `Σ_k P_0[r_k · S_0(k−1) S_0(τ)/S_0(k) · (h_0 − ĥ)(k)]`, `r_k = (π̄_k − π_{0,k})/π̄_k` | `ĥ − h_0` |

**The auxiliary univariate regressions, reconstructed [confirm].** By analogy with Benkeser et al.
(2017) eqs. (9), (10), the corrections are, for each `k ≤ τ`:

```text
(7)  outcome-side reduction (branch G), index = the estimated observation index π̂_k(W):
     Q_{r,k}(u) = E[ (dN(k) − ĥ(k, W)) · Ŝ(τ, W)/Ŝ(k, W) | A = 1, R_k = 1, π̂_k(W) = u ]
     added score: D_{π,k} = (Q_{r,k}(π̂_k)/π̂_k) · (A R_k-type indicator − π̂_k-type mechanism),
     a score in the tangent spaces of g_A and g_R.

(8)  mechanism-side reductions (branch H), index = a scalar of the estimated hazard,
     e.g. Ŝ(τ, W)/Ŝ(k, W) or ĥ(k, W):
     g_{r1,k}(v) = E[ A R_k^obs | index_k = v ],  g_{r2,k}(v) = E[ (A R_k^obs − π̂_k)/π̂_k | index_k = v ]
     added score: D_{h,k} = (g_{r2,k}/g_{r1,k})(index_k) · A R_k · (dN(k) − ĥ(k)) · (Ŝ(τ)/Ŝ(k)),
     a score in the tangent space of h.
```

Two features matter for the audit whatever the exact form:

1. **There are `τ` indices per branch, not one.** Each node `k` carries its own reduction, so
   every case condition below must hold at every `k ≤ τ`.
2. **The at-risk set tilts the conditioning law.** In Benkeser et al. conditioning on `A = 1`
   leaves the law of `W` unchanged on a level set of `(g_n, g_0)`. Here conditioning on
   `A = 1, R_k = 1` weights `W` by `π_{0,k}(W) S_0(k−1, W)`, and `S_0(k−1)` is not a function of
   `π_{0,k}`. So the eq. (7) regression does not equal `E_0[B_k | π̂_k, π_{0,k}]` even on a level set
   of the pair, unless Díaz builds the at-risk weight into the target **[confirm]**. If he does
   not, there is a further first-order term in branch G that is not a conditioning term and that
   is nonzero even under H2 with an estimated index. Section 7, item 4.

**The drift-corrected estimator (Sec 5, 6a).** Iterative targeting that solves
`P_n D = 0`, `P_n D_{π,k} = 0` and `P_n D_{h,k} = 0` for all `k ≤ τ`, re-fitting the reductions
between steps. Its reported curve is `D − Σ_k D_{π,k} − Σ_k D_{h,k}` (sign convention
**[confirm]**; the shipped `DRTMLE` reports `D* − D_A − D_Y`).

## 3. The audit

### 3.1 The pattern applies to Theorem 1

LINEAR-REMAINDER-AUDIT.md's pattern: a reduced regression on an estimated index, with theory that
conditions on the pair `(index_n, index_0)` and calls the swap second order. Theorem 1, as recorded
in 6a, puts C3 on each nuisance **toward its limit**, and the reductions of eqs. (7), (8) are on
estimated indices. The step that makes the drift "a sum of scores ... plus `o_P(n^{−1/2})`" must
replace `E[· | π̂_k]` by `E[· | π_{0,k}]` (branch G) and `E[· | index(ĥ)]` by `E[· | index(h_0)]`
(branch H). By the X21 step 3 identity (theorem.md, "The outcome branch"), after the correction
branch G leaves exactly **[derivation]**

```text
Σ_{k≤τ} P_0[ F_k · (π_{0,k} − π̂_k)/π̂_k ],    F_k = B_k − E_0[B_k | π_{0,k}]   (at-risk weights aside)
```

and branch H leaves `Σ_k P_0[ h_k^⊥ · S_0(k−1)S_0(τ)/S_0(k) · (h_0 − ĥ)(k) ]` with
`h_k^⊥ = r_k − E_0[r_k | index_k(h_0)]`-type residual (the analogue of theorem.md's
`h = r − g_0 E[r | Q̄_0]/E[g_0 | Q̄_0]`). Both are **linear** in one error. C3's `n^{−1/4}` rates do
not make them `o_P(n^{−1/2})`. Unless the Theorem 1 proof avoids conditioning on the pair
(**[confirm]**, section 7 item 5), Theorem 1 carries the same defect that RM40 recorded for
Benkeser et al. (2017) Theorem 1 and Díaz and van der Laan (2017) eq. (21). Theorems 2 and 3
inherit it. Theorem 3's cross-fitting removes the own-row term (RM41 part 2), not this
population-limit term (RM41 part 1).

### 3.2 When the term vanishes

| condition | branch G (`h` wrong, `π` consistent) | branch H (`π` wrong, `h` consistent) | checkable from a fit |
| --- | --- | --- | --- |
| both consistent at product rates | first factor shrinks too | same | no (ordinary TMLE rate condition) |
| H2: the consistent estimate keeps the level sets of its truth, at every `k ≤ τ` | `π̂_k = φ_{n,k}(π_{0,k})`, e.g. **both** `g_A` and `G` known | `index_k(ĥ) = φ_{n,k}(index_k(h_0))` | only for declared known `g_A` and `G` |
| H1, at every `k ≤ τ` | `B_k` (with the at-risk weight) is a function of `π_{0,k}` | `r_k` is a function of `index_k(h_0)` | no |
| negligible bias | bias of `π̂` along `F_k/π_{0,k}` is `o(n^{−1/2})` for every `k` | bias of `ĥ` along `h_k^⊥` is `o(n^{−1/2})` | no |

H1 at every node is a stronger and less plausible requirement than the point-treatment H1, because
`B_k` changes shape with `k` while `π_{0,k}` changes through `G_k` only.

### 3.3 Case table (arm by arm; the risk difference stacks the arms)

"Interval" is the verdict on a Wald interval from the corrected curve. "Point" compares the
drift-corrected TMLE with plain hazard `LTMLE` (`per_horizon`) in the same case.

| # | case | drift term | interval | point vs hazard `LTMLE` | reason / evidence |
| --- | --- | --- | --- | --- | --- |
| 1 | both nuisance sets consistent at product rates, plus reduction and solve conditions, C4 or cross-fitting | second order | **holds** | same rate | Theorems 2, 3 (6a); hazard `LTMLE`'s interval holds here too |
| 2 | `g_A` **and** `G` declared known (or no censoring before `τ` and `g_A` known), `h` wrong | zero (H2) | **holds** | same | `π̂ = π_0`; plain `LTMLE` valid too (its product remainder is zero). Unreachable on `TimeToEvent` today: it takes `treatment_probabilities=` but not `censoring_probabilities=` (`study.py` `TimeToEvent`; `LongitudinalData` has both, `data.py:542-543`) |
| 3 | `g_A` known (trial), `G` estimated consistently by a learner, `h` wrong | linear in `Ĝ − G_0` | **not established** | can be √n better or not; unknown | the RM40 randomized missing-outcome row: known `g_A` with an estimated second mechanism is not H2 (LINEAR-REMAINDER-AUDIT section 1; theorem.md route table). This is the typical trial use |
| 4 | `g_A`, `g_R` correctly specified parametric (logistic, pooled logistic), ML, `h` wrong | `O_P(n^{−1/2})`, linear in the joint score | **unknown; expected conservative** | √n | the theorem.md projection argument is derived for a complete outcome only; the survival analogue needs `D_{h,k} → 0` at `π = π_0` and the joint `(g_A, g_R)` score span. Not derived here |
| 5 | `π̂_k = φ_{n,k}(π_{0,k})` or H1 at every `k`, `h` wrong | second order | **holds**, uncheckable | √n (plain `LTMLE` is first-order biased) | the identity in 3.1; the one-wrong case where the method earns its keep |
| 6 | `π̂` data-adaptive with a level-set-breaking bias `r_n ≫ n^{−1/2}`, `h` wrong | order `r_n` | **not established** | both biased; the correction removes only the part that is a function of `π̂_k` | identity; DR-TMLE analogue measured −0.65 to −1.16 SD (theorem.md case table) |
| 7 | `π̂` fitted in sample by a learner (Theorem 2 without C4), `h` wrong | conditioning term plus own-row term | **not established** | may be worse than plain `LTMLE` | RM41: in-sample DR-TMLE −1.2 to −2.5 SD against plain TMLE within 0.4 SD on law L |
| 8 | `h` correctly specified parametric (pooled logistic), `π` wrong | `O_P(n^{−1/2})` plus a target-dependence term | **not established** | √n-order bias of no fixed sign | DR-TMLE row "g wrong, Q̄ correctly specified parametric" by analogy |
| 9 | `ĥ` data-adaptive with bias along `h_k^⊥`, `π` wrong | linear in `ĥ − h_0` | **not established** | both biased | identity; DR-TMLE analogue −0.88 to −1.35 SD |
| 10 | `index_k(ĥ) = φ_{n,k}(index_k(h_0))` or H1 at every `k`, `π` wrong | second order | **holds**, uncheckable | √n | identity |
| 11 | both inconsistent | first order, no limit | no | inconsistent | none claimed by any source |
| 12 | branch G under the at-risk tilt of section 2, item 2, if eq. (7) does not carry the weight | first order, even with `π̂ = φ(π_0)` | **unknown** | unknown | section 7 item 4 resolves it; if present, row 5 shrinks to the known-mechanism row 2 |

**Summary of verdicts.** Interval holds: case 1 (both consistent) and case 2 (both `g_A` and the
censoring mechanism known). Holds but cannot be checked: cases 5 and 10 (H1 or level-set-preserving
estimates, every node). Point only: cases 3, 6, 7, 8, 9, which include the ordinary trial case of a
known treatment and an estimated censoring mechanism. Unknown until derived: case 4 (expected
conservative) and case 12. No fit can tell which row it is in, except row 2.

## 4. What PR-F would ship

### 4.1 Two corrections to the plan's premises

1. **The shipped `DRTMLE` does not withhold.** The plan (section 8) says PR-F mirrors "the shipped
   `DRTMLE` status; elsewhere a withholding status". At `4058b57d` every `DRTMLE` route stamps
   `influence_curve` (theorem.md, "The routes": "Its status stays `influence_curve` on every route,
   because a fit cannot tell which case it is in, and the interval is valid when both nuisances are
   consistent at the product rates"); `drtmle.py:659-690` withholds only for estimated weights. The
   case table lives in the docs, not in a status.
2. **The added value is not point consistency.** Plain hazard `LTMLE` is already doubly robust
   consistent (section 2). What the drift correction adds is a first-order bias removed in
   rows 5 and 10 (√n-normality there), and in rows 6 and 9 the part of the bias that is a function
   of the estimated index. The plan's "what it then adds over hazard `LTMLE` is point consistency
   when either nuisance set is consistent" (and review N5's wording) should be corrected in PR-F's
   docs.

### 4.2 Status: options (recommend A; Eric decides, section 6 Q1)

| option | what the fit reports | for | against |
| --- | --- | --- | --- |
| **A. mirror `DRTMLE`** | `influence_curve`; case table and release claim in the technical reference | consistent with the shipped family; the interval is never less valid than hazard `LTMLE`'s (it holds in every row where that one holds, and in rows 5 and 10) | reports an interval in rows 3, 6 to 9 where it is not established, as `DRTMLE` already does |
| B. shown labelled status | new `STATUS_RECORDS` entry with `interval="shown"` and a `shown_reason` naming rows 1, 2 and the H1 rows | flags the one-wrong caveat on every fit, using the existing shown mechanism of `_inference_status.py` | diverges from `DRTMLE`, which carries the same caveat unlabelled; argues for relabelling `DRTMLE` too |
| C. withheld except row 2 | new withheld status with the text below; interval only when `g_A` and `G` are declared known | strictest reading of the plan | incoherent beside hazard `LTMLE`, which shows an interval valid under fewer conditions; in row 2 the plain interval is already valid, so C ships an interval only where it adds nothing |

Status text if B or C is chosen (plain reason, no roadmap id):

> The drift correction makes the interval valid when both the treatment-and-censoring models and
> the event-hazard model are consistent, or when the treatment and censoring probabilities are
> declared known. With one of them wrong, the correction rests on regressions on an estimated
> index, and the interval is valid only under conditions no fit can check. A known treatment with
> an estimated censoring model is not enough.

### 4.3 Scope and home

- **Home.** Hazard `LTMLE` (`survival_model="hazard"`, `targeting="per_horizon"`) on a held
  binary-treatment `TimeToEvent` design, exposed as `method="drtmle"`. The refusal in
  `DRTMLEMethod.estimator_kwargs` (`methods.py:1791-1799`, "DR-TMLE has no longitudinal
  derivation", F5) narrows: it stays for `LongitudinalTreatment`/`LongitudinalData` panels
  (time-varying covariates or decisions), competing causes, more than two arms, a continuous or
  policy treatment, `eliminate=`, `targeting="one_step"` (Díaz gives no universal submodel for the
  drift scores), `node_bounds=`, and `Separable`. Each refusal names what is missing.
- **Estimands.** Arm risks `1 − θ` at each requested horizon, each horizon targeted with its own
  drift equations (Díaz covers one `τ`; several horizons stack as `DRTMLE` stacks arms, a natural
  extension to state in the docs), risk difference, and risk ratio by the delta method. RMST and the
  simultaneous band over horizons: refuse in PR-F (stacking many horizons multiplies the
  reductions by `τ` and no source treats the band); a later PR can lift them.
- **Engine relation.** New functions in `hazard.py` beside `solve_per_horizon` (plan section 9
  separates them from PR-D). Today the hazard engine holds `1/(g G_k)` fixed in
  `HazardInputs.inverse` and fluctuates only the hazards. PR-F adds (i) the reductions of eqs. (7),
  (8) per node, (ii) fluctuation of `g_A` and of the censoring hazards along the eq. (7) scores, so
  `inverse` becomes part of the targeted state, and (iii) the corrected curve. With the guard off
  the estimator must reduce exactly to `per_horizon` hazard `LTMLE`.
- **Defaults.** Cross-fitted nuisances (Theorem 3), as `DRTMLE` defaults `cross_fit=True`,
  because row 7 is the worst measured DR-TMLE case. Reduced learners as in `DRTMLE`.
- **Docs.** A survival section in `docs/technical-reference/dr-tmle/theorem.md` (or a sibling
  page) with sections 2 and 3 of this note, the source-defect record if section 7 item 5
  confirms it, the corrected added-value claim, and a roadmap X91 part (f) update.

## 5. Checks and registered study

### 5.1 Exact-law and unit checks (fast tier)

| check | what it shows | what it cannot see |
| --- | --- | --- |
| reduction: guard off equals `per_horizon` hazard `LTMLE` to 1e-12 | the shared path | the drift blocks |
| both nuisances exact on a finite law: every drift block's coefficient is zero and the estimate is exact | the drift vanishes at the truth | everything about the blocks (exact-law blindness, CLAUDE.md) |
| **nonzero witness, branch G:** declared finite law, exact `π`, a wrong `ĥ` table, and an index that breaks a tie of `π_{0,k}` | each `D_{π,k}` block is nonzero at some `k`, the estimate is still exact, stored scores equal the reported corrections | a sign error in the curve |
| **nonzero witness, branch H:** exact `ĥ`, wrong `π` table (constant censoring hazard) | each `D_{h,k}` block is nonzero | as above |
| mutation controls: roll the node index of one drift column; swap `Ŝ(τ)/Ŝ(k)` for `Ŝ(τ)/Ŝ(k−1)`; flip the curve's sign | each fails the correction or the Gateaux check | none listed |
| influence curve equals the Gateaux derivative on a finite law, under live drift | the reported curve | conditioning terms (they are zero on a saturated law) |
| H1 pin: on the study law, `L_2(F_k)` and `L_2(h_k^⊥)` above a floor at every `k ≤ τ` (as `tests/unit/test_drtmle_h1_symmetry.py`) | the study law can detect the term | |
| refusal tests for every composition in 4.3 | pre-fit refusals with their texts | |

### 5.2 Registered study sketch: `survival-dr-tmle-one-inconsistent`

Law S: `W1, W2 ~ N(0, 1)`, `A ~ Bern(expit(0.6 W1 + 0.3 W2))` (or `Bern(0.5)` known for trial
cells), `K = 5`, `τ ∈ {3, 5}`, event hazard `expit(−2 + 0.5A − W1 + 2W2 + 0.1k)`, censoring hazard
`expit(−2.5 + 0.4 W1 + 0.6 W2)`. Non-H1 in both branches by the pin above. Truth by numerical
integration over `W`. Plain hazard `LTMLE` runs in every cell on the same draws. n = 1,000, 4,000,
16,000. A predicted term per cell computed before the run (as `_lra_mar_predict.py`).

| cell | `ĥ` | `ĝ_A` | censoring | case row | predicted verdict | policy |
| --- | --- | --- | --- | --- | --- | --- |
| both | pooled logistic, correct | logistic, correct | pooled logistic, correct | 1 | calibrated | gate |
| H2 control | GLM on `(A, W1)` (wrong) | known | known (needs `censoring_probabilities=` on the design or a study-local container) | 2 | calibrated | gate |
| trial, slow censoring | wrong | known | correct GLM plus logit offset `2 n^{−1/3} W2` | 3 | bias grows with `n` | must-fail control |
| parametric `π` | wrong | logistic | pooled logistic | 4 | SE ratio > 1 | reporting |
| data-adaptive `π`, cross-fitted | wrong | gradient boosting | gradient boosting | 6 | not established | reporting |
| `π` wrong, `h` parametric | correct pooled logistic | logistic on `W1` | constant hazard | 8 | not established | reporting |
| `π` wrong, slow `ĥ` | correct plus offset `2 n^{−1/3} W2` | wrong | wrong | 9 | bias grows with `n` | must-fail control |

Read per cell: bias/SD with MC SE, SE ratio, coverage, the predicted term/SD, and the paired
difference to plain `LTMLE`. The arm risks are the witnesses (contrasts can cancel, RM40 law M).
The gate is on cells "both" and "H2 control"; the rest publish verdicts under the `reporting`
policy and populate the docs' case table. Design review (Opus) before queueing.

## 6. Open questions for Eric and review

1. **Status option.** A (mirror `DRTMLE`, `influence_curve`, recommended), B (shown labelled), or
   C (withheld except known mechanisms)? If B, should `DRTMLE` take the same label?
2. **Expose `censoring_probabilities=` on `TimeToEvent`?** It is the only way to reach row 2 and
   the H2 study cell. Recommended, small, in PR-F.
3. **Is PR-F worth building** if section 7 item 4 shows the at-risk tilt (row 12)? Then the
   method adds nothing checkable over hazard `LTMLE`: rows 5 and 10 shrink to row 2, where the
   plain interval is already valid. Recommend deciding after the paper check and before code.
4. **Horizons.** Several horizons stacked in PR-F, with RMST and the band refused, or one horizon
   per fit as in the paper? Recommended: several horizons, band and RMST refused.
5. **Source defect.** If the Theorem 1 proof conditions on the pair, record it on the references
   page beside the Benkeser et al. (2017) and Díaz and van der Laan (2017) records.
6. **Plan text.** Correct section 8's "mirroring the shipped `DRTMLE` status" and the
   point-consistency claim (section 4.1).

## 7. Passages for the local paper-reading thread (arXiv:1709.00401v3; Stat Med 38(15))

1. Sec 2, eq. (1) and the text after it: whether `R_t = 1` means censored or observed, and whether
   censoring at `t` precedes the event at `t`.
2. The EIF display (Sec 2 or 3) and its sign convention, against `D(η)` in section 1 here.
3. Sec 3 and Remark 1: the exact second-order remainder, against section 2's `R(η̂)`.
4. **Eqs. (7) and (8), verbatim:** the outcome of each auxiliary regression, the conditioning
   variable (is it `ĝ_A(W)Ĝ_R(t, W)`, `ĝ_A` and `Ĝ_R` separately, `ĥ(t, W)`, `Ŝ(t, W)` or
   `Ŝ(τ)/Ŝ(t)`), the subpopulation (`A = 1`, at risk at `t`), any weights, and whether there is one
   regression per `t` or a pooled one over `t`.
5. **Theorem 1's proof (appendix):** the step that replaces the regression on the estimated index
   by the one on the true index. Does it condition on the pair `(ĝ, g_0)` or `(ĥ, h_0)`, and what
   order does it claim for the difference (`O_P(‖ĝ − g_0‖²)` as in Díaz and van der Laan 2017
   eq. (21), or a kernel-rate lemma)?
6. Conditions C1 to C4, verbatim, especially whether any condition is placed on the reductions'
   convergence to a regression on the *true* index.
7. Sec 5: which submodels are fluctuated (does it update `g_A` and `g_R`?), the iteration and
   stopping rule, and how the reductions are refitted between steps.
8. Theorems 2 and 3: the variance and the form of the corrected influence function.
9. The simulation section: the laws (continuous `W`? H1 by construction?), whether a one-wrong
   cell uses a data-adaptive consistent nuisance, and the reported coverage.
10. Whether the paper discusses known treatment or censoring mechanisms, and any differences in
    the published Stat Med version (journal access was not available to the 6a read either).

## 8. Paper check (plans #510, X91-sources.md section 6a)

The local read of arXiv:1709.00401v3 and its LaTeX source answered every item of section 7.

| item | finding | effect on this note |
| --- | --- | --- |
| 1 | $R_t = 1$ means censored at $t$; the event precedes censoring at $t$; $G(t) = \prod_{m<t}(1 - g_R(m))$ | the order matches the source of part B, the reverse of the wide container; PR-F must state the conversion |
| 2, 3 | the EIF (5) and the exact remainder match $D(\eta)$ and $R(\hat\eta)$ here, sign included | none |
| 4 | each auxiliary regression uses one scalar index on the $A = 1$ at-risk subpopulation, unweighted, one per node (or per node pair), never pooled over $t$; $C_g$ in the paper is $G_g$ | the [confirm] marks on section 2 are lifted |
| 5 | Theorem 1's proof drops $\sum_t E[A I_t \{\hat e_L - e_L\}/(\hat g_A \hat G(t))]$ as zero by iterated expectation while $\hat e_L$ is fitted on the estimated index. That term is first order in $\hat g - g_0$ when $h_1 \neq h_0$; the $h_1 = h_0$ branch drops an analogous term linear in $\hat h - h_0$ | the audit's verdict stands and the gap is located: the one-nuisance-consistent interval is not established outside H1 or level-set-preserving estimates |
| 6 | C1 to C4 quoted; C4 is a smoothing rate against the estimated-index target, and nothing ties it to the true index; the Donsker condition is C2 | none beyond item 5 |
| 7 | $g_A$, $g_R$ and $h$ are all fluctuated; the reductions are fitted once; stop at $\max\lvert\varepsilon\rvert < 10^{-4} n^{-3/5}$ | PR-F fluctuates all three, unlike hazard LTMLE, which holds the mechanism fixed |
| 8 | Theorem 2's IF is $D - D_L - D_R - D_A$; Theorem 3 cross-fits only the first iteration's steps 2 and 3 | the reported influence curve is the corrected one |
| 9 | simulation: continuous $W$ ($d = 10$), $n$ 400 to 4,900, 1,000 datasets; right nuisance is $\ell_1$ logistic on a rich dictionary, wrong is main terms; coverage only in a figure | the registered study can reuse this design |
| 10 | known mechanisms are not discussed beyond randomization by design | the known-mechanism row stays this note's own derivation |

The recommended scope of section 4 is unchanged. The status choice between mirroring `DRTMLE` (option A) and withholding is Eric's.

## 9. Eric's status choice (2026-11-09)

Eric chose option A: PR-F reports intervals as the shipped `DRTMLE` does (`influence_curve`), and the docs carry this note's case table. Withholding is not adopted.
