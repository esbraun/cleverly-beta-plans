# RM40 plan: correct the DR-TMLE inference claim when one nuisance is wrong (rev 1)

Row: new remediation row, placed after RM39 (section 8 gives the text). Source finding:
`DRTMLE-dr-validity.md` (investigator, 2026-10-08), its scripts `_drdr_*.py`, logs `_drdr_*.log`
and raw rows `_drdr_runs/*.csv`. Code and docs read at `origin/main` = `572501b8`. The X15 branch
(`cleverly-tmle-beta-x15`, `f3566c9c`) was read where it touches the same claims.

Plan author's own source reads: the PMC5793673 formula images `M387`, `M404`-`M407` and
`M424`-`M428` in `_x21_verify_src/bk_eq/` (viewed for this plan). Not read: `M386`, `M388`-`M391`,
`M408`-`M410` (Appendix A's branch and rate list), WP 356 (bepress served a challenge page), and
arXiv:1901.05056 Appendix F. Section 2.5 says what the implementer must read before writing.

---

## 0. Shape of the work

| item | decision |
| --- | --- |
| PRs | one delivery PR, `agent/beta-rm40` from `origin/main`. Optionally a docs-only row PR first, as RM39 did (Q3) |
| code behavior | unchanged. No estimator, curve, status or refusal changes (section 7, Q2). One runtime message text changes (`validation/score.py`) |
| docs | the contract, the references entry, every DR-inference claim (section 3), four notebooks (markdown cells only, no re-execution) |
| fast tests | an exact-law nonzero witness of the conditioning term, the H1 symmetry of the paper law, the witness-study design test (section 4) |
| study | one new small registered study, `reporting` policy, about 2.3 CPU-h (section 5). No existing study moves or regenerates |
| archived attribution | a cheap probe re-reads the archived `g-drift` and `q-drift` shortfalls (section 6) before the docs re-attribute them |
| dependencies | none hard. Best after X15 merges, so the known-mechanism cell uses X15's declared mechanism and the docs edits do not conflict (Q4) |

---

## 1. What ships today (verified at `572501b8`)

Every place that states or implies that the interval stays valid with one inconsistent nuisance.

| file | lines | current claim |
| --- | --- | --- |
| `docs/technical-reference/dr-tmle/theorem.md` | 340-381 | transcribes `R_{Q,n}`, `R_{g,n}` and the "if, for example" `o_p(n^-1/4)` rates; calls them "illustrative, not necessary"; no statement that `R_{3,n}`/`R̃_{5,n}` are linear. Line 343 prints `R̃_{5,n}` with `(Y − Q̄_n)` where M428 prints `(Q̄_0 − Q̄_n)` (equal under `P_0` because of the leading `A`; transcribe verbatim) |
| same | 62 | Theorem 1 "Suppose either `Q̄ = Q̄_0` or `g = g_0`" (correct as a conditional; needs the pointer to the new subsection) |
| same | 232 (composite contract, base result) | "asymptotically linear ... when either `Qbar` or `g` is consistent" |
| `docs/technical-reference/dr-tmle/index.md` | 13-37, 64-77, 80-81, 195-201 | "aims at asymptotic linearity when one primary nuisance is inconsistent, so its interval needs weaker conditions"; "valid inference can survive one inconsistent primary nuisance"; table row "an interval entitled to be believed under weaker conditions"; "The union model it stays valid over" |
| `docs/technical-reference/dr-tmle/nuisance-conditions.md` | 3-23 | "The union condition ... is assumed and not checked"; the archived `0.880` measurement |
| `docs/technical-reference/dr-tmle/diagnostics.md` | 73-75 | "Use this estimator where you have a reason to think one primary nuisance is badly estimated; that is the regime it was derived for and the regime the evidence covers" |
| `docs/technical-reference/dr-tmle/validation-programme.md` | 28, 30-45 | "The interval beats a plain TMLE's ... where one nuisance is badly estimated"; "The second-order remainder that Theorem 1 assumes negligible does not vanish at these sizes" |
| `docs/technical-reference/point-treatment-tmle.md` | 28 | routing row "you expect one nuisance to be inconsistent and still want an interval -> DR-TMLE" |
| `docs/references.md` | 1929-1944 | Benkeser (2017) entry: "Appendix B gives rates of `o_P(n^-1/4)` ... as one sufficient condition"; no defect record. The WP 356 entry (1923-1928) says "Read first-hand" (an earlier reader; this plan did not read it and RM40 must not re-cite it) |
| `src/cleverly/estimators/drtmle.py` | 1 (title), 24-42 (item 2), 70-76, 94-108; class docstring 284-304 | "a TMLE whose *interval* survives one bad nuisance"; item 2's archived reading; "this class closes that second gap"; "entitled to be believed under weaker conditions"; "an interval that stays valid when only one of the two nuisances is consistently estimated" |
| `src/cleverly/estimators/reduced.py` | 1-8, 36-40 | "buys an interval that stays valid when only one of them is consistent"; "what survives a solved score equation is a **product** ... which is why a univariate rate suffices however badly the primary nuisances do" (false in the one-wrong case) |
| `src/cleverly/fluctuation/reduced.py` | 9-10 | "buy an interval that survives one inconsistent nuisance" |
| `src/cleverly/inference/influence.py` | 1412, 2155 | "entitled to be believed under weaker"; "the price of an interval that survives one bad nuisance" |
| `src/cleverly/validation/score.py` | 451-454 | **runtime text** of the DR `score_check` verdict: "entitled to be believed under weaker conditions than D*" |
| `tests/unit/test_drtmle_fit.py` | 341 | docstring "an influence curve entitled to be believed" |
| `tests/unit/test_remainder_drtmle.py` | header, "One guard removes the whole first-order remainder" | true only because its three-cell law has distinct `ĝ` values, so `σ(ĝ) = σ(W)` and the conditioning term is zero by construction |
| `tests/studies/drtmle_properties.py` | 29-38 (comment) | "a second-order remainder ... which is what Theorem 1 predicts and leaves the interval eventually valid" (true on the H1 paper law; add that the law is H1) |
| `docs/examples/dr-tmle.ipynb` | markdown cells 0, 1, 10, 16, 29, 31, 32 | title "an interval when the assignment model is in doubt"; "The extra equations can protect the interval when one nuisance model converges to the wrong limit. That protection needs rate conditions on the other fits"; "DR-TMLE protects the interval against one badly fitted nuisance". The page's own design (gradient-boosted outcome, wrong main-effects assignment model) is the mirror case where the interval is **not** established |
| `docs/examples/point-treatment-tmle.ipynb` 811, `collaborative-tmle.ipynb` 1418, `cross-fitting.ipynb` 1496 | markdown | route "one nuisance inconsistent, still want an interval" to DR-TMLE |
| method-evidence pages | see 3.4 | no page says the canonical law is H1 or that the missing-data drift cells use exact law tables for the consistent nuisance |

On the X15 branch (not on main yet): `docs/technical-reference/point-treatment-tmle.md:628` routes "a
flexible treatment learner, with an outcome regression that can be wrong" to "the declared
mechanism or `DRTMLE`". The `DRTMLE` half is the case RM40 shows is not established (Q5).

Not affected: `README.md:118`, `technical-reference/index.md:34` (no DR-inference claim; 34 gains
one evidence link), `targets/builtin.py:82` (`DR_MECHANISM_HEAD` is about point consistency),
the correction-check `contract` line (`"theorem"` / `"bound-active"` is about truncation).

---

## 2. The corrected theory

Notation for arm 1 (arm 0 is symmetric). `Q̄` is the limit of `Q̄_n`, `ḡ` the limit of `g_n`.
`Q̄_{0,r} = E_0[Q̄_0 − Q̄ | g_0(W)]`.

### 2.1 The exact identities

**Appendix A (`R_{3,n}`).** `Q̄_{0n,r}(w) = E_0{Y − Q̄_n(W) | A = 1, g_n(W) = g_n(w), g_0(W) = g_0(w)}`.
Because `g_0` is in the conditioning set, `Q̄_{0n,r} = E_0[Q̄_0 − Q̄_n | g_n, g_0]`. The factor
`(g_0 − g_n)/g_0` is a function of `(g_n, g_0)`. The tower rule gives, with no approximation:

```text
R_{3,n} = P_0[ (Q̄_{0n,r} − Q̄_{0,r})/g_0 · (g_0 − g_n) ] = P_0[ (Q̄_0 − Q̄_n − Q̄_{0,r})/g_0 · (g_0 − g_n) ]
```

The first factor tends to `(Q̄_0 − Q̄) − E_0[Q̄_0 − Q̄ | g_0]`. It does not shrink when `Q̄` is wrong,
so `R_{3,n}` is **linear** in `g_n − g_0`. The paper's gloss puts `o_p(n^-1/4)` on
`‖Q̄_{0n,r} − Q̄_{n,r}‖_2`. For an error that breaks the level sets of `g_0`, that norm stays of
order one. The gloss is a correct implication, and its premise is unsatisfiable in the generic
one-wrong case with an estimated `g`.

**Appendix B (`R̃_{5,n}`).** M424 states the exact step for the mirror branch:
`P_0{(Q̄_n − Q̄_0)(g − g_0)/g} = −P_0{(Q̄_n − Q̄_0)(A − g)/g} = −P_0{g_{2,0n,r}(Q̄_n − Q̄_0)}`, with
`g_{2,0n,r}` conditioning on `(Q̄_n(W), Q̄_0(W))` (M426) and `g_{1,0n,r}` likewise (M425). M428:

```text
R̃_{5,n} = P_0[ ( A·g_{2,0n,r}/g_{1,0n,r} − A·g_{2,0,r}/g_{1,0,r} ) · (Q̄_0 − Q̄_n) ]
```

The bracket does not tend to zero when `g` is wrong and `Q̄_n − Q̄_0` breaks the level sets of
`Q̄_0`. The term is linear in `Q̄_n − Q̄_0`. (The investigator's reduced form
`R̃_5 ≈ P_0[(Q̄_0 − Q̄_n)·h]`, `h = r − g_0 E[r | Q̄_0]/E[g_0 | Q̄_0]`, `r = (g_0 − ḡ)/ḡ`, matched
the mirror simulation: predicted 0.82/1.04/1.31 SD, measured 0.88/1.13/1.34. The docs print the
M428 form, which needs no derivation of ours.)

The bivariate construction has the same structure (M404-M407: `R_{5n} = −P_0{(g_{0n,r} − g_{0,r})/g · (Q̄_n − Q̄_0)}`,
with `g_{0n,r} = E[A | Q̄_n, Q̄_0, g]`). The correction covers both reductions.

### 2.2 When the term is `o_p(n^-1/2)`

| condition | meaning | checkable from a fit |
| --- | --- | --- |
| both nuisances consistent at the product rates | the first factor shrinks too; the product rate applies | no (the ordinary TMLE condition) |
| H2 | the consistent nuisance is known exactly, or its estimate is a function of its truth (keeps the level sets) | yes when the mechanism is known by design and declared |
| H1 | `Q̄_0 − Q̄` is a function of `g_0` (mirror: the M428 bracket's limit is zero, for example `ḡ` constant on the level sets of `Q̄_0`) | no |
| orthogonality | the error direction is orthogonal to the first factor | no |

### 2.3 The case table (binary complete data, Theorem 1 construction, either reduction)

| case | conditioning term | reported interval | evidence |
| --- | --- | --- | --- |
| both consistent at the product rates | second order | valid (Theorem 1) | registered both-correct cells |
| `Q̄` wrong, `g` declared known | `R_{3,n} ≡ 0` | valid | Theorem 1 at `g_n = g_0`; witness cell `q_wrong_g_known` |
| `Q̄` wrong, `g` a correctly specified fixed-dimension parametric model fitted by maximum likelihood (in sample or cross-fitted) | `O_p(n^-1/2)`, linear in the score | **conservative**: asymptotically linear, and the reported variance exceeds the true variance by `c'I^{-1}c` (2.4) | the derivation in 2.4; witness cells `q_wrong_g_glm`, `q_wrong_g_glm_cf` |
| `Q̄` wrong, `g` data-adaptive, error breaks the level sets of `g_0` at rate `r_n ≫ n^-1/2` | order `r_n` | **not established**: a first-order bias of order `√n r_n` SDs, which grows with `n` | witness control `q_wrong_g_slow` |
| `g` wrong, `Q̄` a correctly specified parametric model | `O_p(n^-1/2)` | not established: an extra first-order term of no fixed sign (the target depends on the `Q̄` parameters, so the projection argument fails). One probe law was calibrated | none registered; the docs claim nothing |
| `g` wrong, `Q̄` data-adaptive, error breaks the level sets of `Q̄_0` | order of `‖Q̄_n − Q̄_0‖` | **not established**: first-order bias | witness control `q_slow_g_wrong` |
| one wrong, H1 holds | 0 | valid under the remaining rates | the paper's Section 5.1 law (symmetric, 2.6) |

**What DR-TMLE establishes, in one paragraph (the release claim).** Under both-consistent
nuisances the interval is valid, as for the ordinary TMLE. With one nuisance inconsistent, the
two extra equations remove the part of the first-order remainder that is a function of the
consistent nuisance (`Q̄_{0,r}` is the conditional mean given `g_0`). The rest, `R_{3,n}` or
`R̃_{5,n}`, stays first order unless H1 or H2 holds. So the one-wrong interval is established only
for a declared known mechanism (where the ordinary TMLE interval is valid too, X15 C1) and is
conservative for a correctly specified parametric mechanism. It is not established for a
data-adaptive learner, and the witness study shows its failure. No fit can tell which case it is
in.

### 2.4 The projection derivation (parametric `g`, `Q̄` wrong)

For a logistic MLE with design `X`, `g_n − g_0 ≈ g_0(1 − g_0)X'(β_n − β_0)` and
`β_n − β_0 ≈ I^{-1}P_n S`, `S = X(A − g_0)`. So `R_{3,n} ≈ −c'I^{-1}P_n S` with
`c = P_0[(Q̄_0 − Q̄ − Q̄_{0,r})(1 − g_0)X]`. Direct computation (with `D_Y → 0` because
`g_{2,0,r} = 0` at `g = g_0`): `Cov(D*, S) = P_0[(1 − g_0)(Q̄_0 − Q̄)X]` and
`Cov(D_A, S) = P_0[Q̄_{0,r}(1 − g_0)X]`, so `Cov(D^{*,#}, S) = c`. The estimator's curve is
`D^{*,#} − c'I^{-1}S`, the residual of `D^{*,#}` after its `L_2` projection on the score span.
Its variance is `Var(D^{*,#}) − c'I^{-1}c`. The reported `σ̂² = P_n(D^{*,#})²` is therefore too
large. Equation (9) moves `g` along `Q_r/g`, a function of `g_n`, so it adds second-order terms
only. Each step is standard (linearization of an MLE, a fixed-dimension stacked estimating
equation, `L_2` projection). The docs present the derivation as the repository's, cite no
external projection theorem unless the implementer reads one first-hand, and point to the
witness cells. Predicted on law L: ATE SE ratio 1.185, arm ratios 1.074 (`_drdr_predict.log`).

### 2.5 Sources and what the implementer must read

| source | status | RM40 use |
| --- | --- | --- |
| Benkeser, Carone, van der Laan & Gilbert (2017), *Biometrika* 104(4):863-880, PMC5793673 | read (formula images above) | Theorem 1; Appendix A (via the RM19 transcription in `theorem.md`); Appendix B M424-M428; bivariate M404-M407 |
| same, Appendix A images M386, M388-M391, M408-M410 | **not read by this plan or the investigator** | implementer fetches PMC5793673 anonymously and views them before writing the A-branch defect sentence. If the fetch fails, the defect record cites Appendix B first-hand and Appendix A through the `theorem.md` transcription, and says so |
| WP 356 (2016) | not readable (Cloudflare challenge) | do not cite for RM40 |
| arXiv:1901.05056 Appendix F (v) | read by the X21 verifier, not by this plan | do not cite unless the implementer reads it first-hand |
| Díaz & van der Laan (2017) arXiv v1, Theorem 2, Condition 3 (pp. 15-20) | in `references.md`; not re-read for RM40 | implementer reads it first-hand and decides whether its remainder has the same conditioning structure (its `e` regresses on the estimated product `g_A g_Delta`). Section 3.3 gives both outcomes |

### 2.6 Why no registered study sees the term

The paper's Section 5.1 law (`W1 ~ U(−2,2)`, `W2 ~ Bern(0.5)`, `L = −W1 + 2W1W2`,
`g_0 = expit(L)`, `Q̄_0 = expit(0.2A + L)`) is invariant under `(W1, W2) -> (−W1, 1 − W2)`. If
`(b_0, b_A, b_1, b_2)` is the main-effects MLE limit, so is `(b_0 + b_2, b_A, −b_1, −b_2)`.
Uniqueness gives `b_1 = b_2 = 0` exactly. So `Q̄_0 − Q̄` and `ḡ` are functions of `L`, hence of
`g_0` and `Q̄_0`: H1 in both branches. The missing-data studies hand the consistent nuisance as
an exact law table: H2, both terms identically zero. `multi_arm_drtmle` is not H1 and fits a
correct multinomial GLM: the theory predicts a conservative interval; measured SE ratios 1.00 to
1.04 agree.

---

## 3. Text changes per file

All reader-facing text follows the STE rules in `CLAUDE.md` (one idea per sentence, 20/25 words,
no em dash or `--`, tables for parallel content, named actor, evidence per claim). Docstrings
follow numpydoc. Drafts below are starting text; the implementer runs the prose tool on them.

### 3.1 `docs/technical-reference/dr-tmle/theorem.md`

1. Line 62 onward (Theorem 1): after "Three things to read off it", add a fourth bullet: "the
   remainder conditions do not follow from the union condition and the rates. [The conditioning
   terms](#the-conditioning-terms-are-linear-in-one-error) shows why."
2. Line 343: print `R̃_{5,n}` verbatim from M428 with `(Q̄_0 − Q̄_n)`; one sentence notes the
   earlier `(Y − Q̄_n)` form has the same `P_0` value.
3. Lines 370-381: keep the transcription of the rate gloss. Replace "The paper's rate conditions
   are illustrative, not necessary" by "The paper states these rates as sufficient conditions.
   The next subsection shows that two of them fail when one nuisance is wrong."
4. New subsection `### The conditioning terms are linear in one error`, after line 381. Content:
   2.1 (both identities, as text blocks), 2.2 (table), 2.3 (case table, evidence column linking
   the witness study page), 2.4 (derivation, five to seven sentences plus one text block), and
   the release-claim paragraph of 2.3. Draft opening:

   > `R_{3,n}` and `R̃_{5,n}` are not products of two errors. Each one is linear in the error of
   > the consistent nuisance. The rates above make neither term negligible when the other
   > nuisance is wrong. The table below states when each term vanishes.

5. Line 232 (composite base result): "asymptotically linear with curve `D* − D*_Q − D*_g` under
   its score and remainder conditions. Both nuisances consistent meet them. With one nuisance
   wrong, [the conditioning terms](#...) limit the claim."
6. The "Randomized trials with missing outcomes" and "More than two arms" parts: one sentence each
   after the implementer's read of Díaz & van der Laan (2.5). Outcome A (same structure): "The
   reduction `e` regresses on the estimated product mechanism, so the same conditioning term
   arises. The one-wrong interval is established when the observation mechanism is known."
   Outcome B (the paper's Condition 3 excludes it explicitly): quote the condition with its page.

### 3.2 `docs/technical-reference/dr-tmle/index.md`

| lines | change |
| --- | --- |
| 11-25 "The release claim" | add a third paragraph: the 2.3 release-claim paragraph, shortened to five sentences, linking the theorem subsection |
| 27-31 | replace "It aims at asymptotic linearity when one primary nuisance is inconsistent, so its interval needs weaker conditions" by "It removes the part of the first-order remainder that is a function of the consistent nuisance. The interval is established with one wrong nuisance only in the cases [the theorem](theorem.md#...) lists." |
| 64-71 | keep the plain-TMLE remainder argument. Replace line 70-71 by "DR-TMLE solves two further score equations. They remove the part of that first-order remainder that is a function of the consistent nuisance. The part that is not, `R_{3,n}` or `R̃_{5,n}`, stays first order." |
| 73-78 table | row 1 becomes "you doubt one nuisance and still want an interval / an interval that is valid when the consistent mechanism is known, and conservative when it is a correctly specified parametric model. With a data-adaptive learner it is not established / ..." ; row 3 drops "The union model it stays valid over"; keep the cost column |
| 80-84 | keep "conditional validity"; the linked paragraph now carries the case list |
| 195-201 | "in each half of the union model" stays (it is about the exact-law Gateaux check, which is correct); add "These exact laws give `ĝ` a distinct value in every cell, so the conditioning term is zero on them. [The witness test](...) adds a law where it is not." |

### 3.3 `nuisance-conditions.md`, `diagnostics.md`, `validation-programme.md`, `point-treatment-tmle.md`

| file | change |
| --- | --- |
| `nuisance-conditions.md` 3-6 | "The union condition is not enough. The release claim rests on the rate conditions and on the conditioning terms of [the remainder section](...). With one nuisance wrong, those terms vanish only in the cases that section lists." |
| same 17-23 | replace "where the guarantee is bought" by a sentence that the reduced regressions estimate conditional means given the *estimated* nuisance, and a univariate rate does not control the conditioning term. Replace the archived `0.880` sentences by the section-6 outcome sentence |
| same, new bullet | "**A flexible learner for the consistent nuisance does not buy the one-wrong interval.** Its error must keep the level sets of the truth, which no fit can check. Declare a known mechanism where the design gives one." |
| `diagnostics.md` 73-75 | "Use this estimator where you can argue the rate conditions for both nuisances, or where the treatment mechanism is known. With one nuisance wrong and a data-adaptive learner for the other, the interval is not established." |
| `validation-programme.md` 28 | keep "beats a plain TMLE's", add "on that design. It does not show validity" |
| same 37-43 | withdraw "The second-order remainder that Theorem 1 assumes negligible does not vanish at these sizes". Replace by the section-6 outcome text. Keep "That is why the release claim is conditional validity" |
| `point-treatment-tmle.md` 28 | "you expect one nuisance to be inconsistent and still want an interval / a declared known mechanism (or [DR-TMLE](...), whose one-wrong interval is established only in [the listed cases](...))". If X15 has merged, also fix its line 628 (drop "or `DRTMLE`", or replace by the listed cases) |

### 3.4 Method-evidence pages

| page | add (one short paragraph or a limitations row) |
| --- | --- |
| `canonical-dr-tmle.md`, `stratified-dr-tmle.md` | the law is H1 in both branches by symmetry (2.6), so the one-correct cells measure second-order terms only. Their readings and contraction slopes near −1 stay as they are; they agree with this. Name the new fast test that pins the symmetry |
| `randomized-missing-outcome-dr-tmle.md`, `randomized-multi-arm-missing-outcome-dr-tmle.md`, `observational-missing-data-dr-tmle.md` | the drift cells hand the exact law table for the consistent nuisance, so the conditioning terms are identically zero. The cells measure the targeting, not one-wrong inference with an estimated nuisance |
| `multi-arm-dr-tmle.md` | the law is not H1 and the consistent nuisance is a correct GLM. The theory predicts a conservative interval. Measured SE ratios of 1.00 to 1.04 agree (quote through the page's claims table if the numbers are already there) |
| validation grid limitations cells of those six rows | append the same fact in a few words ("one-wrong cells on an H1 law" / "consistent nuisance an exact table"). `test_method_evidence.py` gates the limitations count; adjust per its rule |
| new page for the witness study | 5.10 |

### 3.5 `docs/references.md`, Benkeser et al. (2017) entry (1929-1944)

Add a bullet block "Source defect: the sufficient rates for the conditioning terms." Draft:

> Appendix A and Appendix B state `o_P(n^{-1/4})` rates "for example" as sufficient conditions on
> the second-order terms. Two of those terms, `R_{3,n}` and `\tilde R_{5,n}`, are linear in the
> error of the consistent nuisance (M424-M428; the Appendix A identity is in
> [the contract](technical-reference/dr-tmle/theorem.md#...)). Their sufficient rates hold only
> when the consistent nuisance is known, or when its error keeps the level sets of its truth. A
> fit cannot check the second case. The implication is correct, and its premise fails in the
> generic one-wrong case. The title's doubly robust inference therefore holds with one wrong
> nuisance only in those cases. The Section 5.1 law is symmetric, so both terms vanish on it.
> Its simulation cannot detect the gap. The RM40 review read these locators in PMC5793673,
> formula images included.

Place it beside the existing §3.1 sign record (which lives in `theorem.md`; add a one-line
cross-reference both ways). Do not touch the WP 356 entry's wording beyond adding "RM40 did not
read this version."

### 3.6 Source docstrings and the runtime text

| file | change |
| --- | --- |
| `drtmle.py:1` | `r"""Doubly-robust nonparametric inference: a TMLE with two extra score equations from reduced regressions.` (or similar; no "survives") |
| `drtmle.py` item 2 (29-42) | keep the archived numbers; replace the attribution sentence by the section-6 outcome; add the case list in four lines with a pointer to `theorem.md` |
| `drtmle.py:70-76` | "and this class closes that second gap" -> "This class removes the part of that remainder that is a function of the consistent nuisance. The rest closes only in the cases the contract lists." |
| `drtmle.py:94-108` | replace "entitled to be believed under weaker conditions" and "stays valid where a plain TMLE's stops being valid" with the case summary |
| `drtmle.py:284-304` (class) | "an influence curve whose interval is valid under Theorem 1's conditions. With one wrong nuisance it is established only for a known mechanism, and conservative for a correctly specified parametric mechanism" |
| `reduced.py:1-8` | same correction; `36-40`: "what survives a solved score equation is a product ... however badly" -> "what survives is a product only when the consistent nuisance's error keeps the level sets of its truth; otherwise a term linear in that error remains (`theorem.md`, conditioning terms)" |
| `fluctuation/reduced.py:9-10`, `inference/influence.py:1412`, `:2155` | the same wording, shortened |
| `validation/score.py:451-454` | runtime text: `f"Validity is not efficiency: the curve reported is {self._curve()}. Theorem 1 makes it valid under its rate conditions; with one wrong nuisance it is established only in the cases cleverly.estimators.drtmle lists."` Find and update every pin (`git grep -n "entitled to be believed" tests src`; `test_estimated_weight_status.py:84` asserts the old phrase is absent on another path and must assert the new phrase is absent there) |
| `tests/unit/test_drtmle_fit.py:341`, `tests/unit/test_remainder_drtmle.py` header, `tests/studies/drtmle_properties.py:29-38` | docstrings/comments only. Result-neutral (Python module hashes are not gated) |

### 3.7 Notebooks (markdown cells only)

No code cell changes, so the gated stamp half (code cells and outputs) does not move and no
re-execution is needed. The fast notebook-stamp test confirms it.

| notebook | change |
| --- | --- |
| `dr-tmle.ipynb` cell 0 | retitle to "DR-TMLE: two extra score equations, and what they establish". Replace "can protect the interval when one nuisance model converges to the wrong limit. That protection needs rate conditions on the other fits" by the 2.3 claim in three sentences |
| cell 1 table row "DR-TMLE" | add: "With a wrong assignment model and a data-adaptive outcome fit, the conditioning term `R̃_{5,n}` stays first order, so the theorem does not establish the interval on this page's design" |
| cells 10, 16 | "changes the interval's nuisance conditions" -> "changes which part of the remainder the interval needs to vanish" |
| cell 29 | "DR-TMLE protects the interval against one badly fitted nuisance" -> "DR-TMLE removes one part of the remainder that a badly fitted nuisance leaves" |
| cell 31 | "which DR-TMLE protects when the outcome model is consistent" -> "which DR-TMLE keeps consistent when the outcome model is consistent" (point consistency is correct) |
| cell 32 "How far to trust this" | the answer becomes: valid if both fits are consistent at the product rates; on this design (wrong assignment model, boosted outcome) the one-wrong interval is not established; the 200-draw probe (182/200) is consistent with that and is not a coverage result. Add a table row "the case table / when the one-wrong interval is established / this page's design" |
| `point-treatment-tmle.ipynb` 811, `collaborative-tmle.ipynb` 1418, `cross-fitting.ipynb` 1496 | routing sentences: the same wording as `point-treatment-tmle.md:28` |

Whether to redesign the DR-TMLE tutorial around a case the theory establishes is Q6. RM40 does the
honest text rewrite only.

### 3.8 Roadmap cross-references

- X15 row (if X15 has not merged): add one sentence. "Complete-data `DRTMLE` with a declared known
  mechanism is the case where the one-wrong DR interval is established ([RM40](#rm40-...)). The
  ordinary TMLE interval is valid there too." If X15 has merged, put the sentence in the
  known-mechanism part of `theorem.md` instead.
- The investigator's optional follow-up (a projected variance for a declared fixed-design
  parametric `g`, which would make the conservative case calibrated) is the same construction as
  X36 (post-beta projected SE, reserved by X21). Add one sentence to X36 when X21 adds it; no new ID.

---

## 4. Fast-tier tests

| test | file | what it shows |
| --- | --- | --- |
| **conditioning-term witness** (CLAUDE.md nonzero-witness rule) | new class in `tests/unit/test_remainder_drtmle.py` (or `test_conditioning_remainder_drtmle.py`) | a finite-support law with six or more `W` cells where the fixed `ĝ` takes the **same** value on two cells whose `Q̄_0 − Q̄` differ, so `σ(ĝ) ⊊ σ(W)`. With the exact reductions (`Q_r = E_0[Y − Q̄ | A = 1, ĝ]`, a saturated reduction learner), the remainder left after the solved equations equals the closed form derived for that setting to `rtol 1e-12` (the implementer derives the finite-sample form; at `ĝ` fixed it is the Appendix A identity with `Q̄_{0n,r}` conditioning on `(ĝ, g_0)`). Witness: the term is above a named floor (`abs > 1e-3`, never `atol=0`). Two controls make it vanish: (i) `ĝ = g_0`; (ii) a law where `Q̄_0 − Q̄` is constant on each `ĝ` level set (H1). A mutation control: conditioning the reduction on `g_0` instead of `ĝ` changes the leftover by exactly the predicted amount. A mirror case with `Q̄_n` tied across two cells for `R̃_{5,n}` |
| **paper-law symmetry** | new `tests/unit/test_drtmle_h1_symmetry.py` | the main-effects GLM limits on the Section 5.1 law, computed by quadrature (Gauss-Legendre on `W1`, sum over `W2` and `A`), have `|b_W1|, |b_W2| < 1e-10` for `Q̄` and `g`. On law L (5.2) the same code gives `L_2(Q̄_0 − Q̄ − Q̄_{0,r}) > 0.2` at each arm (computed 0.266). Pins the method-evidence sentence of 3.4 |
| **witness-study design** | new `tests/unit/test_drtmle_one_wrong_study_design.py` | exact truths by 2-D Gauss-Hermite (120 nodes); the GLM limits by quadrature score equations; the predicted conservative ATE SE ratio (≥ 1.15, computed 1.185) and its pass probability at the declared R (≥ 0.90, 5.6); the predicted `√n R_3/SD` at each control rung with `|.| ≥ 2 × 0.25` and its pass probability ≥ 0.90; the same for the mirror; the declared R, n, seeds and roles equal the `StudyRecord`. CI-safe tolerances (`rtol 1e-10`, no exact float pins) |
| **verdict rules** | `tests/unit/test_property_verdicts.py` (or the study's test) | each new rule (5.5) on synthetic summaries: pass, fail, and a mutation that flips each clause |
| score text | existing pins | the new runtime message |

The fast tier has no study run. The witness study's verdicts are recomputed from its committed
artifacts by the existing method-evidence tests.

---

## 5. The witness study

### 5.1 Registration

| field | value |
| --- | --- |
| record name (grid first cell) | "DR-TMLE with one inconsistent nuisance" |
| slug, artifacts | `drtmle_one_wrong`, `tests/canonical/drtmle_one_wrong/` |
| runner, properties | `tests/studies/drtmle_one_wrong.py`, `tests/studies/drtmle_one_wrong_properties.py` |
| reference | `None`; a zero-row equivalence artifact records the absence (no pinned comparator reports the conditioning term) |
| main scenario | `q_wrong_g_known`: `ey[0]`, `ey[1]`, `ate`, n = 4,000, R = 2,400 (the H2 case; its accuracy rows are the implementation-estimand tests). All other settings are property cells, so no conservative or failing setting enters the accuracy grid, where the 0.8-1.2 sanity band would read the predicted conservative ratio (up to 1.23 cross-fitted) as red |
| policy | `publication_policy="reporting"` |
| margins | default `Margins()` (bias 0.25 SD, coverage floor 0.90, calibration band [0.93, 1.07]) |
| modules | every study-specific module (`test_study_provenance.py` checks completeness) |
| extra artifacts | `fit-exits.csv` (exit reason and rounds per fit, as `canonical_composite_drtmle` does); `remainder-proxy.csv` (per replicate in-sample `R_3` proxy and the projected SE, 5.8) |

### 5.2 Law L (one law for both branches)

`W1, W2 ~ N(0, 1)` independent; `g_0(W) = expit(0.6 W1 + 0.3 W2)`;
`Q̄_0(a, W) = expit(−0.2 + 0.5a − W1 + 2 W2)`; `A ~ Bern(g_0)`, `Y ~ Bern(Q̄_0(A, W))`.

Non-H1, both branches: `L_2(Q̄_0 − Q̄ − Q̄_{0,r}) = 0.266` at arm 1 for the `(A, W1)` outcome GLM.
The mirror's `g` GLM on `W2` alone leaves a bracket whose limit is not zero (investigator's
`_drdr_mirror_design.log`: slope 0.0698 for the perpendicular offset). `g_0` lies inside
[0.01, 0.99] with negligible mass outside, so `g_bounds=(0.01, 0.99)` does not bind (the design
test reports the share below 0.01).

Truths: `ψ(a) = E[Q̄_0(a, W)]` by 2-D Gauss-Hermite with 120 nodes; ATE their difference.

### 5.3 Fit and learners (identical to the investigator's, so `_drdr_runs/` is a valid pilot)

`DRTMLE(guard=("Q", "g"), reduction="univariate", g_bounds=(0.01, 0.99), estimands=("ey", "ate"),
simultaneous=False, random_state=<stream>)`, `cross_fit=False` except where named `cf` (shipped
default folds).

| learner | definition |
| --- | --- |
| `Q̄` wrong | unpenalized logistic GLM on `(A, W1)` |
| `Q̄` correct | unpenalized logistic GLM on `(A, W1, W2)` |
| `Q̄` slow, perpendicular (mirror control) | correct GLM plus a fixed logit offset `3 n^(-1/3) (2 W1 + W2)/√5` (error breaks the level sets of `Q̄_0`, index `−W1 + 2W2`) |
| `g` GLM | unpenalized logistic GLM on `(W1, W2)` (correctly specified) |
| `g` known | X15's declared mechanism if merged (Q4); otherwise a fixed-prediction learner returning `g_0(W)` |
| `g` slow (control) | correct GLM plus a fixed logit offset `n^(-1/3) W2` (breaks the level sets of `g_0`). A deliberate mutation that models a learner with a slow level-set-breaking error. Labelled as such on the page |
| `g` wrong (mirror) | logistic GLM on `W2` alone |
| reductions | cubic polynomial in the raw scalar design (which lies in [0, 1], so no extrapolation): least squares for `Q_r` and `g_{r,2}`, logistic (Newton, ridge `1e-8`) for `g_{r,1}`. Do **not** use splines with linear extrapolation: the investigator's first draft exploded (185 of 1,000 SEs above 3x, 39% non-converged) |

The study-local learners are the investigator's classes (`Glm`, `QPerp`, `SplineReg`,
`SplineClf`, renamed), moved into the runner module with docstrings. The offset learners read
`n` from the data they are fitted on; the controls are in-sample only, so `n` is the sample size.

### 5.4 Cells and roles

One new property family, `one_wrong_inference`. The cell kind is the last `__` segment.

| cell | role | setting | n | R | estimands | rule |
| --- | --- | --- | --- | --- | --- | --- |
| `q_wrong_g_glm__ate__conservative` | positive | `Q̄` wrong, `g` GLM, in sample | 4,000 | 2,400 | ate | C |
| `q_wrong_g_glm__ey1__valid`, `__ey0__valid` | positive | same fits | 4,000 | 2,400 | arms | V |
| `q_wrong_g_glm_cf__ate__conservative` | positive | same, cross-fitted | 4,000 | 2,400 | ate | C |
| `q_wrong_g_glm_cf__ey1__valid`, `__ey0__valid` | positive | same fits | 4,000 | 2,400 | arms | V |
| `q_wrong_g_known__{ate,ey1,ey0}__valid` | positive | `Q̄` wrong, `g` known; **same draws** as `q_wrong_g_glm` (paired by replicate seed) | 4,000 | 2,400 | all | V |
| `q_wrong_g_slow_n{1000,4000,16000}__ate__first_order` | control | `Q̄` wrong, `g` slow | 1k/4k/16k | 1,000 each | ate | F |
| `q_wrong_g_slow__ate__growth` | control | the ladder above | | | ate | G |
| `q_slow_g_wrong_n{1000,4000,16000}__ate__first_order` | control | `Q̄` slow perpendicular, `g` wrong (mirror) | 1k/4k/16k | 1,000 each | ate | F |
| `q_slow_g_wrong__ate__growth` | control | the mirror ladder | | | ate | G |

The positive claims and their controls: the conservative and valid cells claim validity and
witness the term's presence (the SE excess). The `first_order` and `growth` controls fail the same
bias and coverage instruments when the learner breaks the level sets, which is the failure the
docs now state. The known-`g` cell on the same draws attributes the SE excess to the estimated
`g`: same reported curve, no excess.

Reported, not gated: per-rung coverage of the controls (expected 0.93 / 0.92 / 0.87 and
0.85 / 0.75 / 0.68), the paired empirical-SD ratio GLM/known (predicted 0.826/0.979 = 0.84), the
projected SE ratio of the GLM cells (expected 0.98 to 1.05), the arms of the controls, the `R_3`
proxy, and the exit counts.

### 5.5 Rules (new, shared, in `tests/studies/evidence/property_verdicts.py`)

| rule | pass when |
| --- | --- |
| C (conservative witness) | the SE-ratio 99% bootstrap interval lies wholly above `calibration_se_ratio[1]` (1.07), **and** the exact coverage lower bound ≥ `coverage_floor`, **and** the bias interval lies inside the 0.25-SD margin |
| V (valid) | coverage lower bound ≥ floor, bias inside the margin, SE ratio inside `se_ratio_sanity` (the shipped `root_n_and_efficiency` positive rule) |
| F (first-order control) | the standardized-bias 99% interval lies wholly outside ±0.25 (`bias_discriminated`), and the SE ratio is inside `UNION_MODEL_SE_BAND` (a collapsed fit cannot pass) |
| G (growth control) | the 99% bootstrap interval of `|bias/SD|(16,000) − |bias/SD|(1,000)` (independent rungs, resampled per rung, `stream_seed`) has a lower bound above 0. A second-order remainder shrinks relative to the SE; a first-order term grows as `√n r_n` |

Rule C points at "the reported SE is too large". The apply_shared_verdicts comment warns against a
gate that fails when the code improves. Here that is intended: C is a witness that the term is
present. A future projected variance (X36) is a result-determining change that re-declares this
cell in its own PR. Say so in the rule's docstring.

### 5.6 R sizing (computed in the design test, declared before the run)

Normal approximation for the SE-ratio estimator: `sd ≈ ρ/√(2R)` (the probe's MC SE 0.025 at
R = 1,000 and ρ = 1.136 matches it). Rule C passes when `ρ̂ − 2.576·sd > 1.07`.

| cell | planning value | R | pass probability | basis |
| --- | --- | --- | --- | --- |
| C, in sample | ρ = 1.136 (lowest probe value; prediction 1.185) | 2,400 | Φ(0.066·69.3/1.136 − 2.576) = Φ(1.45) = **0.93** (≈1.00 at 1.185) | `_drdr_summary.log` |
| C, cross-fitted | ρ = 1.136 (the in-sample floor; probe 1.231 at R = 400) | 2,400 | **≥ 0.93** | same |
| V cells | coverage 0.93-0.97, SE ratio 0.98-1.10, bias ≤ 0.06 SD | 2,400 | ≈ 1.00 | probe |
| F rungs | `|bias/SD|` ≥ 0.66 (lowest measured; predicted 0.84) | 1,000 | ≈ 1.00 (99% half-width about 0.08) | probe and prediction |
| G | difference ≥ 0.46 (lowest of slow-g measured 0.56, mirror 0.46; predicted 0.51 and 0.49) | 1,000/rung | ≈ 1.00 (half-width about 0.12) | same |

A smoke pilot inside the framework (R = 200 per cell, disposable, fresh seeds) must reproduce the
probe's direction and magnitude within MC error before the declaration commit. It reads only the
direction and the scale, never a positive cell's verdict statistic (the `drtmle_properties`
`308467c` lesson). R is not copied from any sibling study.

### 5.7 Budget (declared; one process per core; never beside another heavy run)

| block | fits | s/fit (probe) | CPU |
| --- | --- | --- | --- |
| GLM + known, paired, n = 4,000 | 2 x 2,400 | 0.43 + 0.30 | 0.49 h |
| GLM cross-fitted, n = 4,000 | 2,400 | 1.01 | 0.67 h |
| slow-`g` ladder | 3 x 1,000 | 0.23 / 0.30 / 0.70 | 0.34 h |
| mirror ladder | 3 x 1,000 | assume 2x for stalls | 0.70 h |
| total | about 15,600 | | **about 2.2 CPU-h** (3.3 h with 50% margin) |

Memory: n ≤ 16,000 rows, two covariates; under 200 MB per worker. While another study runs: at
most 2 processes (about 1.7 h wall). On a free machine: 10 to 15 minutes. Run once, last, after
every input settles (brief).

### 5.8 Recorded diagnostics

- `remainder-proxy.csv`: per replicate, the in-sample proxy
  `mean_i[(Q̄_0 − Q̄_n − Q̄_{0,r})(W_i)·(g_0 − g_n)(W_i)/g_0(W_i)]` (arm 1; arm 0 mirrored) with
  `Q̄_{0,r}` by quadrature along the `g_0` level set, as `_drdr_sim.py` computes it; and the
  projected SE (curve residualized on the GLM score columns). Reported on the page as the
  attribution: the bias tracks `√n R_3` and the excess tracks the projection.
- `fit-exits.csv`: exit reason per fit. Declared before the run: non-converged fits stay in the
  cells, because the shipped estimator returns them with a warning. The probe had 15/1,000 at
  the GLM n = 1,000 rung and 47/46/17 in the mirror rungs; the bias matched its prediction
  regardless.

### 5.9 Declaration commit and the red-row reading (declared before the run)

The declaration commit records: law, truths, learners, seeds, n, R, rules, the pilot's numbers,
the budget, and this reading.

| red cell | reading |
| --- | --- |
| C: SE-ratio interval reaches 1.07 | compare the recorded projected SE ratio. If it is near 1 and the reported ratio is above 1, the excess is the predicted projection and the cell lacks resolution: no defect, route to `reporting` with owner `RM40-conservative-resolution`. Never add replications |
| C or V: coverage lower bound below 0.90, or bias outside the margin | defect suspect. Diagnose (reductions, exits, truth); fix and re-run under a fresh declaration |
| V on `q_wrong_g_known` red | defect suspect (H2 is exact). Diagnose first |
| F or G fails (the term does not show) | defect suspect in the design (the law became H1, or the offset does not reach the fit) or in the estimator. Diagnose with the proxy; fix and re-declare |
| any calibration-shaped row | the brief's 2026-10-08 rule: finite-sample only when the 99% SE-ratio interval contains the predicted value, coverage agrees with nominal, and the diagnosis finds no defect |

An unfixed defect never ends as an owner row.

### 5.10 Page, grid, descriptions

- New page `docs/technical-reference/method-evidence/dr-tmle-one-inconsistent-nuisance.md`:
  claim, law, settings table, the three generated blocks, a measured-values table (quantities
  quoted through `claims.py`), and the limitations: binary outcome; two Gaussian covariates;
  univariate reduction only; `guard=("Q","g")` only; GLM and polynomial learners; the slow
  learners are fixed offsets, not fitted learners; no bivariate reduction, missing data, weights,
  strata, clusters or multi-arm; no off-the-shelf flexible learner (5.11).
- `validation-grid.md`: one row. `evidence.md`: one instrument row. `technical-reference/index.md:34`:
  one link. `descriptions.py`: every scenario, cell and the family.
- Red-cell ledger and roadmap owners only if a cell is red under 5.9.

### 5.11 The gradient-boosting case: not a cell

The HGB rows (bias 1.3 to 2.6 SD, coverage 0.36 to 0.77, in sample and cross-fitted with opposite
signs) do not test `R_3`: the proxy is about 0. A registered cell needs a declared reading, and
this case has none. An unexplained red would also block the study as a defect suspect. So it
stays out of the study and out of the docs' evidence.

It does get a bounded diagnosis in step 0b (section 9), because a 2.6-SD bias with a standard
learner could hide a `cleverly` defect:

| probe (n = 1k/4k/16k, R = 200, ≤ 2 processes, < 1 GB) | reads |
| --- | --- |
| `‖g_n − g_0‖_2` of the HGB fit (held out and in sample) per n | is the rate slower than `n^-1/4` at these n |
| the quadratic proxy `√n P_0[(g_n − g_0)²·Q̄_{0,r}/g_0²]/SD` per replicate | does the second-order term that needs `o(n^-1/4)` (inside `R_{4,n}`) match the bias |
| plain TMLE with the same HGB `g`, wrong `Q̄` | is the bias specific to the extra equations |
| DRTMLE with HGB `g` and the **correct** `Q̄` | does the bias persist when both nuisances are right (points at the learner or at positivity) |

Outcome A (the quadratic proxy explains the bias): record it in the PR description; the docs say
only what the theorem says (the rates must hold). Outcome B (unexplained, or present with the
correct `Q̄`): stop and report to the orchestrator as a defect suspect for a separate row (tier a
if a number is wrong). RM40 does not wait for B's fix, because its claims do not rest on HGB.

---

## 6. The archived `g-drift` and `q-drift` attribution

The docs say the archived programme's shortfall (best coverage 0.880; `g-drift` SE ratio 1.157,
`q-drift` 0.903; `√n R_rem` flat or not falling) is "a second-order remainder ... that does not
vanish at these sizes". That reading is withdrawn in every outcome below, because the
investigation shows a first-order alternative.

**What the archive says about the Tier-2 law** (`benchmarks/drtmle_tier2.py` at
`drtmle-validation-archive-2026-08`): `linear_dgp`, four independent standard-normal covariates.
`g-drift`: per-arm outcome GLMs on subsets (arm 1 drops `W0`; arm 0 drops `W0` and `W3`; the
error is exactly minus the dropped terms), and an additive Nadaraya-Watson backfit of `A` with
`h_n = 1.15 n^-0.125`. `q-drift`: the additive kernel outcome regression and a GLM on `{W2, W3}`.
`g_0 = expit(γ·W + c)` with `γ = (0.3, −0.2, 0.1, 0)`.

Two facts already follow from the code, and the check quantifies them:

- `g-drift` is non-H1: `Q̄_0 − Q̄ = W0` at arm 1, and `W0 − E[W0 | γ·W]` has variance
  `1 − 0.09/0.14 = 0.36`. Also `g_0` is not additive, so the additive backfit's limit is the
  additive projection of `g_0`, whose small error breaks the level sets of `g_0`. The archive's
  bias formula (`_kernel_bias`) is the product-kernel formula and is a function of `g_0`; it does
  not describe an additive fit.
- `q-drift`: the outcome truth is affine per arm, so the additive smoother is consistent and its
  bias `−h²β·w` is a function of `Q̄_0`. The deterministic part of `R̃_{5,n}` is then zero. Only
  its stochastic part (the smoother's noise, which does not keep the level sets) can act, and that
  part moves the variance, which fits the 0.903 SE ratio.

**The cheap check** (`reviews/rm40/drift_attribution.py` plus its log, committed; one process,
under 1 GB, a few CPU-minutes, no DRTMLE fit):

1. Re-implement `linear_dgp` from the archive (assert its sampled moments against the archived
   `REFERENCE_N = 200,000` fit of `wrong_mechanism_coefficients`).
2. `g-drift`, per arm and n ∈ {600, 1,200, 2,400}: the expected backfit `E ĝ_n` by averaging the
   archived smoother over 50 draws (or one fit at n = 200,000 for the limit); `Q̄_{0,r}` in closed
   form (Gaussian, affine `Q̄_0`); the population `R_3(n) = P_0[(Q̄_0 − Q̄ − Q̄_{0,r})/g_0·(g_0 − Eĝ_n)]`
   on 10^6 evaluation draws; the predicted standardized bias `√n R_3(ATE)/SD`; and the predicted
   SE ratio from the variance part, `sd(D#)/sd(D# − Π_add[f]·(A − g_0))` with
   `f = (Q̄_0 − Q̄ − Q̄_{0,r})/g_0` and `Π_add` the `g_0(1−g_0)`-weighted least-squares projection on
   an additive spline basis.
3. `q-drift`: confirm the deterministic `R̃_{5,n}` part is 0 to quadrature error; predict the
   variance part's SE ratio the same way with the mirror weight.
4. Compare with the archived measured DRTMLE bias, SE ratio and `√n R_rem` per size (from
   `docs/drtmle/coverage-study.md` and `investigation-log.md` at the tag; cite the table and line).

**Decision rule, declared in the script header before running:**

| outcome | criterion | docs text (`validation-programme.md`, `nuisance-conditions.md`, `drtmle.py` item 2) |
| --- | --- | --- |
| confirmed | `g-drift`: non-H1 measure > 0.05, predicted standardized bias has the archived sign and lies within 30% of it at n = 2,400, or the predicted SE ratio lies within 0.05 of 1.157 | "The `g-drift` shortfall matches the first-order conditioning term `R_{3,n}` (probe `reviews/rm40/...`). It does not vanish at any size" |
| refuted | predicted bias below a third of the archived value and predicted SE ratio within 0.03 of 1 | "The shortfall is not attributed. The conditioning term does not account for it (probe ...)" |
| inconclusive | otherwise | "The shortfall is not attributed. A first-order conditioning term is a candidate (probe ...)" |

`q-drift` gets its own row of the same table with `R̃_{5,n}`'s variance part. If unconfirmed,
`q-drift` reads "not attributed".

---

## 7. Status or refusal change?

**Recommendation: no status change, no refusal.** The decision belongs to the orchestrator (Q2).

| option | for | against |
| --- | --- | --- |
| **A. keep `influence_curve`; correct the claims; witness study** (recommended) | Theorem 1 holds under both-consistent nuisances, the same unverifiable product-rate footing as every shipped TMLE interval. The status machinery encodes facts a fit knows (estimated weights, undeclared plug-in, boundary nodes), never unverifiable nuisance conditions. The defect is in the claim | users who chose DR-TMLE because they doubt one nuisance get an interval whose extra protection is not established; only docs and the `score_check` text say so |
| B. a non-inferential status for every guarded fit | no interval rests on an unestablished case | withholds the valid both-consistent interval that plain TMLE reports under the same conditions; makes `DRTMLE` strictly worse than `TMLE` |
| C. a status keyed on learner type (GLM vs flexible) | matches the case table | no source gives a learner-level criterion; a "correct GLM" is not checkable either; a GLM label says nothing about specification |
| D. status keyed on a declared known mechanism (X21's user choice for adaptive IPTW: intervals only under H2) | mirrors the X21 decision of 10-08 | X21's IPTW has no both-consistent fallback, so H2 was its only valid case. DR-TMLE has one. Applying D would be option B with an exception |

The repository rule "intervals ship only where the cited theory holds" is satisfied by A: the
cited theorem holds under its stated conditions, which include the both-consistent case. What
fails the rule today is the docs' *extension* of the theorem to the one-wrong case, and A removes
that extension. The runtime `score_check` sentence (3.6) carries the correction to every user who
runs `validate()`.

---

## 8. The roadmap row text

Insert after the RM39 details section. Table row after RM39's row:

```markdown
| 0.2 | RM40. Correct the DR-TMLE inference claim when one nuisance is wrong | a | the contract in [RM40](#rm40-correct-the-dr-tmle-inference-claim-when-one-nuisance-is-wrong), its tests, the witness study, and passing handoff checks |
```

Tier table: row `a` reads `RM40` instead of "no open row". (Q1: by the tier rule a tier-a row
ranks above RM39's tier b. The orchestrator placed RM40 after RM39. If Q1 is accepted, swap the
priorities: RM40 0.1, RM39 0.2. IDs and anchors do not change.)

Details section:

```markdown
### RM40. Correct the DR-TMLE inference claim when one nuisance is wrong

The DR-TMLE contract states that the interval stays valid when only one of the two nuisances is
consistent. Theorem 1 of Benkeser et al. (2017) does not give that claim. Its remainder conditions
include two conditioning terms, `R_{3,n}` and `R̃_{5,n}`. Each term is linear in the error of the
consistent nuisance. The paper's sufficient rates do not make either term negligible when the
other nuisance is wrong.

| case | the reported interval | basis |
| --- | --- | --- |
| both nuisances consistent at the product rates | valid | Theorem 1 |
| outcome regression wrong, known treatment mechanism | valid. `R_{3,n}` is zero | Theorem 1 at the true mechanism |
| outcome regression wrong, correctly specified parametric mechanism | conservative | an `L_2` projection on the mechanism's score |
| one nuisance wrong, data-adaptive learner for the other | not established. A probe found a bias that grows with `n` | the conditioning term is first order |

No registered study can detect the term. The canonical law is symmetric, so the term vanishes on
it. The missing-data studies give the consistent nuisance as an exact law table. The row takes
tier a, because the documented interval has no derivation in the last case of the table.

| part | acceptance |
| --- | --- |
| (a) the contract | the theorem page states both identities, the case table and the projection derivation. The release claim in every DR-TMLE page, docstring and tutorial matches the case table |
| (b) the source | the Benkeser et al. (2017) entry in the references records the sufficient rates as a source defect, and it cites only locators that a reviewer read |
| (c) the archived shortfall | the validation programme withdraws its second-order attribution. A committed probe confirms, refutes or leaves open a first-order attribution, under a rule fixed before the probe runs |
| (d) a nonzero witness | an exact-law test shows a nonzero conditioning term where the estimated mechanism ties two cells, and two controls where it vanishes |
| (e) a witness study | a registered `reporting` study on a law where neither term vanishes. A conservative cell with a correct parametric mechanism, a known-mechanism cell on the same draws, and two controls that must fail: a slow mechanism learner and its mirror |
| (f) inference status | no status changes. A fit cannot tell which case it is in, and the both-consistent interval is valid |
| (g) no study moves | no existing study regenerates. The code change is one message text |
```

(Adjust (f) to the orchestrator's decision on Q2. "A probe found" cites the investigation; when
the study lands, the delivery PR removes the row anyway.)

---

## 9. Ordered delivery

| step | what | gate |
| --- | --- | --- |
| 0 | worktree `cleverly-tmle-beta-rm40` on `agent/beta-rm40` from `origin/main` (after X15 merges, Q4); own venv; read CLAUDE.md, the brief, this plan; fetch and view PMC5793673 Appendix A images (2.5) | images read or the fallback recorded |
| 0a | the archived attribution probe (section 6), rule in the header first | log committed under `reviews/rm40/` |
| 0b | the HGB diagnosis (5.11), ≤ 2 processes | outcome A or B recorded; B stops and reports |
| 0c | read Díaz & van der Laan (2017) Theorem 2 / Condition 3 (2.5) | outcome recorded for 3.1 item 6 |
| 1 | fast tests of section 4 (witness, symmetry); they must fail on the planned mutations | green; mutations proven with a hash-verified backup, one process |
| 2 | docs, docstrings, runtime text, notebooks (section 3); `python -m tests.prose`, judge each finding, `--update`, `accepted:` lines in `tests/prose-report.md` | prose gate green |
| 3 | study modules, rules, design test, descriptions, page skeleton with empty generated blocks | design test and rule tests green. The registry entry, grid row and page land with the artifacts in step 7, so the evidence tests never see a registered study without artifacts |
| 4 | smoke pilot (R = 200, disposable) | direction and scale match the probe |
| 5 | declaration commit (5.9); `git ls-files --eol` on every added file (LF); push `agent/beta-rm40` (run guard) | pushed |
| 6 | the declared run, once, on a free machine (or ≤ 2 processes) | complete artifacts |
| 7 | read every cell under 5.9; fill the page via `python -m tests.studies.evidence.document`; grid, evidence, index rows; red-cell owner only per 5.9 | |
| 8 | `ruff format` + `ruff check` over the tree (Markdown examples), mypy, `pytest -q -n auto --dist loadgroup`, `nox -s docs` (`-W`) | all green |
| 9 | `git merge origin/main`, re-run the fast suite, PR (body per `docs/development/pull-requests.md`: the study and its regenerate command; "no other study regenerated: no result-determining change"; the probes and their outcomes) | `gh pr view --json mergeable` MERGEABLE, CI green |

Provenance: no reference source changes, so no `provenance-revisions.md` row. Edited Python
modules of existing studies (comments only) are not gated. The new study's manifest lists its own
modules. The roadmap row leaves `docs/roadmap.md` in the delivery PR; update every link to the
RM40 anchor (the theorem page and references link the evidence page, not the roadmap).

## 10. Risks

| risk | mitigation |
| --- | --- |
| docs edits conflict with X15 (theorem known-mechanism section, `point-treatment-tmle.md`, DR pages) | branch after X15 merges (Q4); or rebase at step 9 |
| the conservative cell's ratio is lower than planned and C is red | 5.9 reading routes a no-defect red to reporting; R is fixed |
| the mirror's non-convergence grows in the framework (sklearn vs Newton learners) | the study reuses the investigator's learners; the pilot checks the exit share |
| a reader reads "conservative" as "valid in general" | the case table names "correctly specified fixed-dimension parametric" and the page's limitations say so |
| the Appendix A images differ from the RM19 transcription | step 0 reads them; a difference becomes a theorem-page fix in this PR |
| the prose tool flags formulas and terms | statistical terms are exempt; record `accepted:` reasons |

## 11. Open questions for the orchestrator

- **Q1 (priority).** Tier a by the queue's own rule ranks above RM39 (tier b). Keep RM40 at 0.2
  as directed, or swap to RM40 0.1 / RM39 0.2? Recommendation: swap, since RM40 does not depend
  on RM39 and its run is small.
- **Q2 (status).** Option A (no status change) recommended, section 7. Confirm, or choose D like
  X21.
- **Q3 (row PR).** Land the roadmap row first as a docs-only PR (as RM39 did), or only in the
  delivery PR (where it is added and removed at once)? Recommendation: a row PR now, because the
  study waits for the machine.
- **Q4 (sequencing with X15).** Branch RM40 after X15 merges, so the known-mechanism cell uses the
  declared mechanism and the docs do not conflict? Recommendation: yes; the docs and fast tests
  can be drafted earlier in the worktree.
- **Q5 (X15 now).** X15's branch routes "flexible treatment learner, wrong outcome regression" to
  "the declared mechanism or `DRTMLE`" (`point-treatment-tmle.md:628`). Ask the X15 agent to drop
  the `DRTMLE` half before X15 merges? Recommendation: yes, a one-line edit plus the prose ledger.
- **Q6 (tutorial).** RM40 rewrites the DR-TMLE tutorial's markdown honestly. Its design (wrong
  assignment model, boosted outcome) is a case the theory does not establish. Redesign the
  tutorial later around an established case, or keep it as a workflow page with the corrected
  claim? Recommendation: keep it in RM40; open a notebook follow-up only if the user wants a
  showcase of an established case.
- **Q7 (missing-data routes).** If step 0c finds Díaz & van der Laan's remainder has the same
  conditioning structure, RM40 corrects those claims the same way (no new cells). If their
  Condition 3 is stricter, RM40 quotes it. Accept that scope?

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
