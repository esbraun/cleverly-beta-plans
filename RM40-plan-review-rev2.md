# RM40 plan review, rev 2 (delta check)

Reviewer: delta check, 2026-10-08. Read: `RM40-plan-review.md`, `RM40-plan.md` rev 2 (section 12
changelog, decisions Q1-Q8), `_rm40_plan_rev1.md`, `_rm40rev_*.py`, `AGENT-BRIEF.md` (sizing and
red-row rules). Repo read only through `git show`/`git grep` at `origin/main` = `934fe866`. The
plan was read at `572501b8`. Between the two, only `docs/roadmap.md` changed among the DR-TMLE
files (longitudinal-mtp rows), so F5 line numbers may shift. X15 is still unmerged. Archive tag
`drtmle-validation-archive-2026-08` (`7bcfe422`) read for section 6. Nothing in the plan or the
repo was edited.

New probe, beside this file: `_rm40rev2_witness.py` (numpy only, under one second). It is
written from the plan's text and shares no code with `_rm40rev_finite.py`. It checks the 4.1
witness law, its controls, two library-style mutations, a 4-cell mirror, and the 4.2 law-L floors
by 80x80 Gauss-Hermite quadrature. The existing `_rm40rev_se.py` was re-run for the per-n SE
ratios.

---

## 0. Resolution table

| finding | resolved? | note |
| --- | --- | --- |
| **T3** (blocker) | **design yes, wiring no** | the law exposes `R_3`, it is distinct from `TIED_G`, and every control behaves as stated. As written, the mutation cannot fail the assertion the plan names, and the "shipped correction functions" are not in the path. See N1 (Major, small edit) |
| **T1** | **yes** | corrected condition verified: `h ≡ 0` iff `1/ḡ − 1/g_0` is a function of `Q̄_0`. Law-L numbers reproduced. State it per arm (N9) |
| T2 | yes | `R_4` premise, bias-only sentence, finite-support note all present |
| T4 | yes | `φ(g_0)` paragraph and release paragraph |
| S1 | yes | section 7 and release paragraph |
| **C1** | **mostly** | all 13 rows of the old C1 table are in section 1. The re-grep finds 8 more sites, two of them in the notebook that RM40a edits. See N2 |
| C2 | yes, with 4 new drafts that overcorrect | see N3 |
| **W1** | **yes** | 0.92 (in sample, R = 4,000) and 0.96 (cross-fitted, R = 3,000) reproduced. See N5 for two precision points |
| W2 | yes | departure stated and justified. One internal contradiction (N6) |
| W3 | yes | F one-sided, G signed |
| W4 | yes | 17,000 fits, 2.7 CPU-h reproduced. Decision Q1 still says 2.2 (stale, verbatim) |
| W5 | yes | |
| **D1** | **yes for `g-drift`; new gap for `q-drift`** | both-wrong limit confirmed in archived code. The bias-only rule is right for `g-drift`. Its justification, "a long SE cannot cause a shortfall", does not hold for `q-drift`, whose SE is short. See N4 |
| D2 | mostly | band and refuted rule need one clarification each (N4) |
| Z1 | yes | |
| R1 | yes, except one sentence | the references draft's "only when" omits H1 (N3) |
| **P1** | **yes** | RM40a stands alone, given the declared X15-first ordering. Acceptance split (a)-(i) is consistent with sections 0 and 9. Two small points (N7) |

---

## 1. T3: the fast witness

### What I verified (`_rm40rev2_witness.py`)

| quantity | plan | reviewer |
| --- | --- | --- |
| `R_3(t)/t`, 4-cell law, `t = 1e-3, 1e-2, 5e-2` | 0.1875, exactly linear | 0.187500000000007, 0.1875, 0.1875 |
| leftover vs `R_3 + R_4` | rtol 1e-12 | relative error at most 1.8e-16, with `R_4 := P_0[F(g_0−ĝ)²/(ĝ g_0)] + P_0[(Q̄_{0,r}−Q_r)(g_0−ĝ)/ĝ]` |
| leftover`/t` | tends to 0.1875 | 0.1875015, 0.1876520, 0.1913596 (`R_4 ≈ 1.52 t³`, so the gap is `O(t²)`) |
| H1 control `Q̄_0 = (.3,.3,.4,.4)` | `R_3 ≡ 0` | leftover −2.7e-19, `R_3 = 0` |
| H2 control `ĝ = g_0 + t(g_0 − 0.5)` | leftover `≡ 0` | 0.0 with the exact reduction and with the limit reduction |
| exact `E[· | ĝ_t]` artifact | leftover `≡ 0` | 0.0 at both `t`. It is `R_4 = −R_3` exactly, as 2.1 says |
| mirror, `Q̄_0` tied, `Q̄_n = Q̄_0 + s k`, `ḡ = 0.5` | linear, nonzero | leftover`/s` = 0.208333 at both `s` (exactly linear: `h` does not depend on `Q̄_n`) |
| H1-mirror `ḡ = g_0/(1 + 0.5 g_0)` | zero | 1e-20 |

**Distinct from `TIED_G`: yes.** `TIED_G` ties `ĝ` where `g_0` is untied, so `R_3 = 0` and the
coarse-reduction term is nonzero. The witness ties `g_0`, splits it with `ĝ_t`, and hands in the
limit reduction, so `R_3 ≠ 0`. The artifact row shows the two are complementary: the `TIED_G`-style
conditioning on `ĝ` zeroes this witness.

### N1 (Major for RM40a, small edit): the assertions and the mutation are wired to the wrong quantity

1. **Assertion (iii) cannot fail.** It puts the floor on the closed-form `R_3(t)/t`, which the test
   computes itself from `F` and `h`. The plan's mutation changes the reduction handed to the
   library path, which moves the leftover, not `R_3`. So "(iii) fails" is false. Put the floor on
   `|leftover(t)/t|`, the quantity that comes through the library.
2. **Assertion (i) can be an identity.** If `R_4` is built from the *handed-in* reduction, then
   `leftover = R_3 + R_4` holds for any reduction, and (i) cannot see the conditioning mutation
   (in the artifact row `R_3 + R_4 = 0 = leftover`). Write `R_4` in closed form with an
   independently computed `Q̄_{0,r}`, as in the table above.
3. **The "mutation" is a fixture swap, not a source mutation.** Conditioning the handed-in
   reduction on `ĝ` is the same case as the artifact control. It needs no hash-verified backup,
   and it does not test library code. Keep it as a parametrized negative case.
4. **The library is not in the path as described.** Section 4.1 says the leftover goes through
   "the shipped correction functions (as `test_remainder_drtmle.py` does)". That module takes only
   `D*` from the library (`binary_means`). It builds `D*_g` and `D*_Q` longhand in `_extra_curves`.
   To let "a sign or mask error in the library move it", route `D_A` through
   `cleverly.inference.influence.reduced_corrections` (or the fluctuation covariates), and prove a
   source mutation there (sign of the correction, or the denominator) under the backup protocol.
5. **On this law the guard removes nothing at first order.** `Q̄_{0,r} = (0, 0, −0.15, −0.15)` is
   constant on each tie and `h` has mean zero within each tie, so `P_0 D_A = O(t²)`. A sign-flipped
   `D_A` moves the leftover by 0.56% at `t = 1e-2` (1.8661e-3 vs 1.8765e-3); dividing by `g_0`
   moves it by 0.28%. Assertion (i) at rtol 1e-12 still catches both, but only through
   second-order terms. Add a `g_0`-measurable component to the direction, for example
   `ĝ_t = g_0 + t(h + κ(g_0 − 0.5))`. `R_3/t` stays 0.1875, because `E[F | g_0] = 0`, and the guard's
   first-order removal becomes visible. A dropped or flipped guard then fails at first order.
6. **Arm 0 is unspecified.** The 4-cell law gives arm-1 values only. Give `Q̄_0(0,·)`, `Q̄(0,·)` and
   the arm-0 direction, or restrict the witness to `ey1` and say so.

Note: assertion (ii), "`R_3(t)/t` equal at both `t`", is true by construction of the closed form.
Keep it as an arithmetic pin. It is not evidence of linearity; (iv) on the leftover is.

---

## 2. T1: the mirror condition

Correct. With `r = (g_0 − ḡ)/ḡ` and `h = r − g_0 E[r | Q̄_0]/E[g_0 | Q̄_0]`: if `r/g_0 = c(Q̄_0)` then
`h = g_0 c − g_0 c = 0`. Conversely `h = 0` gives `r/g_0 = E[r | Q̄_0]/E[g_0 | Q̄_0]`. Section 2.7's
paper-law reason holds: `Q̄_0(a,·) = expit(0.2a + L)` is strictly monotone in `L`, so `g_0 = expit(L)`
is a function of `Q̄_0(a,·)`.

Law L by quadrature: the `W2`-only GLM limit is `(0.0000, 0.2772)`, and `L2(h) = 0.2500` at both
arms. That clears the 4.2 floor of 0.05 by 5x (a floor of 0.2 would also hold). The T1
counterexample `ḡ = E[g_0]` gives `L2(h) = 0.3050` at both arms, as the plan states.

N9 (Minor): the 2.2 table says "per arm" in 2.3's header only. For arm 0 the mirror condition is
`1/(1 − ḡ) − 1/(1 − g_0)` a function of `Q̄_0(0,·)`. Say so once in 2.2.

---

## 3. C1: re-grep of `origin/main`

Terms: those of plan section 1, plus "guards against", "what this variant buys/is for", "however
badly", "univariate rate", "first-order remainder", "reduced-dimension", "conditional validity",
"one-wrong", "doubt". Scope: `README.md`, `docs/` (pages and notebooks), `src/`, `tests/unit`,
`tests/studies`.

### N2 (Minor; two items are in RM40a's own notebook): sites still missing from section 1

| site | text | change |
| --- | --- | --- |
| `docs/examples/dr-tmle.ipynb` cell 1, DR-TMLE row | "Theorem 1 of Benkeser et al. (2017) makes the non-cross-fitted estimator asymptotically linear. The theorem needs rate conditions on the outcome fit and the reduced regressions" (in the column "when the assignment model converges to the wrong limit") | this is the withdrawn claim. The plan's 3.7 *appends* a sentence. Replace this sentence instead, or the cell contradicts itself |
| same, cell 22 | "so this law does not show the failure that DR-TMLE guards against"; "The term that the extra equations remove was therefore already small" | the extra equations remove only the part that is a function of the consistent nuisance. Reword both |
| `tests/unit/test_remainder_drtmle.py:546-552` (class docstring) | "why the reduced regressions may be estimated at univariate rates however badly the primary nuisances do: what survives a guard is a **product**" | same claim as `reduced.py:36-40`; same correction |
| same, 55-66 | the block under line 55 also says "at most one of the two errors fails to vanish and so at most one projection is non-negligible" | the plan lists line 55. Cover the whole block, as for `index.md` 131-135 |
| `tests/unit/test_influence_drtmle.py:3` | "The variance is the whole of what this variant buys" | test prose; add the case-table qualifier |
| `docs/technical-reference/dr-tmle/index.md:76` (row 2) and `src/cleverly/validation/score.py:439-443` (comment) | "This is the case the variant is not for"; "that is exactly the case the variant is not for" | after RM40a, both-consistent is the main case where the interval is established. "Not for" now implies the variant is *for* the one-wrong case. Write "the corrections add cost and no asymptotic gain". The plan keeps the score.py remark verbatim |
| `src/cleverly/estimators/drtmle.py:477` | "reductions taken at the sampling law leave a first-order remainder a single guard no longer removes" | add "on the exact law" |
| `docs/roadmap.md` F5 (about line 1384) | "Ordinary-TMLE implementations do not establish collaborative or doubly robust inference for these compositions" | implies DR-TMLE establishes "doubly robust inference" elsewhere. Write "the C-TMLE or DR-TMLE corrections" |

Note, no change needed: `sensitivity/omitted_variable.py:190` (runtime refusal, "the case DR-TMLE
guards against") and `index.md:119`, `drtmle.py:193` use "guard" as the keyword's name. That is API
vocabulary, not a validity claim. `validation-methods.md:2074` and `evidence.md:35` describe the
plain-TMLE remainder instrument; out of RM40's scope. `validation/nuisance.py:11` and `tmle.py:35`
are correct plain-TMLE statements. `targeting.md:200` and `reduced.py:514` tie fixed dimension to
condition (E), which is correct.

### N3 (Minor): drafts that overcorrect

| draft | problem | fix |
| --- | --- | --- |
| 3.7 cell 1: "the conditioning term `R̃_{5,n}` stays first order" | not established either way. The term is first order only if the outcome fit's bias along `h` is `≫ n^{-1/2}` | "is not shown to be negligible. The theorem does not establish the interval on this page's design" |
| 3.1 item 3: "two of them fail when one nuisance is wrong" | they need not hold. Under H1 or H2 they hold | "need not hold" |
| 3.5 references: "The rates hold in the one-wrong case only when that nuisance is known, or when its error keeps the level sets of its truth" | omits H1, where `F = 0` and the term vanishes | add "or when the law makes the term vanish (H1)" |
| 3.2 `index.md` 131-135: "and `R_{3,n}` remains" | it is zero under H1, H2 and known `g` | "and the conditioning term can remain ([theorem](...) lists when it vanishes)" |

The other drafts are accurate. I found no draft that withdraws DR **point** consistency (cell 31
keeps it). The release paragraph, the class docstring, the `score.py` runtime sentence, `methods.py`
790/881/903, `evidence.md` 224-228 and the `influence.py` 1440-1458 replacement match the case
table.

---

## 4. W1: R sizing

Rule C passes when the 99% lower bound, approximately `ρ̂ − 2.576·sd`, exceeds 1.07, with
`sd = 1.08·ρ/√(2R)`.

| cell | planning value | R | sd | threshold | z | pass probability |
| --- | --- | --- | --- | --- | --- | --- |
| C, in sample | 1.124 | 4,000 | 0.01357 | 1.1050 | 1.40 | **0.920** |
| C, in sample, at the pooled point 1.144 | 1.144 | 4,000 | 0.01381 | 1.1056 | 2.78 | 0.997 |
| C, cross-fitted | 1.138 | 3,000 | 0.01587 | 1.1109 | 1.71 | **0.956** |
| C, cross-fitted | 1.138 | 2,400 | 0.01774 | 1.1157 | 1.26 | 0.896 |

All reproduce the plan. The joint pass probability with C's coverage clause (predicted 0.975,
99% lower bound about 0.969) and bias clause (probe −0.02 SD, half-width 0.041) stays at about
0.92. The method is the brief's pass-probability rule with the planning value in place of perfect
calibration. That is the right adaptation for a cell whose target is not 1.

### N5 (Minor)

- "Lower 90% bound, 1.124" is **one-sided**: 1.144 − 1.2816 × 0.0153 = 1.1244. Two-sided gives
  1.119. Say "one-sided".
- The inflation factor is conservative but not uniform. Re-running `_rm40rev_se.py`: bootstrap sd /
  `ρ/√(2R)` = 1.09 (n = 1k), 1.07 (4k), 0.97 (16k), 0.96 (cross-fitted). Keep 1.08 and say it is
  the upper end.
- The known-mechanism V cells are held only to the 0.8-1.2 band. The probe's n = 4k point is 1.045
  [0.989, 1.101] at R = 1,000; X15's study reads 0.97-0.98. If "valid" is meant as calibrated, hold
  `q_wrong_g_known` to the shipped [0.93, 1.07] rule: at R = 4,000 its pass probability is about
  0.999 under perfect calibration, and about 0.27 if 1.045 were the truth. Declare which rule the
  cell answers to. Either choice is defensible; leaving it implicit is not.

---

## 5. D1 and D2: the archived drift attribution

Confirmed at the tag: the archived 1.157 and 0.903 are Tier 2 (`coverage-study.md:942`, clause
1.5). `KernelMechanism` is an additive Nadaraya-Watson backfit of the arm indicator on the
probability scale (`benchmarks/drtmle_tier2.py:347-369`). `linear_dgp`'s
`g_0 = expit(0.3 W_0 − 0.2 W_1 + 0.1 W_2)` is not additive there. So the `g-drift` mechanism limit is
the additive projection of `g_0`, and the cell is both-wrong in the limit. The `q-drift` outcome
smoother's population limit on this affine, Gaussian-design law is `β·w/(1 + h²)` plus a constant,
a function of `Q̄_0(a,·)`. So its deterministic mirror part is zero, as section 6 says.

### N4 (Minor, RM40b)

- **`q-drift`'s SE is short, not long.** Its archived ratio is 0.903. A short SE does cause
  under-coverage: `r = 0.903` alone gives `2Φ(1.96 × 0.903) − 1 = 0.923`. The archive records
  `b = 0.664` and coverage 0.844-0.848 at n = 2,400 (`investigation-log.md:1626-1635`). The rule's
  reason, "a long SE cannot cause a shortfall", is true for `g-drift` (1.157) only. For `q-drift`,
  let a matching predicted variance part count as a **partial** account ("the variance part
  accounts for about N points of the shortfall"), and keep the bias criterion for the rest.
- **Write the band as `max(0.30·|archived bias|, 2·MC SE)`**, and the refuted rule as
  "|predicted| below |archived|/3, or of the opposite sign, and outside the archived 2-MC-SE
  interval".
- **The projection error is likely small.** The index SD is 0.37, so `g_0` is nearly linear, and
  the non-additive part of `expit` is about `s³/48`, of order 1e-3. Make the confirmed text name
  whichever of (a) and (b) dominates. As drafted it leads with "does not converge to `g_0`, which is
  outside Theorem 1", a fact that may explain little of the bias. The RM40a sentence in
  `validation-programme.md` is true as a fact of the code; add "RM40b sizes this error".
- **Fix the facts in the section 6 table.** The `g-drift` outcome models are OLS
  (`LinearRegression`), not GLMs. The column indexing is mixed: the outcome subsets are written
  0-indexed (drops `W0`; `W0, W3`), but the mechanism is written 1-indexed (`{W2, W3}`; in code it
  is columns `(1, 2)`). The intercept `c` is 0. Use one convention.

---

## 6. P1: does RM40a stand alone?

Yes, given the declared ordering (both PRs branch after X15 merges; X15's study is cited by
RM40a). RM40a holds both fast tests, step 0c, the composite route, the references record, the
committed probe (Q8) and the roadmap row with RM40b's parts left open. It names no RM40b study and
reads no RM40b probe. The acceptance split agrees with sections 0 and 9: (a)-(f) RM40a; (g) split;
(h), (i) RM40b. Part (a)'s "every notebook claim matches the case table" is met by the interim
cell-32 statement, so RM40b's redesign is not a hidden RM40a dependency.

### N7 (Minor)

- The withdrawn-attribution text says "under re-examination in RM40b" in sections 0 and 12, and
  "in [RM40](../../roadmap.md#rm40-...)" in 3.3 and 3.6. RM40b is not a roadmap ID. Use the RM40
  anchor everywhere.
- Q8 asks for "the command and seeds recorded". Section 3.9 asks only for the SHA header. Add both.
- The pooled "1.144 ± 0.015" comes from the reviewer's `_rm40rev_se.py`, not from the
  investigator's committed script. If RM40a's docs cite it, commit the pooling with the probe.
  Otherwise cite the range 1.136-1.149 only. The raw `_drdr_runs/*.csv` are not part of the
  committed probe, so every cited number must be in `drdr_summary.log`.
- Part (e) says "the witness law". In RM40a that law has no study yet. Call it "law L".

---

## 7. The red-row departure (5.9)

**Justified.** A conservative cell's target is not nominal. At ρ = 1.144 the predicted coverage
is `2Φ(2.242) − 1 = 0.975`. At R = 4,000 the coverage SE is about 0.0035, so 0.975 is about 7 SE from
0.95. The brief's literal rule would therefore read a correctly conservative cell as a defect
suspect. Putting the predicted target in place of 1 and 0.95 keeps the rule's structure: interval
test, coverage test, diagnosis, and no unfixed defect as an owner row. The plan states the
departure and its reason, as W2 asked.

### N6 (Minor)

- State the predicted coverage number and its test: 0.972 at the planning value 1.124 (0.975 at
  1.144). For example, "the 99% coverage interval contains 0.972".
- Section 10's risk row says "the in-sample C cell is still red (ratio below 1.124) | 5.9 routes a
  no-defect red to reporting". Under 5.9, an interval that excludes 1.124 is a defect suspect, not
  reporting. Align the risk row with 5.9.

---

## 8. Verdicts

| PR | verdict | required before work starts | can fold during implementation |
| --- | --- | --- | --- |
| **RM40a** | **approve after a small rev (rev 2.1), or binding implementer notes.** No blocker remains. T3's design is right, but its test wiring (N1) is what acceptance (d) proves, so fix it in the plan text | N1 (items 1-4; 5 and 6 recommended), N2 (cell 1 and cell 22 at least, because RM40a edits that notebook) | N2 test-prose rows, N3, N7, N9 |
| **RM40b** | **approve.** W1, W2, W3 and D1 (for `g-drift`) are resolved; sizing reproduced | none blocks steps 0a/0b | N4 before the probe header is written; N5 and N6 before the declaration commit |

Summary: rev 2 resolves every rev-1 finding in substance. One new Major sits inside the T3
remediation: the witness floor and the mutation target the closed form rather than the library
path, and the library's correction block is not actually in the path. The fix is a few lines of
section 4.1.
