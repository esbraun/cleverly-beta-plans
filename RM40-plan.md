# RM40 plan: correct the DR-TMLE inference claim when one nuisance is wrong (rev 2.1, final)

Rev 2.1 adopts the delta check `RM40-plan-review-rev2.md` (N1-N7, N9; probe
`_rm40rev2_witness.py`). Section 13 maps each item. The plan is final: no further review round.
Rev 2 is saved as `_rm40_plan_rev2.md`. Where a rev-2 sentence below conflicts with section 13,
section 13 and the rev-2.1 edits in place win.

Rev 2 adopts `RM40-plan-review.md` (blocker T3; majors T1, C1, W1, D1, P1; minors T2, T4, S1, C2,
W2-W5, D2, Z1, R1; reviewer probes `_rm40rev_lawL.py`, `_rm40rev_finite.py`, `_rm40rev_se.py`)
and the orchestrator decisions of 2026-10-08 (kept verbatim at the end). Section 12 maps every
finding to its fix and its PR. Rev 1 is saved as `_rm40_plan_rev1.md`.

Row: new remediation row RM40, priority 0.2, after RM39 (section 8). Source finding:
`DRTMLE-dr-validity.md` (investigator, 2026-10-08) with `_drdr_*.py`, `_drdr_*.log` and
`_drdr_runs/*.csv`. Code and docs read at `origin/main` = `572501b8`. X15 read on
`origin/agent/beta-x15`. **Both PRs branch from `origin/main` after X15 merges** (decision Q3/Q4).

Source reads by the plan author: PMC5793673 formula images for Appendix B and the bivariate
mirror (`_x21_verify_src/bk_eq/`). Not read by the plan author or the investigator: Appendix A's
own displays and its rate list (RM19 transcribed them into `theorem.md`), WP 356 (blocked), and
arXiv:1901.05056 Appendix F. Section 2.6 says what the implementer must read.

---

## 0. Two PRs

| PR | branch | scope | stands alone because |
| --- | --- | --- | --- |
| **RM40a** (claims) | `agent/beta-rm40a` | theory and case table in `theorem.md`; every claim site of section 1 (docs, docstrings, the runtime `score_check` text, test prose, markdown cells of four notebooks); the `references.md` limitation record; the composite route (unconditionally, Z1); the missing-data routes after step 0c; the two fast tests (conditioning-term witness, H1 symmetry); the RM40 roadmap row with only RM40b's parts left open; the F5 sentences. Archived attribution: "withdrawn, under re-examination in [RM40](../../roadmap.md#rm40-correct-the-dr-tmle-inference-claim-when-one-nuisance-is-wrong)" (the roadmap anchor; RM40b is not a roadmap ID, N7) | it cites only the derivation, its own fast tests, X15's registered known-mechanism DR-TMLE study, the registered `multi_arm_drtmle` study, and the investigation's simulations, committed as a non-registered probe (section 3.9). It names no RM40b study and reads no RM40b probe. No code behavior changes |
| **RM40b** (evidence) | `agent/beta-rm40b` | the registered witness study, its design and rule tests, the new verdict family; the HGB diagnosis (step 0b); the drift-attribution probe (section 6) and the text that replaces "withdrawn"; the DR-TMLE tutorial redesign with re-execution (Q6); the case table's evidence column gains the study | it builds on RM40a's text. It delivers the row, which then leaves `docs/roadmap.md` |

RM40a lands as soon as it is reviewed. RM40b's study waits for a free machine (RM39 keeps 0.1).

---

## 1. Claim sites (verified at `572501b8`; re-grepped for rev 2)

Re-grep terms: doubly robust inference, robust for inference, union model, survive(s) one,
protect(s/ion), weaker conditions, stays valid, one bad/inconsistent/badly, only one nuisance,
hard to fit, whole point, whole first-order, recovers the truth despite, entitled to be believed,
protected by the correction. Every hit about DR-TMLE inference is below. Hits about plain-TMLE
point double robustness, survival, HC0, and MAR attributable effects (`references.md:545`) are
correct and stay.

### 1.1 Docs (RM40a)

| file | lines | current text (short) |
| --- | --- | --- |
| `dr-tmle/theorem.md` | 62 | Theorem 1 "Suppose either `Q̄ = Q̄_0` or `g = g_0`" (correct; needs a pointer) |
| same | 232 | composite base result "asymptotically linear ... when either `Qbar` or `g` is consistent" |
| same | 340-381 | remainder transcription; "The paper's rate conditions are illustrative, not necessary"; no statement that `R_{3,n}`, `R̃_{5,n}` are linear. Line 343 prints `R̃_{5,n}` with `(Y − Q̄_n)` where the published display has `(Q̄_0 − Q̄_n)` (equal under `P_0` because of the leading `A`). Line 360 transcribes `Q̄_{0n,r}` without `A = 1` (equal by 2.1; reconcile in step 0) |
| `dr-tmle/index.md` | 13-25, 27-31 | "conditional on ... adequate primary and reduced-regression fits"; "aims at asymptotic linearity when one primary nuisance is inconsistent, so its interval needs weaker conditions" |
| same | **41-42** | "Ordinary TMLE is doubly robust for consistency and singly robust for inference, and that distinction is the whole of what this variant is for" |
| same | 64-71, 73-78, 80-81 | "valid inference can survive one inconsistent primary nuisance"; table "an interval entitled to be believed under weaker conditions"; "The union model it stays valid over" |
| same | **102-104** | "That fixed dimension is the whole argument: the reduced regressions can be estimated fast enough whether or not the primary nuisances can" |
| same | **131-135** | "**One guard removes the whole first-order remainder; two over-correct.**"; "Asymptotically at most one of the two errors fails to vanish, so at most one projection is non-negligible" |
| same | 195-201 | "in each half of the union model the corrected curve is the efficient influence function" (exact-law Gateaux check; true because the consistent nuisance separates every cell) |
| `dr-tmle/nuisance-conditions.md` | 3-23 | "The union condition ... is assumed and not checked"; "where the guarantee is bought"; archived `0.880` reading |
| `dr-tmle/diagnostics.md` | **55-59** | "with **exact** reduced regressions ... the estimator recovers the truth *despite misspecified primary nuisances*, which is the whole point of the variant" |
| same | 73-75 | "Use this estimator where you have a reason to think one primary nuisance is badly estimated; that is the regime it was derived for" |
| `dr-tmle/supported-estimands.md` | 176-179 | stratified: "The marginal estimate is therefore valid" |
| `dr-tmle/validation-programme.md` | 28, 37-43 | "The interval beats a plain TMLE's ... where one nuisance is badly estimated"; "The second-order remainder that Theorem 1 assumes negligible does not vanish at these sizes" |
| `point-treatment-tmle.md` | 28, 526 | routing row "you expect one nuisance to be inconsistent and still want an interval -> DR-TMLE"; "states why it stays valid". (X15's `:628` "or `DRTMLE`" is dropped by X15 before merge, decision Q5. RM40a re-checks it and X15 plan C3's other landing sites after the merge) |
| `technical-reference/evidence.md` | **224-228** | "keeps the deliberately misspecified-outcome/correct-observation half of the union model as repeated-sampling evidence" (the "correct" half is an exact law table) |
| method-evidence pages | see 3.4 | no page says the canonical and stratified laws are H1, or that the missing-data drift cells hand an exact table |
| `docs/references.md` | 1929-1944 | Benkeser (2017) entry: "Appendix B gives rates of `o_P(n^-1/4)` ... as one sufficient condition"; no limitation record |
| `docs/roadmap.md` | **F5, step 4 (about line 1416)** | "a registered study with one-wrong and both-wrong coverage cells" (needs a declared reading from the case table and a non-H1 or H2 design) |
| `docs/examples/dr-tmle.ipynb` | markdown cells 0, 1, 10, 16, **25**, 29, 31, 32 | title "an interval when the assignment model is in doubt"; "can protect the interval when one nuisance model converges to the wrong limit"; cell 25 "A passing check therefore does not show that the extra equations protect the interval"; cell 29 "DR-TMLE protects the interval against one badly fitted nuisance"; cell 32 cites canonical cells without "H1 law" |
| `point-treatment-tmle.ipynb` 811, `collaborative-tmle.ipynb` 1418, `cross-fitting.ipynb` 1496 | markdown | route "one nuisance inconsistent, still want an interval" to DR-TMLE |

### 1.2 Source and tests (RM40a; text only)

| file | lines | current text |
| --- | --- | --- |
| `src/cleverly/estimators/drtmle.py` | 1 | "a TMLE whose *interval* survives one bad nuisance" |
| same | **5-17** (module warning) | "valid **conditional on** the caller obtaining adequate primary *and reduced-regression* fits" |
| same | **19-28** (item 1) | "with **exact** reductions the estimator recovers the truth despite misspecified primary nuisances" (true because `WRONG_G`/`WRONG_Q` take distinct values on three cells, so `σ(ĝ) = σ(W)`) |
| same | 29-42 (item 2), 70-76, 94-108 | archived attribution; "this class closes that second gap"; "entitled to be believed under weaker conditions"; "stays valid where a plain TMLE's stops being valid" |
| same | 284-304 (class) | "an interval that stays valid when only one of the two nuisances is consistently estimated" |
| `src/cleverly/estimators/reduced.py` | 1-8, 36-40 | "buys an interval that stays valid when only one of them is consistent"; "what survives a solved score equation is a **product** ... a univariate rate suffices however badly the primary nuisances do" |
| `src/cleverly/fluctuation/reduced.py` | 9-10 | "buy an interval that survives one inconsistent nuisance" |
| `src/cleverly/inference/influence.py` | 1412, **1440-1458**, 2155 | "entitled to be believed under weaker"; "In each half of the union model ... the corrected curve *is* the efficient influence function row for row ... That is what 'an interval valid when only one nuisance is consistent' means, written as an identity"; "the price of an interval that survives one bad nuisance" |
| `src/cleverly/methods.py` | **790**, **881**, 903 | CTMLE See Also "DRTMLEMethod : The other correction for a mechanism that is hard to fit"; `guard` "Nuisance components protected by the correction"; DRTMLE See Also "CollaborativeTMLEMethod : The other correction for a mechanism that is hard to fit" |
| `src/cleverly/validation/score.py` | 439-443 (comment), 451-454 (**runtime text**) | "that is exactly the case the variant is not for"; "entitled to be believed under weaker conditions than D*" |
| `tests/unit/test_drtmle_fit.py` | 3, 341-342 | "The statistical claim -- that the interval stays valid when one nuisance is inconsistent"; "an influence curve entitled to be believed when only one nuisance is consistent" |
| `tests/unit/test_influence_gateaux_drtmle.py` | 18, 34 | "the check belongs in the union model"; "valid when only one nuisance is consistent" means |
| `tests/unit/test_oracle_reductions.py` | docstring, 270 | "one guard removes the whole first-order remainder" |
| `tests/unit/test_remainder_drtmle.py` | 12-16, 55, 366 | "Doubly robust inference ... repairs that"; "One guard removes the whole first-order remainder"; "That is what 'doubly robust inference' buys" |
| `tests/studies/drtmle_properties.py` | 29-38 | "a second-order remainder ... which is what Theorem 1 predicts" (true on the H1 law; say so) |

### 1.3 Sites added in rev 2.1 (N2; RM40a)

| site | text | change |
| --- | --- | --- |
| `docs/examples/dr-tmle.ipynb` cell 1, DR-TMLE row | "Theorem 1 of Benkeser et al. (2017) makes the non-cross-fitted estimator asymptotically linear. The theorem needs rate conditions on the outcome fit and the reduced regressions" (column "when the assignment model converges to the wrong limit") | **replace** this sentence (do not append; 3.7) |
| same, cell 22 | "so this law does not show the failure that DR-TMLE guards against"; "The term that the extra equations remove was therefore already small" | "so this law does not show a gap between the two intervals"; "The part of the term that the extra equations remove, the part that is a function of the consistent nuisance, was therefore already small" |
| `tests/unit/test_remainder_drtmle.py:546-552` (class docstring) | "why the reduced regressions may be estimated at univariate rates however badly the primary nuisances do: what survives a guard is a **product**" | as `reduced.py:36-40`: a product only when the consistent nuisance's error keeps the level sets of its truth (or H1); otherwise a term linear in that error remains |
| same, **55-66** (whole block) | "at most one of the two errors fails to vanish and so at most one projection is non-negligible" | as `index.md` 131-135: true on a finite law whose consistent nuisance separates every cell; on a continuous law the conditioning term can remain |
| `tests/unit/test_influence_drtmle.py:3` | "The variance is the whole of what this variant buys" | add "and the interval it buys is valid in the cases the contract lists" |
| `docs/technical-reference/dr-tmle/index.md:76` (table row 2) and `src/cleverly/validation/score.py:439-443` (comment) | "This is the case the variant is not for"; "that is exactly the case the variant is not for" | "The corrections add cost and no asymptotic gain here." (Both-consistent is now the main case where the interval is established.) Supersedes the 3.6 score.py comment row |
| `src/cleverly/estimators/drtmle.py:477` | "reductions taken at the sampling law leave a first-order remainder a single guard no longer removes" | add "on the exact law" |
| `docs/roadmap.md` F5 (about line 1384; line numbers moved at `934fe866`) | "Ordinary-TMLE implementations do not establish collaborative or doubly robust inference for these compositions" | "Ordinary-TMLE implementations do not establish the C-TMLE or DR-TMLE corrections for these compositions" |
| **`dr-tmle/theorem.md:95-192`** (audit; the randomized missing-outcome contract, conditions row `:175`, the multi-arm contract table) | Díaz and van der Laan's Theorem 2 read as one-wrong validity | 3.1 item 6 (now unconditional) |
| `dr-tmle/theorem.md:194-280` (audit; the composite contract) | Benkeser Theorem 1 on `C_a` "when either `Qbar` or `g` is consistent" | 3.1 item 5; the case table applies with the composite mechanism `g_{c,a}` as the index |
| `src/cleverly/estimators/reduced.py:37-41` (audit cites 37-41; rev 2 cites 36-40, the same sentence) | "what survives ... is a **product**" | covered by 3.6 |
| consumers that inherit a DR-TMLE interval (audit): `variable_importance` with a `DRTMLE` (`variable_importance.py:170-178` refuses only non-inferential statuses), E-values, truncation curves (`validation-methods.md`, the retarget sections near `:222-224` and `:355`), the full-refit bootstrap percentile range | each page or docstring that describes a DR-TMLE fit's result | where the text claims or implies DR inference, add one sentence: "On a `DRTMLE` fit this result inherits the fit's interval, which is valid with one wrong nuisance only in [the listed cases](...)". The implementer greps `validation-methods.md`, `user-guide/results-assessment.md`, `src/cleverly/validation/variable_importance.py`, the E-value module and the bootstrap pages for DRTMLE/DR-TMLE and records each site or "no claim" in the PR body |

No change (reviewer, API vocabulary or plain-TMLE statements): `sensitivity/omitted_variable.py:190`,
`index.md:119`, `drtmle.py:193`, `validation-methods.md:2074`, `evidence.md:35`,
`validation/nuisance.py:11`, `tmle.py:35`, `targeting.md:200`, `reduced.py:514`.

Pins of the runtime text: `tests/unit/test_drtmle_fit.py:245` and `:764` (keep the phrase
"Validity is not efficiency"), `tests/unit/test_estimated_weight_status.py:84` (asserts the old
phrase is absent on the estimated-weight path; make it assert the new phrase is absent).

Naming decision (record once in the PR body): the source's title "Doubly-robust inference" stays
as a section name in `references.md`, `technical-reference/index.md:34` and the `drtmle.py`
title line, because it names the source. Every *claim* of one-wrong validity changes.

Not affected: `README.md:117-118, 155`, `targets/builtin.py:82` (point consistency), the
correction-check `contract` line (truncation), `data/weighting.py:108` (a heading),
`targeting.py:1469` and `tmle.py:4323`, `influence.py:1383` (they name the method, not a claim).

---

## 2. The corrected theory (RM40a writes it; RM40b adds evidence)

Arm 1 throughout; arm 0 is symmetric. `Q̄` and `ḡ` are the limits of `Q̄_n` and `g_n`.
`Q̄_{0,r} = E_0[Y − Q̄ | A = 1, g_0(W)] = E_0[Q̄_0 − Q̄ | g_0(W)]`. `F = Q̄_0 − Q̄ − Q̄_{0,r}`.
The tables state the **univariate** reduction (the default). Section 2.5 covers the bivariate one.

### 2.1 The exact identities

**Appendix A (`R_{3,n}`).** `Q̄_{0n,r}(w) = E_0{Y − Q̄_n | A = 1, g_n(W) = g_n(w), g_0(W) = g_0(w)}`.
On a level set of `(g_n, g_0)` the probability `P(A = 1 | W) = g_0` is constant, so conditioning on
`A = 1` leaves the law of `W` unchanged there, and `Q̄_{0n,r} = E_0[Q̄_0 − Q̄_n | g_n, g_0]`. The factor
`(g_0 − g_n)/g_0` is a function of `(g_n, g_0)`. The tower rule gives, with no approximation:

```text
R_{3,n} = P_0[ (Q̄_{0n,r} − Q̄_{0,r})/g_0 · (g_0 − g_n) ] = P_0[ (Q̄_0 − Q̄_n − Q̄_{0,r})/g_0 · (g_0 − g_n) ]
```

The first factor tends to `F`, which is zero only when `Q̄_0 − Q̄` is a function of `g_0`. So
`R_{3,n}` is **linear** in `g_n − g_0`. With the paper's own `R_{4,n}` premise (the fitted
reduction converges to `Q̄_{0,r}`), `R_{3,n}` is the first-order leftover of the estimator (T2a;
the reviewer's full expansion: `ψ_n − ψ_0 = (P_n − P_0)(D* − D_A) + P_0[(g_0 − g*)/g* · (Q̄_0 − Q̄* − Q_r)]`,
whose last term is `R_{3,n} + R_{4,n}` up to second order). The paper's gloss puts `o_p(n^-1/4)`
on `‖Q̄_{0n,r} − Q̄_{n,r}‖_2`. For an error that breaks the level sets of `g_0`, that norm stays of
order one. The gloss is a correct implication whose premise fails in the generic one-wrong case.

**Only the bias of the error matters for the bias (T2b).** The stochastic part of `g_n − g_0` has
mean zero. It acts like the projection of 2.4 and moves the variance. A first-order bias needs a
bias of `g_n` of order `r_n ≫ n^-1/2` in the direction `F/g_0`.

**Finite-support laws (T2a).** On discrete covariates, an estimate that breaks a tie of `g_0` can
let the *exact* reduction `E[· | ĝ]` recover the whole residual, so `R_{4,n} = −R_{3,n}` and the
leftover vanishes. The case table is stated for laws where the conditional mean given `g` is
continuous in `g`. The fast witness (section 4) hands in the limit reduction for this reason.

**Appendix B (`R̃_{5,n}`).** The paper states the exact step for the mirror branch:
`P_0{(Q̄_n − Q̄_0)(g − g_0)/g} = −P_0{(Q̄_n − Q̄_0)(A − g)/g} = −P_0{g_{2,0n,r}(Q̄_n − Q̄_0)}`, with
`g_{2,0n,r}` and `g_{1,0n,r}` conditioning on `(Q̄_n(W), Q̄_0(W))`. Its display of the term:

```text
R̃_{5,n} = P_0[ ( A·g_{2,0n,r}/g_{1,0n,r} − A·g_{2,0,r}/g_{1,0,r} ) · (Q̄_0 − Q̄_n) ]
```

The reviewer and the investigator independently reduced the estimator's leftover after equation
(10) to `P_0[h·(Q̄_0 − Q̄_n)]` with `r = (g_0 − ḡ)/ḡ`, `h = r − g_0 E[r | Q̄_0]/E[g_0 | Q̄_0]`,
`E[h | Q̄_0] = 0`. It is linear in `Q̄_n − Q̄_0`. Simulation: predicted 0.82/1.04/1.31 SD, measured
0.88/1.13/1.34 (non-registered probe).

### 2.2 When the term is `o_p(n^-1/2)` (univariate reduction)

| condition | outcome branch (`Q̄` wrong) | mirror branch (`g` wrong) | checkable from a fit |
| --- | --- | --- | --- |
| both nuisances consistent at the product rates | the first factor shrinks too | same | no (the ordinary TMLE rate condition) |
| H2: the consistent estimate keeps the level sets of its truth | `g_n = g_0`, or `g_n = φ(g_0)` | `Q̄_n = φ(Q̄_0)` | yes for a declared known mechanism; otherwise no |
| H1 | `Q̄_0 − Q̄` is a function of `g_0` | **`1/ḡ − 1/g_0` is a function of `Q̄_0`** (T1; equivalently `h ≡ 0`) | no |
| negligible bias | the bias of `g_n` along `F/g_0` is `o(n^-1/2)` | the bias of `Q̄_n` along `h` is `o(n^-1/2)` | no |

**Arm 0, stated once (N9).** Arm 0 replaces `g` by `1 − g` throughout. Its outcome-branch H1 is
`Q̄_0(0, ·) − Q̄(0, ·)` a function of `g_0`; its mirror H1 is `1/(1 − ḡ) − 1/(1 − g_0)` a function of
`Q̄_0(0, ·)`.

(T1: "`ḡ` constant on the level sets of `Q̄_0`" is not sufficient. On law L with `ḡ = E[g_0]`,
`L2(h) = 0.305` and the mirror term is `0.0426` for a perpendicular offset; `_rm40rev_lawL.py`.)

`g_n = φ(g_0)` with `φ` not the identity is the one one-wrong case where the DR-TMLE interval
holds and the plain TMLE interval does not: TMLE's leftover `P_0[(g_0 − g_n)/g_0 · E(Q̄_0 − Q̄ | g_0)]`
is first order there, and equation (9) removes it (T4).

### 2.3 The case table (univariate reduction; binary treatment; per arm for more arms)

| case | conditioning term | reported interval | evidence in RM40a | added by RM40b |
| --- | --- | --- | --- | --- |
| both consistent at the product rates, plus the reduced-regression and solve conditions | second order | valid (Theorem 1) | registered both-correct cells (canonical, stratified, multi-arm) | none |
| `Q̄` wrong, `g` declared known | `R_{3,n} ≡ 0` (equation (9) moves `g*` along `Q_r/g_0`, a function of `g_0`) | valid. The ordinary TMLE interval is valid too | Theorem 1 at `g_n = g_0`; X15's registered known-mechanism DR-TMLE study (guards `Q`, `Qg`, `g`, none, wrong outcome regression; SE ratios 0.97-0.98) | the paired known-`g` arm |
| `Q̄` wrong, `g_n = φ(g_0)` or H1 | 0 | valid under the remaining rates | the derivation; the paper law is H1 (2.7, symmetry test) | none |
| `Q̄` wrong, `g` a correctly specified fixed-dimension parametric model fitted by maximum likelihood, in sample or cross-fitted | `O_p(n^-1/2)`, linear in the score | **conservative**: asymptotically linear, reported variance too large by `c'I^{-1}c` (2.4) | the derivation; the non-registered probe (in-sample ATE SE ratio 1.136-1.149 over n = 1k, 4k, 16k, coverage 0.97-0.98); `multi_arm_drtmle` (non-H1, correct multinomial GLM, SE ratios 1.00-1.04) does not contradict it | the conservative cells |
| `Q̄` wrong, `g` with a bias of order `r_n ≫ n^-1/2` along `F/g_0` | order `r_n` | **not established**. A constructed level-set-breaking error of order `n^-1/3` produced a bias that grows with `n` (non-registered probe: −0.66, −0.84, −1.22 SD; coverage 0.928, 0.918, 0.867 at 1k/4k/16k) | the identity; the probe | the slow-`g` control |
| `g` wrong, `Q̄` a correctly specified parametric model | `O_p(n^-1/2)` | not established: an extra first-order term of no fixed sign (the target depends on the `Q̄` parameters; variance change `−2b'I^{-1}E[σ²X] − b'I^{-1}b`) | the derivation only | none |
| `g` wrong, `Q̄` with a bias along `h` of order larger than `n^-1/2` | linear | **not established**. A constructed error produced a growing bias (non-registered probe: −0.88, −1.13, −1.34 SD) | the identity; the probe | the mirror control |

One sentence below the table: "No fit can tell which row it is in, except a declared known
mechanism."

**Routes (rev 2.1, audit).** DR-TMLE is the only shipped family that publishes an interval exposed
to the linear term, on three routes. The status stays `influence_curve` on all three (decision
Q2).

| route | index of the conditioning term | one-wrong interval established when | non-registered evidence | RM40b cell |
| --- | --- | --- | --- | --- |
| complete outcome (binary, multi-arm, strata, fixed weights, clusters; both reductions) | `g_n` (outcome wrong), `Q̄_n` (mechanism wrong) | the table above | `drdr_summary.log` | law L cells |
| randomized missing outcome (`randomized=True`, or `treatment_probabilities=` with `delta=`; Díaz and van der Laan 2017) | the product `ĝ_A ĝ_Delta` (eq. (21) of their proof) | the product mechanism is known. A known `g_A` alone is not enough | `lra_summary.log` (`ey[1]` −0.24, −0.60, −0.98 SD) | `mar_q_wrong_pi_slow` |
| composite indicator (observational `delta=`, `treatment_delta=`) | the composite mechanism `g_{c,a}` | the table above, applied to `C_a` | the complete-outcome probe applies (same theorem on a recoded treatment) | none (shared theory) |
| consumers of these intervals (`variable_importance`, E-values, truncation curves, full-refit bootstrap) | inherited | as the fit | none | none |

**Release claim (RM40a writes this paragraph; S1, T4, W5).** Under both-consistent nuisances, and
under DR-TMLE's own reduced-regression and solve conditions, the interval is valid. With one
nuisance inconsistent, the two extra equations remove the part of the first-order remainder that
is a function of the consistent nuisance. The rest, `R_{3,n}` or `R̃_{5,n}`, stays first order. The
one-wrong interval is valid for a declared known mechanism, conservative for a correctly
specified parametric mechanism, and valid where the consistent estimate keeps the level sets of
its truth or where H1 holds. No fit can check the last two. A constructed level-set-breaking error
produced a bias that grows with `n`.

### 2.4 The projection derivation (parametric `g`, `Q̄` wrong)

For a logistic MLE with design `X`, `g_n − g_0 ≈ g_0(1 − g_0)X'(β_n − β_0)` and
`β_n − β_0 ≈ I^{-1}P_n S`, `S = X(A − g_0)`. So `R_{3,n} ≈ −c'I^{-1}P_n S` with
`c = P_0[F(1 − g_0)X]`. With `D_Y → 0` (`g_{2,0,r} = 0` at `g = g_0`):
`Cov(D*, S) = P_0[(1 − g_0)(Q̄_0 − Q̄)X]` and `Cov(D_A, S) = P_0[Q̄_{0,r}(1 − g_0)X]`, so
`Cov(D^{*,#}, S) = c`. The estimator's curve is `D^{*,#} − c'I^{-1}S`, the `L_2` residual of
`D^{*,#}` on the score span, with variance `Var(D^{*,#}) − c'I^{-1}c`. Arm 0 flips both signs, so
the ATE curve is again a residual. Three facts from the same algebra (reviewer):

- it holds for any fixed reduction limit, because `D* − D_A(Q_r)` has mean zero at every `g` in
  the model, so the conservative case does not need a consistent reduction;
- cross-fitting gives the same projection, because `(1/V) Σ_v P_{n,−v} S = P_n S`. The probe's
  cross-fitted excess (1.231, projected 1.047, R = 400) is within noise of that. The page does not
  claim the projection explains all of it until RM40b measures it;
- a positive semidefinite excess in the reported covariance also makes the simultaneous band
  conservative (Anderson's inequality). One sentence, because `simultaneous=` exists.

Equation (9) moves `g` along `Q_r/g`, a function of `g_n`, and adds second-order terms only. The
steps are standard (MLE linearization, a fixed-dimension stacked equation, `L_2` projection). The
docs present the derivation as the repository's and cite no external projection theorem unless
the implementer reads one first-hand. Predicted on law L: ATE 1.185 at the Q-GLM limit; the probe
pools to **1.144 ± 0.015** (2.7 SE below). The gap is an open diagnostic for RM40b (5.6).

### 2.5 The bivariate reduction

The bivariate mirror has the same linear structure: `R_{5n} = −P_0{(g_{0n,r} − g_{0,r})/g · (Q̄_n − Q̄_0)}`
with `g_{0n,r} = E[A | Q̄_n, Q̄_0, g]`. Its conditioning set includes `g_n`, so its H1 condition
differs. RM40a states that the linearity holds for both reductions and that the case table's H1
column is for the univariate reduction. It tabulates no bivariate H1 condition unless the
implementer derives it and pins it in the witness test.

### 2.6 Sources and what the implementer must read

| source | status | RM40 use |
| --- | --- | --- |
| Benkeser et al. (2017), *Biometrika* 104(4):863-880, PMC5793673 | Theorem 1 and Appendix B displays read for this plan | Theorem 1; Appendix B's mirror identity and `R̃_{5,n}`; the bivariate mirror |
| same, Appendix A displays and its rate list | read by RM19 only (transcribed in `theorem.md:340-381`) | step 0: the implementer fetches PMC5793673 anonymously and reads them. If the fetch fails, the record attributes Appendix A to RM19's reading (3.5) |
| WP 356 | not readable | not cited by RM40 |
| arXiv:1901.05056 Appendix F (v) | not read by this plan | cite only if read first-hand |
| Díaz & van der Laan (2017) arXiv v1, Theorem 2 and Condition 3 (pp. 15-20) | step 0c (RM40a) | decides the randomized missing-outcome text (3.1 item 6) |

### 2.7 Why no registered study can detect the term

The paper's Section 5.1 law (`W1 ~ U(−2, 2)`, `W2 ~ Bern(0.5)`, `L = −W1 + 2W1W2`,
`g_0 = expit(L)`, `Q̄_0 = expit(0.2A + L)`) is invariant under `(W1, W2) -> (−W1, 1 − W2)`. If
`(b_0, b_A, b_1, b_2)` is the main-effects MLE limit, so is `(b_0 + b_2, b_A, −b_1, −b_2)`; strict
concavity gives `b_1 = b_2 = 0`. Outcome branch: `Q̄_0 − Q̄` is a function of `L`, hence of `g_0`.
Mirror branch (T1): `ḡ` is constant, and `g_0` and `Q̄_0(a, ·)` are both functions of `L`, so
`1/ḡ − 1/g_0` is a function of `Q̄_0`. H1 in both branches. The stratified law keeps the symmetry
with `V` fixed, so it is H1 per stratum. The missing-data drift cells hand the consistent nuisance
as an exact law table (H2). `multi_arm_drtmle` is non-H1 with a correct multinomial GLM: its term
is nonzero but its verdicts cannot detect a conservative interval (the coverage rule is a floor,
the SE screen is 0.8-1.2). Wording: no registered study's verdict can **detect** the term (not
"no study has a nonzero term").

---

## 3. RM40a text changes per file

All reader-facing text follows the STE rules of `CLAUDE.md`. Drafts are starting text; the
implementer runs the prose tool. RM40a names no RM40b study.

### 3.1 `docs/technical-reference/dr-tmle/theorem.md`

1. After Theorem 1 (line 62 block), a fourth "read off it" bullet: "the remainder conditions do
   not follow from the union condition and the rates. [The conditioning terms](#the-conditioning-terms-are-linear-in-one-error)
   shows why."
2. Line 343: print `R̃_{5,n}` with `(Q̄_0 − Q̄_n)` as published; one sentence on the equal `P_0`
   value. Line 360: reconcile `Q̄_{0n,r}`'s `A = 1` with the Appendix A display read in step 0.
3. Lines 370-381: keep the transcription. Replace "The paper's rate conditions are illustrative,
   not necessary" by "The paper states these rates as sufficient conditions. The next subsection
   shows that two of them need not hold when one nuisance is wrong."
4. New subsection `### The conditioning terms are linear in one error`: 2.1 (identities, T2a/b
   sentences, the finite-support note), 2.2 (table), 2.3 (case table with the "evidence in RM40a"
   column only), 2.4 (derivation), 2.5 (one sentence), and the release paragraph. Opening draft:

   > `R_{3,n}` and `R̃_{5,n}` are not products of two errors. Each one is linear in the error of
   > the consistent nuisance. The rates above make neither term negligible when the other
   > nuisance is wrong. The table below states when each term vanishes.

   The non-registered probe is cited by its committed path (3.9) with "not a registered study".
5. Line 232, composite base result (Z1, unconditional): "asymptotically linear with curve
   `D* − D*_Q − D*_g` under the theorem's score and remainder conditions. Both nuisances consistent
   meet them. With one nuisance wrong, [the conditioning terms](#...) limit the claim to the cases
   listed there, applied to `(W, C_a, C_a Y)` with the composite mechanism." Add one sentence
   under the case table that it applies to the composite indicator arm by arm.
6. Randomized missing outcome and "More than two arms", `theorem.md:95-192` (rev 2.1: Outcome A
   is **confirmed** by the audit `LINEAR-REMAINDER-AUDIT.md`; step 0c becomes the implementer's
   first-hand confirmation of the cited step, not a branch). The section's contract rows (the
   conditions row at `:175`, the "base result" row, and every sentence that reads Theorem 2 as
   one-wrong validity) gain the correction. Draft: "The proof of Theorem 1 in Díaz and van der
   Laan (2017), Appendix A.1, replaces a conditional mean given the pair `(g_0, ĝ)` by one given
   `g_0`, and bounds the difference as second order (eq. (21)). The difference is linear in
   `ĝ − g_0`. Lemma 1 and Theorem 2 inherit the step. With the outcome regression wrong, the
   interval is therefore valid when the product mechanism `g_A g_Delta` is known. A known `g_A`
   alone is not enough, because the observation mechanism is estimated. For a correctly specified
   parametric observation mechanism, the projection argument of [the conditioning terms](#...)
   applies; no study measures it. For a data-adaptive observation learner the interval is not
   established. A non-registered probe found an arm-mean bias that grows with `n`
   (`reviews/rm40/lra_summary.log`: `ey[1]` −0.24, −0.60, −0.98 SD at n = 1k, 4k, 16k, SE ratio
   near 1). The ATE cancelled on that law, because both arms' errors moved the same way." The
   mirror branch (`r̂_{A,0}`, `r̂_{M,0}` conditioned on `(m_1, m̂)`) gets one sentence: "The mirror
   branch has the same structure; no probe measured it."
7. The known-mechanism section that X15 adds: one sentence, "This is the case where the
   one-wrong DR interval is established. The ordinary TMLE interval is valid here too."

### 3.2 `docs/technical-reference/dr-tmle/index.md`

| lines | change |
| --- | --- |
| 11-25 | "conditional on adequate primary and reduced-regression fits" -> "conditional on Theorem 1's conditions. With one nuisance wrong, adequate fits are not enough: [the conditioning terms](theorem.md#...) decide." Add the release paragraph (five sentences) |
| 27-31 | "It removes the part of the first-order remainder that is a function of the consistent nuisance. The interval is established with one wrong nuisance only in the cases [the theorem](theorem.md#...) lists." |
| **41-42** | "Ordinary TMLE is doubly robust for consistency and singly robust for inference. DR-TMLE narrows that gap. It closes it only in the cases the theorem lists." |
| 64-71 | keep the plain-TMLE remainder argument. Line 70-71: "DR-TMLE solves two further score equations. They remove the part of that first-order remainder that is a function of the consistent nuisance. The part that is not, `R_{3,n}` or `R̃_{5,n}`, stays first order." |
| 73-78 | row 1: "an interval that is valid for a known mechanism and conservative for a correctly specified parametric mechanism. With a data-adaptive learner it is not established". Row 3: drop "The union model it stays valid over" |
| **102-104** | "That fixed dimension makes the reduced regressions estimable at a univariate rate. It does not control the conditioning term, which conditions on the true nuisance as well (`theorem.md`)." |
| **131-135** | retitle "**On a finite law whose consistent nuisance separates every cell, one guard removes the whole first-order remainder; two over-correct.**" Keep the arithmetic. Replace "Asymptotically at most one of the two errors fails to vanish, so at most one projection is non-negligible" by "On a continuous law one guard removes the projection on `σ(ĝ)` only, and the conditioning term can remain. [The theorem](theorem.md#...) lists when it vanishes." |
| 195-201 | keep "in each half of the union model"; add "These exact laws let the consistent nuisance separate every cell, so the conditioning term is zero on them. `tests/unit/test_conditioning_remainder_drtmle.py` adds a law where it is not." (T3 wording) |

### 3.3 Other DR-TMLE pages and routing

| file | change |
| --- | --- |
| `nuisance-conditions.md` 3-6 | "The union condition is not enough. The release claim rests on the rate conditions and on the conditioning terms of [the remainder section](...). With one nuisance wrong, those terms vanish only in the cases that section lists." |
| same 17-23 | "where the guarantee is bought" -> the reduced regressions estimate conditional means given the *estimated* nuisance, and a univariate rate does not control the conditioning term. Archived `0.880` sentences: keep the measurement, replace the reading by "Its attribution is withdrawn and under re-examination in [RM40](../../roadmap.md#rm40-...)" |
| same, new bullet (C2) | "**A flexible learner for the consistent nuisance does not buy the one-wrong interval.** Its bias must keep the level sets of the truth, or be negligible in the direction the theorem page names. No fit can check either. Declare a known mechanism where the design gives one." |
| `diagnostics.md` **55-59** | "on a law where the consistent nuisance separates every cell, the estimator recovers the truth despite misspecified primary nuisances. On a continuous law the exact reduction conditions on less than `W`, and a conditioning term remains ([theorem](theorem.md#...))." Drop "which is the whole point of the variant" |
| `diagnostics.md` 73-75 (C2) | "Use this estimator where you can argue the rate conditions for both nuisances, where the treatment mechanism is known, or where it is a correctly specified parametric model (the interval is then conservative). With one nuisance wrong and a data-adaptive learner for the other, the interval is not established." |
| `supported-estimands.md` 176-179 | "The marginal estimate is therefore valid under Theorem 1's conditions in each stratum. The one-wrong limits of [the conditioning terms](theorem.md#...) apply per stratum." |
| `validation-programme.md` 28 | add "on that design. It does not show validity" |
| same 37-43 | withdraw "The second-order remainder that Theorem 1 assumes negligible does not vanish at these sizes". New text: "This attribution is withdrawn, under re-examination in [RM40](../../roadmap.md#rm40-...). The `g-drift` mechanism learner converges to an additive approximation of `g_0`, so that cell is not inside Theorem 1's union condition. RM40 sizes this error." (The second sentence is a fact of the archived code, `benchmarks/drtmle_tier2.py` at the tag, D1.) Keep "That is why the release claim is conditional validity" |
| `point-treatment-tmle.md` 28 | "a declared known mechanism, or [DR-TMLE](dr-tmle/index.md), whose one-wrong interval is established only in [the listed cases](dr-tmle/theorem.md#...)" |
| same 526 | "states the conditions under which it is valid" |
| `evidence.md` **224-228** | "keeps the outcome-wrong cell as repeated-sampling evidence. Its observation mechanism is the exact law table, so the conditioning term is zero by construction. The cell measures the targeting, not one-wrong inference with an estimated mechanism." |

### 3.4 Method-evidence pages and grid (RM40a)

| page | add |
| --- | --- |
| `canonical-dr-tmle.md`, `stratified-dr-tmle.md` | the law is H1 in both branches by symmetry (2.7), so the one-correct cells measure second-order terms only. Their readings and slopes near −1 stay. Name `tests/unit/test_drtmle_h1_symmetry.py` |
| `randomized-missing-outcome-dr-tmle.md`, `randomized-multi-arm-missing-outcome-dr-tmle.md`, `observational-missing-data-dr-tmle.md` | the drift cells hand the exact law table for the consistent nuisance, so the conditioning terms are identically zero. The cells measure the targeting, not one-wrong inference with an estimated nuisance |
| `multi-arm-dr-tmle.md` (W4) | the law is not H1 and the consistent nuisance is a correct GLM. The theory predicts a conservative interval. Measured SE ratios of 1.00 to 1.04 do not contradict it (no magnitude was computed for that law) |
| validation-grid limitations of those six rows | a few words each ("one-wrong cells on an H1 law"; "consistent nuisance an exact table"). Follow `test_method_evidence.py`'s limitations-count rule |

### 3.5 `docs/references.md`, Benkeser et al. (2017) entry (R1)

Add a bullet "Limitation: the sufficient rates for the conditioning terms." Locators are article
locators. PMC image IDs appear at most in parentheses. Draft:

> Appendix A, in the display that defines `R_{3,n}`, and Appendix B, in the display of
> `\tilde R_{5,n}`, give `o_P(n^{-1/4})` rates "for example" as sufficient conditions. Both terms
> are linear in the error of the consistent nuisance. The rates hold in the one-wrong case only
> when that nuisance is known, when its error keeps the level sets of its truth, or when the law
> makes the term vanish (H1). A fit cannot check the last two cases. The implication is correct, and its premise fails in the generic
> one-wrong case. [The contract](technical-reference/dr-tmle/theorem.md#...) gives both
> identities. RM19 read Appendix A's rate list. RM40 read Appendix B.

- If step 0 reads Appendix A, the last two sentences become "RM40 read both appendices in
  PMC5793673, formula images included."
- Call it a "limitation", not a "source defect", unless the implementer quotes a published
  sentence that claims one-wrong validity under the univariate rates (for example in the abstract
  or Section 3). Then quote it with its locator and call it a defect.
- The Section 5.1 symmetry is the repository's derivation: "The Section 5.1 law is symmetric, so
  both terms vanish on it ([derivation](technical-reference/dr-tmle/theorem.md#...), pinned by
  `tests/unit/test_drtmle_h1_symmetry.py`). Its simulation cannot show the limitation."
- **Díaz & van der Laan (2017) entry: a source defect (rev 2.1, audit).** It is a defect, not a
  limitation, because a stated step is false. Draft: "The proof of Theorem 1 (Appendix A.1 of the
  arXiv v1 manuscript) replaces `ê_0 = E[Y − m_1 | A = 1, M = 1, g_0(W), ĝ(W)]` by
  `e_0 = E[Y − m_1 | A = 1, M = 1, g_0(W)]` and calls the difference, eq. (21),
  `O_P(‖ĝ − g_0‖²)`. The difference is linear in `ĝ − g_0` when the error of `ĝ` breaks the level
  sets of `g_0`. Lemma 1 and Theorem 2 inherit the step. Lemma 2 bounds a different comparison
  and is not affected. RM40's audit read Appendix A.1, eqs. (14) to (21), Lemma 1 and Lemma 2 in
  the arXiv v1 manuscript. It did not compare the journal version." Cite only these locators. The
  implementer re-reads them in step 0c (`_f4_diaz2017.txt` is the auditor's copy; the repo cites
  the manuscript, not that file) and changes nothing the read does not confirm. Add the
  page numbers to the existing locator table.
- Do not touch the WP 356 entry beyond "RM40 did not read this version."

### 3.6 Source docstrings, the runtime text, test prose (RM40a)

| file | change |
| --- | --- |
| `drtmle.py:1` | `r"""Doubly-robust nonparametric inference: a TMLE with two extra score equations built from reduced regressions.` |
| `drtmle.py:5-17` (warning) | "valid conditional on Theorem 1's conditions. With one nuisance wrong, adequate fits are not enough; the contract lists the cases where the interval holds" |
| `drtmle.py:19-28` (item 1) | after "recovers the truth despite misspecified primary nuisances" add "on a law where the estimated nuisances separate every cell. On a continuous law the exact reduction conditions on less than `W`" |
| `drtmle.py:29-42` (item 2) | keep the archived numbers; replace the attribution by "The attribution of that shortfall is withdrawn and under re-examination (RM40)"; add the case list in four lines with a pointer to `theorem.md` |
| `drtmle.py:70-76` | "This class removes the part of that remainder that is a function of the consistent nuisance. The rest closes only in the cases the contract lists." |
| `drtmle.py:94-108` | replace "entitled to be believed under weaker conditions" and "stays valid where a plain TMLE's stops being valid" with the release paragraph, shortened |
| `drtmle.py:284-304` (class) | "an influence curve whose interval is valid under Theorem 1's conditions. With one wrong nuisance it is valid for a known mechanism, conservative for a correctly specified parametric mechanism, and not established for a data-adaptive learner" |
| `reduced.py:1-8`, `36-40` | same correction; 36-40: "what survives is a product only when the consistent nuisance's error keeps the level sets of its truth. Otherwise a term linear in that error remains (`theorem.md`, conditioning terms)" |
| `fluctuation/reduced.py:9-10` | "solve two further equations that remove the part of the remainder that is a function of the consistent nuisance" |
| `influence.py:1412`, `:2155` | same wording, shortened |
| `influence.py:1440-1458` | keep the identity; replace "That is what 'an interval valid when only one nuisance is consistent' means, written as an identity" by "The identity holds because the consistent nuisance separates every cell of `tests/discrete_law.py`. On a continuous law the conditioning term of `theorem.md` can remain" |
| `methods.py:790`, `:903` | CTMLE See Also: "DRTMLEMethod : Extra score equations against one inconsistent nuisance, valid in the cases its contract lists." DRTMLE See Also: "CollaborativeTMLEMethod : A treatment mechanism selected for the targeted estimate." |
| `methods.py:881` | `guard` "The extra score equations to solve, named by the nuisance they target." |
| `score.py:439-443` | comment: replace "that is exactly the case the variant is not for" by "the corrections add cost and no asymptotic gain here" (1.3, N2), and add "with one nuisance wrong the interval holds only in the contract's listed cases" |
| `score.py:451-454` | runtime text: `f"Validity is not efficiency: the curve reported is {self._curve()}. Theorem 1 makes it valid under its conditions. With one wrong nuisance it holds only in the cases cleverly.estimators.drtmle lists."` |
| test prose (`test_drtmle_fit.py:3, 341-342`; `test_influence_gateaux_drtmle.py:18, 34`; `test_oracle_reductions.py` docstring and 270; `test_remainder_drtmle.py:12-16, 55, 366`; `tests/studies/drtmle_properties.py:29-38`) | the same corrections; finite-law statements gain "on a law where the consistent nuisance separates every cell". Result-neutral (Python module hashes are not gated) |

### 3.7 Notebooks, RM40a (false sentences only; markdown cells)

Markdown cells are outside the gated notebook digest (`tests/notebooks.py:36-39`), and no output
prints the `score_check` sentence, so nothing re-executes in RM40a.

| notebook | change |
| --- | --- |
| `dr-tmle.ipynb` cell 0 | retitle "DR-TMLE: two extra score equations, and what they establish". Replace the "protect the interval" sentences by the release claim in three sentences |
| cell 1, DR-TMLE row | **replace** "Theorem 1 of Benkeser et al. (2017) makes the non-cross-fitted estimator asymptotically linear. The theorem needs rate conditions on the outcome fit and the reduced regressions" (N2) by: "solves two extra score equations. With a wrong assignment model and a data-adaptive outcome fit, the conditioning term `R̃_{5,n}` is not shown to be negligible. The theorem does not establish the interval on this page's design" (N3). Keep the cross-fitting sentence about condition (S) |
| cell 22 | the two rewordings of 1.3 |
| cells 10, 16 | "changes the interval's nuisance conditions" -> "changes which part of the remainder the interval needs to vanish" |
| **cell 25** | "A passing check therefore does not show that the extra equations protect the interval" -> "A passing check therefore does not show that the reductions are adequate" |
| cell 29 | "DR-TMLE protects the interval against one badly fitted nuisance" -> "DR-TMLE removes one part of the remainder that a badly fitted nuisance leaves" |
| cell 31 | "which DR-TMLE protects when the outcome model is consistent" -> "which DR-TMLE keeps consistent when the outcome model is consistent" |
| cell 32 | state that the one-wrong interval is not established on this design; the 200-draw probe is not a coverage result; cited canonical cells are on an H1 law |
| other three notebooks | routing sentences as `point-treatment-tmle.md:28` |

RM40b redesigns this tutorial (Q6). The interim page states that its own design is not
established; that is tolerated only until RM40b.

### 3.8 Roadmap (RM40a)

- Insert the RM40 row (section 8) with only RM40b's parts open.
- F5 step 4 (C1): add "Its one-wrong cells declare their reading from the [case table](technical-reference/dr-tmle/theorem.md#...) and use a law where the conditioning term does not vanish, or a known mechanism."
- The projected variance for a declared parametric `g` (would make the conservative case
  calibrated) belongs in X36 (post-beta, reserved by X21). Add one sentence there when X21 adds
  X36; no new ID.

### 3.9 The non-registered probe (RM40a)

Commit the investigation's simulation as `reviews/rm40/drdr_sim.py` and its summary as
`reviews/rm40/drdr_summary.log`, with the header stating "a probe, not a registered study;
`cleverly` at `572501b8`". Remove any machine-local paths. The header also records (N7):

| item | value |
| --- | --- |
| limits | `python reviews/rm40/drdr_sim.py limits` (2e6 draws, seed 12345; writes `_drdr_limits.npz`, which is not committed and is regenerated by this command) |
| runs | `python reviews/rm40/drdr_sim.py run <setting> <n> <R> <out.csv> --procs 4`, with the settings, n and R of each summary row |
| seeds | replicate `rep` of setting `s` at size `n` uses `1_000_003·(index(s) + 1) + 7919·n + rep`, with `index` the position in `SETTINGS`; the `_b` top-up runs used `--start` past the first batch |
| analysis | the summary log's own script (`_drdr_analyze.py`, committed as `reviews/rm40/drdr_analyze.py`) |

**The audit's missing-outcome simulation (rev 2.1, decision Q8)** is committed beside it:
`reviews/rm40/lra_mar_sim.py`, `reviews/rm40/lra_analyze.py`, `reviews/rm40/lra_summary.log`
(the audit's `_lra_runs/summary.log`; delivered on `agent/beta-rm40a` in commit 4da8ce36), with the same header ("a probe, not a registered study;
`cleverly` at `572501b8`") and:

| item | value |
| --- | --- |
| outcome limit | `q_limit`: 2e6 draws, seed 4242 (logged `Qbar_lim: [0.0267, 0.2936, -0.6687]`) |
| runs | `python reviews/rm40/lra_mar_sim.py run <setting> <n> <R> <out.csv>`, one process, one thread: `pislow` at (1,000, 300), (4,000, 200), (16,000, 60); `piglm` and `piknown` at (4,000, 150) |
| seeds | replicate `rep` of setting `s` at size `n` uses `7_000_003·(index(s) + 1) + 7919·n + rep`, with `SETTINGS = ("pislow", "piglm", "piknown")` |
| constant | `KAPPA = 2` (the logit offset `2 n^(-1/3) W2`) |

Every number RM40a cites must appear in `drdr_summary.log` or `lra_summary.log`; the raw CSVs are
not committed. So
RM40a cites the in-sample ATE SE-ratio **range 1.136-1.149**, not the pooled 1.144. The pooled
value (inverse-variance weighted over the three n, `1.144 ± 0.015`) is computed by a committed
`reviews/rm40/pool_se_ratio.py` that reads `drdr_summary.log`; RM40b's design test declares it as
a constant with that path as its source. This follows the precedent of
`reviews/notebook-review/probes/` cited from `dr-tmle.ipynb`. Docs cite these paths for the
non-registered numbers. Plan and review files are not committed (brief). (Q8.)

---

## 4. RM40a fast tests

### 4.1 Conditioning-term witness (T3; new `tests/unit/test_conditioning_remainder_drtmle.py`)

Distinct from `TIED_G` in `test_remainder_drtmle.py`, which ties `ĝ` and pins the coarse-reduction
term (`R_{4,n}` side). This test ties `g_0`, splits the tie with `ĝ`, and hands in the limit
reduction, so `R_{3,n}` itself is nonzero.

Rev 2.1 (N1) rewires the assertions so that the library is in the path and the mutation is a
source mutation. The values below were recomputed for this plan with numpy; at `κ = 0` they match
`_rm40rev2_witness.py`.

| part | specification |
| --- | --- |
| law | finite support, 4 cells, `p = (¼, ¼, ¼, ¼)`, `g_0 = (0.4, 0.4, 0.6, 0.6)` (two ties). Arm 1: `Q̄_0(1,·) = (0.3, 0.7, 0.5, 0.2)`, `Q̄(1,·) = 0.5`. **Arm 0 (N1.6):** `Q̄_0(0,·) = (0.2, 0.6, 0.4, 0.3)`, `Q̄(0,·) = 0.4`; the arm-0 mechanism is `1 − g_0`, which has the same ties |
| estimate | `ĝ_t = g_0 + t·(h + κ(g_0 − 0.5))`, `h = (1, −1, 0.5, −0.5)`, **`κ = 2`** (N1.5). `h` splits each tie; the `g_0`-measurable part `κ(g_0 − 0.5)` makes the guard remove a first-order amount. The arm-0 estimate is `1 − ĝ_t`. Two values `t ∈ {1e-3, 1e-2}`; assert the four `ĝ_t` values are distinct |
| reduction | handed in as the limit `Q̄_{0,r}(a) = E_0[Y − Q̄ | A = a, g_0]` (arm 1: `(0, 0, −0.15, −0.15)`; arm 0: `(0, 0, −0.05, −0.05)`), through a fixed-prediction reduced learner keyed by the input value. It is the analogue of a consistent univariate reduction on a continuous law |
| library path (N1.4) | `D_A` comes from `cleverly.inference.influence.reduced_corrections` (or the function it delegates to for the mechanism correction; the implementer names the exact function). `D*` comes from `binary_means`. **Correction to rev 2:** `test_remainder_drtmle.py` takes only `D*` from the library and builds `D*_g` and `D*_Q` longhand in `_extra_curves`; this test does not follow it there. The leftover is `R_2 − P_0 D_A`, evaluated as an exact `p`-weighted sum over the cells |
| closed forms (N1.2) | computed in the test from the law alone, with an independently computed `Q̄_{0,r}` and `F = Q̄_0 − Q̄ − Q̄_{0,r}`, **never from the handed-in reduction**: `R_3 = P_0[F/g_0·(g_0 − ĝ)]` and `R_4 = P_0[F(g_0 − ĝ)²/(ĝ g_0)]` (arm 0 with `1 − g_0`, `1 − ĝ`) |
| assertions | (i) leftover `= R_3 + R_4`, `rtol 1e-12` (relative error ≤ 3e-16 here); (ii) arithmetic pin, not evidence: `R_3/t = 0.1875` (arm 1), `−0.135417` (arm 0), `0.322917` (ATE), equal at both `t`. `κ` does not move `R_3`, because `E[F | g_0] = 0`; (iii) **the floor is on the library quantity (N1.1):** `|leftover(t)/t| ≥ 0.15` at arm 1 and `≥ 0.10` at arm 0 (values 0.1878/0.1906 and 0.1353/0.1340); (iv) linearity: `|leftover(t)/t − R_3/t| ≤ C·t` with `C = 0.5` (the gap is 2.9e-4 at `t = 1e-3` and 3.1e-3 at `1e-2`, arm 1) |
| guard visibility | at `κ = 2`, `P_0 D_A/t = 0.0249` (arm 1) and `−0.0126` (arm 0). A sign-flipped `D_A` moves arm-1 leftover`/t` from 0.1878 to 0.2377 (27%), so (i) and (iv) fail at first order, not only through second-order terms |
| controls | H1: `Q̄_0(1,·) = (0.3, 0.3, 0.4, 0.4)` gives `F ≡ 0`, so `R_3 = R_4 = 0` and leftover `≡ 0`. H2: `ĝ = g_0 + t(g_0 − 0.5)` (keeps the ties) gives leftover `≡ 0` to `1e-15`. Finite-support artifact: the exact `E[· | ĝ_t]` reduction gives leftover `≡ 0`; kept as a **parametrized negative case** (N1.3), documented as the artifact of 2.1, with no backup protocol (it is a fixture swap) |
| source mutation (N1.4) | two mutations of the library function, each proven under the hash-verified backup protocol, one process, no other mutation process in the worktree: (a) flip the sign of the mechanism correction; (b) change the correction's denominator (for example the untargeted `g` where the function uses `g*`, or `1` where it uses `g`; the implementer picks one that the function's code makes possible). Each must fail (i) and (iii)/(iv) |
| mirror | tie `Q̄_0(1,·)` across two cells, split it with `Q̄_n = Q̄_0 + s·k`, `g` wrong (`ḡ = 0.5`), hand in the limit reductions `g_{1,0,r}`, `g_{2,0,r}`, route `D_Y` through the same library function: leftover`/s` is constant and nonzero (reviewer: 0.208333 on the law `g_0 = (0.3, 0.6, 0.5, 0.7)`, `Q̄_0 = (0.4, 0.4, 0.6, 0.6)`, `k = (1, −1, 0.5, −0.5)`). H1-mirror control `ḡ = g_0/(1 + 0.5 g_0)` (so `1/ḡ − 1/g_0` is constant) gives zero. Arm 1 only for the mirror; the test says so |

### 4.2 H1 symmetry (T1, W4; new `tests/unit/test_drtmle_h1_symmetry.py`)

- Paper law, by quadrature (Gauss-Legendre on `W1`, sums over `W2` and `A`): the main-effects GLM
  limits have `|b_W1|, |b_W2| < 1e-10` for `Q̄` and `g`; the outcome measure `L2(F) < 1e-10`; the
  mirror measure `L2(h) < 1e-10` with `ḡ` constant.
- Law L (5.2), by quadrature: `L2(F) > 0.2` at each arm (reviewer 0.2653/0.2656) with the
  `(A, W1)` outcome GLM; `L2(h) > 0.05` with the `W2`-only treatment GLM limit (compute and pin
  with a floor).
- A control: the ḡ-constant-on-level-sets example on law L gives `L2(h) = 0.305 > floor` (pins
  T1's counterexample).
- Tolerances CI-safe (`rtol 1e-10`); no exact float pins.

### 4.3 Runtime text pins

Update `test_drtmle_fit.py:245, 764` and `test_estimated_weight_status.py:84` to the new sentence.

---

## 5. RM40b: the witness study

### 5.1 Registration

| field | value |
| --- | --- |
| record name | "DR-TMLE with one inconsistent nuisance" |
| slug, artifacts | `drtmle_one_wrong`, `tests/canonical/drtmle_one_wrong/` |
| runner, properties | `tests/studies/drtmle_one_wrong.py`, `tests/studies/drtmle_one_wrong_properties.py` |
| reference | `None`; zero-row equivalence artifact |
| main scenario | `q_wrong_g_known`: `ey[0]`, `ey[1]`, `ate`, n = 4,000, R = 4,000 (the H2 case). Every other setting is a property cell, so no conservative or failing setting enters the accuracy grid, whose 0.8-1.2 sanity band would read a conservative ratio as red |
| policy, margins | `reporting`; default `Margins()` |
| modules | every study-specific module |
| extra artifacts | `fit-exits.csv`; `remainder-proxy.csv` (5.8) |

### 5.2 Law L

`W1, W2 ~ N(0, 1)`; `g_0 = expit(0.6 W1 + 0.3 W2)`; `Q̄_0(a, W) = expit(−0.2 + 0.5a − W1 + 2 W2)`.
Truths by 2-D Gauss-Hermite (120 nodes): `ψ(1) = 0.5422909862`, `ψ(0) = 0.4717756171`,
ATE `0.0705153691` (reviewer and investigator agree to 10 digits). Q-GLM `(1, A, W1)` limit
`(−0.3075, 0.6732, −0.6733)`. Non-H1 in both branches (4.2 pins both). `g_0` lies inside
[0.01, 0.99] (index SD 0.67), so `g_bounds=(0.01, 0.99)` does not bind; the design test reports
the share below 0.01.

### 5.2a Law M (rev 2.1; the randomized missing-outcome witness, from the audit)

`W1, W2 ~ N(0, 1)`; `A ~ Bern(0.5)`, known and passed as `treatment_probabilities=` with
`delta=`, so the route is `randomized_missing_outcome`; `π_0(a, W) = P(Δ = 1 | A = a, W) =
expit(0.4 + 0.2a + 0.6 W1 + 0.3 W2)`; `Q̄_0(a, W) = expit(−0.2 + 0.5a − W1 + 2 W2)`; `Y` recorded
when `Δ = 1`. Truths equal law L's (`ψ(1) = 0.5422909862`, `ψ(0) = 0.4717756171`). Outcome GLM on
`(A, W1)` wrong; its limit `(0.0267, 0.2936, −0.6687)` (audit log). `L2(Q̄_0 − Q̄ − e_0) = 0.265` per
arm, so the law is not H1. Fit: `DRTMLE(guard=("Q","g"), cross_fit=False)`, the five reductions
cubic polynomials in their scalar designs (the audit's learners). The known `g_A` does **not**
make the term vanish, because `π̂` is estimated. The design test computes the predicted eq. (21)
term per arm (the audit's `_lra_mar_predict.py` method, constant 2) and checks its sign
(negative at both arms) and size (`|.|` ≥ 2 × 0.25 SD at n = 4,000; audit proxy −0.89/−0.92,
measured −0.60/−0.52).

### 5.3 Fit and learners

As rev 1 (unchanged): `DRTMLE(guard=("Q","g"), reduction="univariate", g_bounds=(0.01, 0.99),
estimands=("ey","ate"), simultaneous=False)`, `cross_fit=False` except `cf` cells (shipped default
folds). Learners: `Q̄` wrong GLM on `(A, W1)`; `g` GLM on `(W1, W2)`; `g` known by X15's declared
mechanism; `g` slow = correct GLM plus fixed logit offset `n^(-1/3) W2`; mirror `Q̄` = correct GLM
plus `3 n^(-1/3)(2 W1 + W2)/√5`, mirror `g` = GLM on `W2`; reductions cubic polynomials in the raw
scalar design (least squares for `Q_r`, `g_{r,2}`; Newton logistic with ridge `1e-8` for `g_{r,1}`).
The investigator's learner classes move into the runner module, so `_drdr_runs/` is a valid pilot.
No extrapolating splines (the investigator's draft exploded). The offset learners are labelled as
deliberate constructed errors, not fitted learners.

### 5.4 Cells and roles (family `one_wrong_inference`; kind = last `__` segment)

| cell | role | setting | n | R | estimands | rule |
| --- | --- | --- | --- | --- | --- | --- |
| `q_wrong_g_glm__ate__conservative` | positive | `Q̄` wrong, `g` GLM, in sample | 4,000 | **4,000** | ate | C |
| `q_wrong_g_glm__{ey1,ey0}__valid` | positive | same fits | 4,000 | 4,000 | arms | V |
| `q_wrong_g_known__{ate,ey1,ey0}__valid` | positive | `g` known, **same draws** as `q_wrong_g_glm` | 4,000 | 4,000 | all | V |
| `q_wrong_g_glm_cf__ate__conservative` | positive | GLM, cross-fitted | 4,000 | **3,000** | ate | C |
| `q_wrong_g_glm_cf__{ey1,ey0}__valid` | positive | same fits | 4,000 | 3,000 | arms | V |
| `q_wrong_g_slow_n{1000,4000,16000}__ate__first_order` | control | `g` slow | 1k/4k/16k | 1,000 each | ate | F |
| `q_wrong_g_slow__ate__growth` | control | ladder | | | ate | G |
| `q_slow_g_wrong_n{1000,4000,16000}__ate__first_order` | control | mirror | 1k/4k/16k | 1,000 each | ate | F |
| `q_slow_g_wrong__ate__growth` | control | mirror ladder | | | ate | G |
| `mar_q_wrong_pi_slow__{ey1,ey0}__first_order` (audit, rev 2.1) | control | law M (5.2a): randomized missing outcome, `g_A = 0.5` **known** (`treatment_probabilities=`), outcome GLM on `(A, W1)` wrong, `π̂` = correct GLM plus logit offset `2 n^(-1/3) W2` | 4,000 | 1,000 | arm means (the `ate` cancels on this law and is reported only) | F |

**Which SE-ratio rule the known-mechanism cell answers to (N5).** `q_wrong_g_known` is gated by
rule V (coverage floor, bias margin, 0.8-1.2 sanity band). It is the paired attribution arm. The
registered H2 evidence is X15's known-mechanism DR-TMLE study (SE ratios 0.97-0.98). The shipped
calibration rule `[0.93, 1.07]` is computed and **reported, not gated**: at R = 4,000 its pass
probability is about 0.999 under perfect calibration, and about 0.27 if the probe's n = 4,000 point
1.045 [0.989, 1.101] were the truth. Gating it would put the cell's verdict on a finite-sample
excess that the probe cannot separate from 1.

Reported, not gated: control coverage per rung, the paired empirical-SD ratio GLM/known, the
projected SE ratio of the GLM cells, the arms of the controls, the `R_3` proxy, exit counts,
framework seconds per fit.

### 5.5 Rules (shared, `tests/studies/evidence/property_verdicts.py`)

| rule | pass when |
| --- | --- |
| C (conservative witness) | the SE-ratio 99% bootstrap interval lies wholly above 1.07, **and** the coverage lower bound ≥ 0.90, **and** the bias interval lies inside ±0.25 SD |
| V (valid) | coverage lower bound ≥ 0.90, bias inside the margin, SE ratio inside the 0.8-1.2 sanity band |
| F (first-order control, **one-sided**, W3) | the standardized-bias 99% interval lies wholly beyond the margin **on the side of the design test's predicted `√n R_3/SD` sign** (negative for both controls on law L: interval wholly below −0.25), and the SE ratio is inside `UNION_MODEL_SE_BAND` |
| G (growth control, signed) | the 99% bootstrap interval of `s·(bias/SD)(16,000) − s·(bias/SD)(1,000)`, with `s` the predicted sign, has a lower bound above 0 (independent rungs, `stream_seed`) |

Rule C asserts a too-large SE on purpose: it witnesses the term's presence. A future projected
variance (X36) is a result-determining change that re-declares this cell in its own PR. The rule's
docstring says so.

### 5.6 R sizing (W1; computed in the design test, declared before the run)

Predicted ratio: the probe's pooled in-sample value **1.144 ± 0.015** (from the committed
`reviews/rm40/pool_se_ratio.py`, 3.9; the 1.185 projection at the Q-GLM limit is 2.7 SE above it;
recorded as an open diagnostic in the declaration commit). Planning value: the pooled
**one-sided lower 90% bound**, `1.144 − 1.2816 × 0.0153 = 1.124` (N5; two-sided it would be 1.119).
Spread: the **measured** inflation of the bootstrap SD over `ρ/√(2R)` (`_rm40rev_se.py`): 1.09
(n = 1k), **1.07 (n = 4k, the in-sample cell)**, 0.97 (16k), **0.96 (cross-fitted)**. The design
test uses the measured factor of each cell and checks 1.08 (the upper end) as a sensitivity. C
passes when `ρ̂ − 2.576·sd > 1.07`.

| cell | planning value | R | inflation | sd | threshold | pass probability |
| --- | --- | --- | --- | --- | --- | --- |
| C, in sample | 1.124 | **4,000** | 1.07 | 0.0134 | 1.1046 | Φ(1.44) = **0.925** (0.92 at 1.08) |
| C, cross-fitted | 1.138 (lower 99% bound of its R = 400 probe ratio 1.231) | **3,000** | 0.96 | 0.0141 | 1.1063 | Φ(2.25) = **0.988** (0.956 at 1.08; at R = 2,400 and 1.08 it would be 0.90) |
| F, law M arms | `bias/SD` −0.46 (the audit's −0.60 at n = 4k plus 2 MC SE; `ey[0]` −0.52) | 1,000 | | about 0.033 | −0.25 − 0.085 | ≈ 1.00 |
| V cells | coverage 0.93-0.98, SE ratio 0.98-1.10, bias ≤ 0.06 SD | 4,000 / 3,000 | | | ≈ 1.00 |
| F rungs | `bias/SD` ≤ −0.66 (least negative measured; predicted −0.84) | 1,000 | about 0.035 | −0.25 + 0.09 | ≈ 1.00 |
| G | signed difference ≥ 0.46 (mirror; slow-`g` 0.56; predicted 0.49, 0.51) | 1,000/rung | about 0.06 | 0.15 | ≈ 1.00 |

The design test computes these from declared constants (the pooled probe ratio, its bound, the
inflation factor, the predicted biases), not from 1.185. A smoke pilot inside the framework
(R = 200 per cell, disposable, fresh seeds) checks direction, scale and framework seconds per fit
before the declaration commit. It never reads a positive cell's verdict statistic. R is not copied
from a sibling study.

### 5.7 Budget (W4)

| block | fits | s/fit (probe) | CPU |
| --- | --- | --- | --- |
| GLM + known, paired, n = 4,000 | 2 x 4,000 = 8,000 | 0.43 + 0.30 | 0.81 h |
| GLM cross-fitted, n = 4,000 | 3,000 | 1.01 | 0.84 h |
| slow-`g` ladder | 3 x 1,000 = 3,000 | 0.23 / 0.30 / 0.70 | 0.34 h |
| mirror ladder | 3 x 1,000 = 3,000 | assume 2x for stalls | 0.70 h |
| law M missing-outcome control (rev 2.1), n = 4,000 | 1,000 | 0.84 (audit, one thread) | 0.23 h |
| total | **18,000** | | **about 2.95 CPU-h** (4.5 h with margin) |

Re-checked for rev 2.1: the study grows from 2.7 to about 2.95 CPU-h. Step 0b's probes (HGB and
the law-M GLM-`π` re-check, 5.11) add about 0.5 CPU-h outside the study. Decision Q1's "about 2.2
CPU-hours" is stale (kept verbatim); the machine cost is still small against RM39.

Memory under 200 MB per worker. While another study runs: at most 2 processes. Run once, last.

### 5.8 Recorded diagnostics

As rev 1: `remainder-proxy.csv` (the in-sample `R_3` proxy with `Q̄_{0,r}` by quadrature, and the
projected SE on the GLM score columns); `fit-exits.csv`. Declared: non-converged fits stay in the
cells (the shipped estimator returns them with a warning; the probe had 15/1,000 at GLM n = 1,000
and 47/46/17 in the mirror rungs, and the bias matched its prediction regardless).

### 5.9 Declaration and the red-row reading (W2)

The brief's 2026-10-08 rule calls a red calibration row finite-sample only when its SE-ratio
interval contains 1 and its coverage is consistent with 0.95. **Rule C departs from it, and the
declaration says so:** a conservative cell's calibration target is not nominal. Its predicted
coverage is `2Φ(1.96·ρ) − 1`: **0.972 at the planning value 1.124** (0.974 at 1.138 cross-fitted;
0.975 at 1.144), which is about 7 SE from 0.95 at this R. So the adapted reading puts the predicted
target in place of 1 and 0.95; it is the same rule with a different target (N6).

| red cell | reading |
| --- | --- |
| C: SE-ratio interval reaches 1.07 | finite-sample only when (1) the 99% SE-ratio interval contains the planning value 1.124 (cf: 1.138), (2) **the 99% coverage interval contains 0.972** (cf: 0.974), and (3) the diagnosis (projected SE ratio, exits) finds no defect. Then `reporting` with owner `RM40-conservative-resolution`. If (1) or (2) fails, the cell is a defect suspect. Never add replications |
| C or V: coverage lower bound below 0.90, or bias outside the margin | defect suspect: diagnose, fix, re-run under a fresh declaration |
| V on `q_wrong_g_known` | defect suspect (H2 is exact) |
| F or G fails | defect suspect in the design (the law became H1, the offset does not reach the fit) or in the estimator; diagnose with the proxy |
| any other calibration-shaped row | the brief's rule unchanged |

An unfixed defect never ends as an owner row.

### 5.10 Page, grid, case table

New page `method-evidence/dr-tmle-one-inconsistent-nuisance.md` (claim, law, settings, three
generated blocks, measured values through `claims.py`, limitations: binary outcome, two Gaussian
covariates, univariate reduction, `guard=("Q","g")`, GLM and polynomial learners, constructed
offsets not fitted learners, no bivariate, missing data, weights, strata, clusters or more arms, no
off-the-shelf flexible learner). Grid row, `evidence.md` row, `technical-reference/index.md:34`
link, `descriptions.py` entries. RM40b adds the study to the case table's evidence column and
replaces the non-registered probe citations where the study now covers the row.

### 5.11 Step 0b: the gradient-boosting diagnosis (RM40b)

Not a cell (no declared reading; an unexplained red would block the study). The bounded probe of
rev 1 stays: HGB `‖g_n − g_0‖_2` per n; the quadratic proxy `√n P_0[(g_n − g_0)²·Q̄_{0,r}/g_0²]/SD`;
plain TMLE with the same `g`; DRTMLE with HGB `g` and the correct `Q̄`. Outcome A (the quadratic
proxy explains it): record in the PR body. Outcome B (unexplained, or present with the correct
`Q̄`): stop and report as a defect suspect for a separate row. RM40b's study does not wait for B's
fix. If the orchestrator wants the probe earlier, it can run alone as an investigation (≤ 2
processes, < 1 GB).

**Law-M GLM-`π` re-check (rev 2.1, audit).** The audit's `piglm` row (n = 4,000, R = 150) shows an
`ey[0]` bias of −0.26 SD (3.1 MC SE) that its term proxy (−0.02) does not explain, and no
conservative excess. Re-run `piglm` and `piknown` at R = 1,000 (about 0.5 CPU-h, ≤ 2 processes)
before RM40b's declaration. Outcome A (the bias is within MC error): RM40b's page states the
projection argument for a correctly specified parametric `π` with no measured excess. Outcome B
(the bias persists): stop and report it as a defect suspect, and RM40b removes the
parametric-`π` projection sentence that RM40a wrote (3.1 item 6 says "no study measures it").

### 5.12 Tutorial redesign (RM40b, Q6)

Redesign `dr-tmle.ipynb` around a case the theory establishes, with re-execution
(`python scripts/execute_notebook.py`, network access; nbconvert can exit 0 doing nothing, so check
the stamp). Candidates: a declared known mechanism, or a correctly specified parametric mechanism
(conservative). The page says that the ordinary TMLE interval is valid there too, and shows what
DR-TMLE adds (the corrections, the reduced fits). No refusal and no unestablished case is
showcased. Fold the review-probe paths into the new page or retire them.

---

## 6. RM40b: the drift-attribution probe (D1, D2)

RM40a has already withdrawn the second-order reading. RM40b replaces "withdrawn, under
re-examination" with the probe's outcome.

**The archived Tier-2 cells** (`benchmarks/drtmle_tier2.py` at `drtmle-validation-archive-2026-08`):
`linear_dgp`, four independent standard-normal covariates `W0, W1, W2, W3` (**0-indexed
throughout**, as the code's column indices), `g_0 = expit(0.3 W0 − 0.2 W1 + 0.1 W2)` (intercept 0;
index SD 0.37, so `g_0` is nearly linear).

| cell | outcome learner | mechanism learner | in the limit |
| --- | --- | --- | --- |
| `g-drift` | per-arm subset **OLS** (`LinearRegression`): arm 1 drops `W0`; arm 0 drops `W0` and `W3` | additive Nadaraya-Watson backfit of `A` on the probability scale, `h_n = 1.15 n^-0.125` (`drtmle_tier2.py:347-369`) | **both wrong**: the backfit converges to the additive projection of `g_0`, not to `g_0`. Theorem 1's union condition fails. The non-vanishing part is not `R_{3,n}`, which is defined for `g_n → g_0`. The projection error is likely small (the non-additive part of `expit` is about `s³/48`, order 1e-3), so (a) below may explain little |
| `q-drift` | additive kernel regression (affine truth, Gaussian design: limit `β·w/(1 + h²)` plus a constant, a function of `Q̄_0(a,·)`) | logistic GLM on `W1, W2` (code columns `(1, 2)`), wrong | one wrong (mirror). The deterministic part of the mirror term is zero; only the smoother's stochastic part can act, and it moves the variance |

**Why the confirm rule reads bias, and how `q-drift` differs (N4).** A coverage shortfall comes
from bias or from a short SE. `g-drift`'s SE is long (1.157), so only bias can account for its
shortfall. `q-drift`'s SE is **short** (0.903): that alone gives coverage
`2Φ(1.96 × 0.903) − 1 = 0.923`, against the archived 0.844-0.848 at n = 2,400
(`investigation-log.md:1626-1635`). So for `q-drift` a matching predicted variance part counts as a
**partial** account ("the variance part accounts for about N of the 10.4 points of shortfall";
at the archived ratio itself N would be 2.7; the probe states N from its predicted ratio), and the
bias criterion decides the rest.

**The probe** (`reviews/rm40/drift_attribution.py` plus its log; one process, under 1 GB):

1. Re-implement `linear_dgp`; assert it against the archived `REFERENCE_N = 200,000` fit of
   `wrong_mechanism_coefficients`.
2. `g-drift`, per arm, at n ∈ {600, 1,200, 2,400}: split `E ĝ_n − g_0` into (a) the `n → ∞`
   additive-projection error and (b) the vanishing smoothing bias. Evaluate each additive component
   on a grid and interpolate (the fit is additive); bin the training points; no 10^6-point direct
   Nadaraya-Watson evaluation. Report the predicted `√n`-scaled bias contribution of (a) and (b)
   separately for the ATE.
3. `q-drift`: confirm the deterministic mirror part is zero to quadrature error; predict the
   variance part's SE ratio.
4. Read the archived measured DRTMLE ATE bias, SE ratio and coverage with their Monte Carlo error,
   naming the table and line (`docs/drtmle/coverage-study.md`, `investigation-log.md` at the tag).

**Decision rule, in the script header before running:**

| outcome | criterion (bias only, D1/D2) | docs text |
| --- | --- | --- |
| confirmed | the predicted ATE bias (a + b) has the archived sign and `|predicted − archived| ≤ max(0.30·|archived bias|, 2·MC SE)` at n = 2,400 | `g-drift`: names the **dominant** part. If (b) dominates: "The shortfall is consistent with the smoothing bias of the mechanism fit, which adds a conditioning term of order `h_n²`. The fit also converges to an additive approximation of `g_0`, outside Theorem 1; that error is smaller." If (a) dominates: the same two sentences in the other order |
| refuted | `|predicted| < |archived|/3`, or the predicted bias has the opposite sign, **and** the predicted bias lies outside the archived bias's 2-MC-SE interval | "The shortfall is not attributed. The mechanism error does not account for it." |
| inconclusive | otherwise | "The shortfall is not attributed." |

The SE-ratio predictions are **variance findings**, reported beside the table. For `g-drift`
(archived 1.157, a long SE) a variance match never confirms a shortfall attribution, because a
long SE cannot cause a shortfall. For `q-drift` (archived 0.903, a short SE) a variance match is a
partial account of the shortfall, stated with its N points as above; the bias criterion decides
whether the rest is attributed. `q-drift` takes the same table with the mirror term's bias.

---

## 7. Status or refusal change

Decided (Q2): **no status change, no refusal.** Rationale, reworded (S1): DR-TMLE's interval rests
on the both-consistent conditions, plus DR-TMLE's reduced-regression and solve conditions (rates
and an entropy or cross-fitting condition on the reduced regressions, and a three-equation
alternation that `drtmle.py` item 3 says is not guaranteed to converge). Each added condition is
visible or avoidable by the learner choice; none is a structural failure. The reviewer found no
case where TMLE's interval is valid, the reductions meet their conditions, and DR-TMLE's is not.
TMLE's interval ships under unverifiable both-consistent conditions, so DR-TMLE's does too. What is
false is the extra one-wrong claim, and RM40a corrects it. X21 differs: adaptive IPTW fails its
condition even with correctly specified nuisances. The runtime `score_check` sentence carries the
correction to every `validate()` user.

---

## 8. The roadmap row

RM40a inserts the row; RM40a's parts are delivered in the same PR, so the inserted text lists
only RM40b's parts. The full text, for the record and review:

Table row after RM39:

```markdown
| 0.2 | RM40. Correct the DR-TMLE inference claim when one nuisance is wrong | a | the contract in [RM40](#rm40-correct-the-dr-tmle-inference-claim-when-one-nuisance-is-wrong), its tests, the witness study, and passing handoff checks |
```

Tier table row `a`: "RM40". (RM39 keeps 0.1 by the user's explicit priority, decision Q1. Add one
sentence: "RM39 keeps 0.1 by user decision, although RM40's tier ranks higher.")

```markdown
### RM40. Correct the DR-TMLE inference claim when one nuisance is wrong

The DR-TMLE contract stated that the interval stays valid when only one of the two nuisances is
consistent. Theorem 1 of Benkeser et al. (2017) does not give that claim. Its remainder conditions
include two conditioning terms, `R_{3,n}` and `R̃_{5,n}`. Each term is linear in the error of the
consistent nuisance. The paper's sufficient rates do not make either term negligible when the
other nuisance is wrong. The proof of Theorem 1 of Díaz and van der Laan (2017) has the same step
on the randomized missing-outcome route, and the composite route applies Benkeser et al. (2017).
A known treatment mechanism does not protect the missing-outcome route, because the observation
mechanism is estimated. The [contract](technical-reference/dr-tmle/theorem.md#the-conditioning-terms-are-linear-in-one-error)
now gives the cases for all three routes.

No registered study's verdict can detect the term. The canonical law is symmetric, so the term
vanishes on it. The missing-data studies give the consistent nuisance as an exact law table. The
row takes tier a, because the documented interval had no derivation for a data-adaptive learner.

| part | PR | acceptance |
| --- | --- | --- |
| (a) the contract | RM40a | the theorem page states both identities, the case table and the projection derivation. Every DR-TMLE page, docstring, runtime message and notebook claim matches the case table |
| (b) the source | RM40a | the Benkeser et al. (2017) entry records the sufficient rates as a limitation, with locators a reviewer read |
| (c) the composite and missing-data routes | RM40a | the composite contract carries the correction. The randomized missing-outcome contract carries it too, and the Díaz and van der Laan (2017) entry records the eq. (21) proof step as a source defect, with locators a reviewer read. The pages of results that inherit a DR-TMLE interval state the limit |
| (d) a nonzero witness | RM40a | an exact-law test ties the true mechanism, splits the tie with the estimate, and shows a nonzero conditioning term that is linear in the split. Controls make it vanish |
| (e) the symmetry | RM40a | a test pins that the canonical law is H1 in both branches, and that law L is not |
| (f) inference status | RM40a | no status changes. A fit cannot tell which case it is in, and the both-consistent interval is valid |
| (g) the archived shortfall | RM40a, RM40b | RM40a withdraws the second-order attribution. RM40b replaces it by a committed probe's outcome, under a bias-only rule fixed before the probe runs |
| (h) a witness study | RM40b | a registered `reporting` study on a law where neither term vanishes: conservative cells with a correct parametric mechanism, a known-mechanism cell on the same draws, two controls that must fail with a bias of the predicted sign that grows with n, and a missing-outcome control with a known treatment mechanism and a slow observation mechanism |
| (i) the tutorial | RM40b | the DR-TMLE tutorial shows a case the contract establishes, re-executed |
```

After RM40a merges, the section keeps the first two paragraphs (past tense, as above) and the
rows (g, RM40b half), (h), (i). RM40b's delivery removes the row and updates every link to its
anchor (the theorem page, `nuisance-conditions.md`, `validation-programme.md`, `drtmle.py`).

---

## 9. Ordered delivery

### RM40a (after X15 merges)

| step | what | gate |
| --- | --- | --- |
| 0 | worktree `cleverly-tmle-beta-rm40a`, own venv; read CLAUDE.md, the brief, this plan; read PMC5793673 Appendix A displays (2.6); confirm X15's `:628` edit landed and check X15 plan C3's other sites | readings recorded |
| 0c | read Díaz & van der Laan (2017) arXiv v1, Appendix A.1 eqs. (14)-(21), Lemma 1, Lemma 2, Theorem 2 and Condition 3 first-hand | the eq. (21) step confirmed (the audit's reading); page numbers recorded |
| 1 | fast tests 4.1 and 4.2; prove each mutation fails (hash-verified backup, one process) | green |
| 2 | commit both non-registered probes (the investigation's and the audit's) and `pool_se_ratio.py` under `reviews/rm40/` (3.9) | headers carry command, seeds and SHA; no machine-local paths |
| 3 | every text change of section 3; runtime text and its pins | |
| 4 | `python -m tests.prose`, judge each finding, `--update`, `accepted:` reasons in `tests/prose-report.md` | prose gate green |
| 5 | `ruff format` and `ruff check` over the tree, mypy, `pytest -q -n auto --dist loadgroup`, `nox -s docs` | green |
| 6 | `git merge origin/main`, re-run fast suite; PR body: no study regenerated (no result-determining change), the naming decision, the readings of steps 0 and 0c | MERGEABLE, CI green |

### RM40b (after RM40a merges)

| step | what | gate |
| --- | --- | --- |
| 0a | drift-attribution probe (section 6), rule in the header first | log committed |
| 0b | HGB diagnosis and the law-M GLM-`π` re-check (5.11), ≤ 2 processes, about 0.5 CPU-h | each A recorded, or B reported |
| 1 | design test, rule tests, study modules, descriptions | green |
| 2 | smoke pilot (R = 200) | direction, scale, seconds per fit |
| 3 | declaration commit (5.6 numbers, 5.9 reading, the 1.185/1.144 gap); `git ls-files --eol` (LF); push `agent/beta-rm40b` | pushed |
| 4 | the declared run, once, on a free machine | complete artifacts |
| 5 | read every cell under 5.9; page, grid, evidence, index rows; red-cell owner only per 5.9; replace "withdrawn" by the section-6 outcome; case table evidence column | |
| 6 | tutorial redesign and re-execution (5.12) | stamp current |
| 7 | handoff checks as RM40a step 5; remove the RM40 row; merge main; PR | MERGEABLE, CI green |

Provenance (both PRs): no reference source changes, so no `provenance-revisions.md` row. Comment
edits in existing study modules are not gated. RM40b's manifest lists its own modules.

## 10. Risks

| risk | mitigation |
| --- | --- |
| RM40a's interim tutorial states its own design is not established | RM40b redesigns it; the interim page is honest and short-lived |
| the in-sample C cell is red | 5.9 decides: an SE-ratio interval that contains 1.124 with coverage consistent with 0.972 and no defect goes to reporting; an interval that excludes 1.124, or coverage inconsistent with 0.972, is a defect suspect and is diagnosed. R is fixed |
| the 1.185/1.144 gap hides a reduction effect | recorded diagnostic; the projected-SE column reads it |
| mirror non-convergence grows in the framework | investigator's learners reused; pilot checks exits |
| the Appendix A displays differ from RM19's transcription | step 0; a difference becomes a theorem-page fix in RM40a |
| the law-M GLM-`π` arm-0 bias is a defect | 5.11 re-check before RM40b's declaration; Outcome B stops and reports |
| the library function named in 4.1 does not expose `D_A` alone | the implementer routes through the lowest library function that builds the mechanism correction and names it in the test docstring; the source mutation targets that function |

## 11. Open questions

None. Q8 is decided (yes); rev 2.1 applies it to both committed probes (3.9).

## 12. Rev-2 changelog

| finding | fix | PR |
| --- | --- | --- |
| T3 (blocker) | 4.1: ties `g_0`, splits with `ĝ_t`, hands in the limit reduction; 4-cell check `R_3/t = 0.1875`; controls H1, H2, exact-reduction artifact; mirror; distinct from `TIED_G`. index.md 195-201 wording fixed | RM40a |
| T1 | 2.2 mirror H1 is `1/ḡ − 1/g_0` a function of `Q̄_0`; 2.7 paper-law mirror reason; 4.2 pins `L2(h)` on both laws and the counterexample | RM40a |
| T2 | 2.1: the `R_{4,n}` premise sentence, bias-only sentence, finite-support note; 2.3 row reworded to a bias along `F/g_0` | RM40a |
| T4 | 2.2 `φ(g_0)` paragraph; release paragraph includes H1 and level-set-keeping estimates | RM40a |
| S1 | section 7 and the release paragraph: "both-consistent conditions, plus DR-TMLE's reduced-regression and solve conditions" | RM40a |
| C1 | 1.1-1.2 add index.md 41-42, 102-104, 131-135; influence.py 1440-1458; drtmle.py warning and item 1; diagnostics.md 55-59; evidence.md 224-228; methods.py 790, 881 (and 903); score.py comment; supported-estimands 176-179; point-treatment-tmle 526; notebook cell 25; F5 step 4; test docstrings. Re-grep terms listed in section 1; drafts in section 3 | RM40a |
| C2 | nuisance-conditions bullet ("bias ... or negligible"); diagnostics 73-75 includes the parametric case | RM40a |
| W1 | 5.6: predicted 1.144 from the probe, planning 1.124, bootstrap-inflated sd; in-sample pair R = 4,000 (0.92); cross-fitted R = 3,000 (0.96); gap recorded | RM40b |
| W2 | 5.9 states the departure from the brief and its reason | RM40b |
| W3 | 5.5 F one-sided in the predicted sign; G signed | RM40b |
| W4 | 5.7 fit count 17,000 and 2.7 CPU-h (rev 1's 15,600 was wrong; its blocks summed to 13,200); mirror non-H1 pinned in 4.2; X15 study cited in 2.3; multi-arm "does not contradict" | RM40a/b |
| W5 | "a constructed level-set-breaking error ... produced a bias that grows with n" everywhere | RM40a/b |
| D1 | section 6: `g-drift` both-wrong in the limit, not called `R_{3,n}`; probe splits projection error and smoothing bias; confirm by bias only; SE match is a separate variance finding. RM40a text says "withdrawn, under re-examination" and states the both-wrong fact | RM40a/b |
| D2 | refuted on bias alone; `max(30%, 2 MC SE)`; table and line named; grid evaluation of additive components | RM40b |
| Z1 | composite corrected unconditionally (3.1 item 5); Outcome A text with the parametric case and "trials estimate the observation mechanism"; references note if A | RM40a |
| R1 | 3.5: article locators, image IDs at most in parentheses; readers attributed (RM19 Appendix A, RM40 Appendix B); "limitation" unless a false sentence is quoted; symmetry cited as the repository's derivation | RM40a |
| P1 | sections 0 and 9 assign fast tests and 0c to RM40a, 0b to RM40b; RM40a cites no RM40b study (X15 study, multi-arm study, committed non-registered probe); attribution "withdrawn, under re-examination in RM40b"; section 8 splits the acceptance; RM40a file list includes `index.md`, `nuisance-conditions.md`, `diagnostics.md`, `supported-estimands.md`, `evidence.md` | RM40a/b |

## 13. Rev-2.1 changelog (delta check and linear-remainder audit; final)

| item | fix | where | PR |
| --- | --- | --- | --- |
| N1.1 | the floor sits on the library quantity `|leftover(t)/t|` (≥ 0.15 arm 1, ≥ 0.10 arm 0), not on closed-form `R_3` | 4.1 | RM40a |
| N1.2 | `R_4 = P_0[F(g_0 − ĝ)²/(ĝ g_0)]` from an independently computed `Q̄_{0,r}`, never from the handed-in reduction | 4.1 | RM40a |
| N1.3 | the exact-reduction case is a parametrized negative case (fixture swap), with no backup protocol | 4.1 | RM40a |
| N1.4 | `D_A` routed through `cleverly.inference.influence.reduced_corrections`; two source mutations of that function under the backup protocol; the claim about `test_remainder_drtmle.py`'s wiring corrected (`D*` from `binary_means`, `D*_g`, `D*_Q` longhand in `_extra_curves`) | 4.1 | RM40a |
| N1.5 | `ĝ_t = g_0 + t(h + κ(g_0 − 0.5))`, `κ = 2`: `R_3/t` stays 0.1875 (recomputed); `P_0 D_A/t = 0.0249`; a flipped guard moves leftover`/t` by 27% | 4.1 | RM40a |
| N1.6 | arm 0 specified: `Q̄_0(0,·) = (0.2, 0.6, 0.4, 0.3)`, `Q̄(0,·) = 0.4`, mechanism `1 − ĝ_t`; `R_3/t = −0.135417`, ATE 0.322917; the mirror is arm 1 only | 4.1 | RM40a |
| N9 (T1) | the arm-0 forms stated once | 2.2 | RM40a |
| N2 (C1) | 8 sites: notebook cells 1 (replace) and 22; `test_remainder_drtmle.py:546-552` and 55-66; `test_influence_drtmle.py:3`; `index.md:76` and the `score.py` comment; `drtmle.py:477`; roadmap F5 wording | 1.3, 3.7 | RM40a |
| N3 | four overcorrections fixed: cell 1 "is not shown to be negligible"; "need not hold"; references "or when the law makes the term vanish (H1)"; index 131-135 "can remain" | 3.1, 3.2, 3.5, 3.7 | RM40a |
| N5 (W1) | `q_wrong_g_known` gated by V; the `[0.93, 1.07]` rule reported, with 0.999 / 0.27 pass probabilities; 1.124 is a one-sided 90% bound; measured inflation factors (1.07 in sample, 0.96 cross-fitted) give 0.925 / 0.988, with 1.08 as a sensitivity (0.92 / 0.956) | 5.4, 5.6 | RM40b |
| N4 (D1, q-drift) | `q-drift`'s short SE counted as a partial account; rule rationale split by cell; band `max(0.30·|archived bias|, 2·MC SE)`; explicit refuted rule; the dominant part named; 0-indexed columns; OLS, not GLM | 6 | RM40b |
| N7 (P1) | the RM40 anchor in doc text; command and seeds in 3.9; the pooled 1.144 from a committed `pool_se_ratio.py`, RM40a cites the range 1.136-1.149 only; part (e) "law L" | 0, 3.3, 3.9, 5.6, 8 | RM40a/b |
| N6 (red row) | target coverage 0.972 at 1.124 (0.974 cf); the 99% coverage interval must contain it; the risk row aligned with 5.9 | 5.9, 10 | RM40b |
| audit 1 | complete outcome: `theorem.md:95-192` listed (and 194-280); `reduced.py:37-41` confirmed covered | 1.3 | RM40a |
| audit 2 | randomized missing outcome: Outcome A confirmed; contract text unconditional; the Díaz and van der Laan eq. (21) proof step recorded as a source defect with the auditor's locators only; RM40b cell `mar_q_wrong_pi_slow` on law M (known `g_A`, slow `π̂`); a GLM-`π` re-check before declaration | 2.3, 3.1, 3.5, 5.2a, 5.4, 5.11 | RM40a/b |
| audit 3 | composite route corrected in RM40a (already unconditional since rev 2) | 2.3, 3.1 | RM40a |
| audit 4 | consumers (`variable_importance`, E-values, truncation curves, full-refit bootstrap) state the limit where their docs describe a DR-TMLE fit | 1.3, 8 (c) | RM40a |
| audit, Q8 | the audit's simulation committed beside the investigation's, with command, seeds and constant | 3.9 | RM40a |
| budget | 18,000 fits, about 2.95 CPU-h (was 2.7), plus about 0.5 CPU-h of step-0b probes. Decision Q1's 2.2 is stale and kept verbatim | 5.7 | RM40b |

---

## Orchestrator decisions (rev 1, 2026-10-08)

- Q1, priority: RM39 stays at 0.1, because the user explicitly made it top priority. RM40 takes
  0.2. The two do not compete for the machine except for RM40's study of about 2.2 CPU-hours.
- Q2, status: no status change. DRTMLE's interval rests on the same both-consistent conditions as
  TMLE's, and TMLE's interval ships. What is false is the extra doubly robust inference claim, so
  correct the claim. AdaptiveIPTW (X21) differs: its condition fails even when its nuisances are
  correctly specified.
- Q3 and Q4: split into two PRs, both branched after X15 merges.
  - RM40a corrects the claims: the roadmap row, theory.md, references.md, the docstrings, the
    runtime `score_check` text, point-treatment-tmle.md, validation-programme.md, the
    method-evidence pages, and the markdown cells of the notebooks.
  - RM40b adds the witness study and runs the drift-attribution probe.
  RM40a lands as soon as it is reviewed.
- Q5: yes. The X15 agent drops "or `DRTMLE`" from point-treatment-tmle.md:628 before X15 merges.
- Q6: redesign the DR-TMLE tutorial around a case the theory establishes, in RM40b. Examples show
  working workflows, so re-execute it, and do not showcase a refusal or a case the theory does
  not establish.
- Q7: accept. If the Díaz and van der Laan remainder has the same structure (step 0c), RM40
  corrects those missing-data claims the same way.

## Orchestrator decision (rev 2 question, 2026-10-08)

- Q8: yes. RM40a commits the investigation's simulation script and summary log under
  `reviews/rm40/`, following the `reviews/notebook-review/probes/` precedent. The docs cite those
  numbers as a non-registered probe, with the command and seeds recorded.
