# X5 plan review 13 (rev 8.6, narrow repeat review of the review 12 remediation)

**Verdict: amend the text, then proceed.** Every review 12 finding is remediated as its two
tables say, with one exception. The recomputed limits and predictions reproduce, no cell changes
kind, and the must-fail retention figures hold. The exception is the Lemma-1 arm's class. As 5.3
words it, with the feature at the true nuisances, its q3+L1u limit is (+0.43, +0.03, +0.57). The
plan says the limit is the exact (−0.02, +0.03, −0.00), and that holds only when the feature is
taken at the cell's own nuisance limits, which means q3 for q (major 1). The other thread's
in-progress step-5 code already does this (`lemma1_q_version`), so the fix is to the text and to
one design-test control. Nothing blocks step 5 or the implementation review. Major 1 must be fixed
before the declaration.

Read: `git diff b2334dc7 1a6edbb4 -- rows/X5` (rev 8.5 to rev 8.6), with the plans README,
`guide/process.md` (narrow repeat review), `guide/studies.md` ("Nuisances in estimator studies")
and the nuisance row of `guide/decisions.md`, which is now dated 2026-11-30 and records "Decided
2026-11-29". In cleverly-tmle, read-only: 4f325646d and the other thread's uncommitted step-5
work in the main checkout (`tests/studies/_mediation_static_law.py`, `mediation_static.py`). That
work changed while this review ran (see major 1). I edited nothing there and ran no test suite.
Eric's policy, the label reading `supported` whatever the learners, was checked only for
consistency.

Counts: blocker 0, major 1, minor 2, nit 2.

## Scripts (`rows/X5/scripts/review13/`)

Together they took under 0.01 CPU-h.

- `lemma1_class.py` (`lemma1_class.txt`) refits the q3+L1u arm under the weighted submodel of
  `pop.py`, on the 16 × 20 grid. It uses rev 8.6's Lemma-1 class two ways: with the feature
  E[b c | A = a', Z = z, W] taken at the true nuisances (`truec`), and taken at the cell's
  nuisances (`cellc`). It prints both next to the exact conditional mean. Run it from
  `rows/X5/scripts/plan/` with `POP_STATIC_TILT=weighted F3_MODE=static`.
- `code_lemma1_population.py` (`code_lemma1_population.txt`) runs the same arm in cleverly-tmle's
  population mode (`law.engine(..., population=True)`, `lemma1_blocks`), with `Lemma1Regression`
  and with the pseudo-learner class. It was run against both states of the in-progress code.
- `code_population_limits.py` (`code_population_limits.txt`) spot-checks the moved static limits
  in the same population mode: S g2+b1, g1+b1, g1+q3, q1+b1, and S0 g2+b4, g1+b4.

I also reran `limits86.py` (four S cells), `retention86.py` and the IPSI and plug-in outputs from
the committed `.txt` files, and diffed `limits86_*.txt` against review 12's `limits_*_oracle.txt`
and `ipsi_limits_*_oracle.txt`.

## Review 12 findings against the remediation

| review 12 | checked | result |
| --- | --- | --- |
| Major 1 (limits under the class) | `limits86_S.txt` and `limits86_S0.txt` equal review 12's oracle outputs to three decimals; only signed zeros differ. The code's population mode gives the same six moved cells to three decimals (`code_population_limits.txt`). Each prediction is the new limit over the cell's own/eff from `own8_*.txt`: S g2+b1 −0.437/1.103 = −0.40; g1+b1 (−0.11, +0.11, −0.05); g1+q3 (+0.13, −0.06, +0.13); q1+b1 ite −2.677/1.220 = −2.19; S0 g2+b4 nie 1.220/1.223 = 1.00; g1+b4 (−0.01, +0.18, +0.13). "By at most 0.02" (S) and "at or below 0.08" (S0) hold: the largest are g2+q3 iie at 0.020 and S0 g2+b3 nie at 0.082. Every consistent cell reads 0.000. | Holds. No cell changes kind. |
| Major 1: retention | g2+b1: 1 − Φ((0.429 − 0.396)√1000) = 0.15, and P(discriminated) at R = 2,000 is Φ(√2000 · 0.146 − 2.576) = 1.000. Review 12 said about 0.13 at a rounded 0.39; 0.15 at 0.396 is right. The 0.89 and 0.75 figures recompute from the R = 400 pilot (0.468), but see minor 2. S0 g2+b4 (1.00), IPSI q1+b1 te[2] (−2.166/1.121 = −1.93) and the other must-fail cells stay far above 0.377. | Holds. |
| Major 1: A.2 and step 5 | A.2 defines a correct pseudo-regression's limit as the projection. Step 5 names `learners(..., population=True)` and the `GroupMean` swap control. | Holds, apart from the Lemma-1 arm (major 1 below). |
| Major 2 (IPSI Δs, q2) | In 5.4 and 2.6, the W-only design is (1, Δs(0, W), Δs(1, W), q2(W)) at the true g, pooled with no arm. `limits86.py`'s `"w"` branch fits exactly this. ū and Δv are in the per-arm static span (ū(a, W) = v_a(a, W), Δv(a, W) = u_a(a, W)). Every consistent IPSI cell on S and S0 reads 0.000. The table limits match `limits86_ipsi_*.txt`, except one nit. | Holds. |
| Major 3 (label) | Option (i) is stated in 3.3, 5.3 and 7. A cross-fitted fit reads `supported` whatever its learners, the default Super Learner included. It is validated with correctly specified nuisances and holds under Theorem 3's rate conditions, which the user checks. The study has no default-library arm. The three places agree with each other and with `guide/studies.md`, which makes the default library "one such choice, not a requirement". | Consistent. |
| Minor 1 (`static-2`) | Step 7 and progress.md say the root was never drawn and the fresh pilot keeps it. `PILOT_SEED_ROOT = "static-2"` is still in `mediation_static.py:361`, and `rows/X5/pilots/` holds only `static-1`. | Holds. |
| Minor 2 ("Never game") | 5.1 says the h/r choice postdates the pilots and the declaration says so. It says the spline arm passed more often (0.80 to 0.82 against 0.25 to 0.34; 0.999 against 0.92), so the choice did not make the gate easier. It also says the u/ṽ change is policy-driven, with no pilot drawn. | Holds. |
| Minor 3 (spline-era wording) | 2.3 and 5.3 now read "the static-1 pilot's spline learners". The cost paragraph cites about 0.2 to 0.27 CPU-s (code) and `fit_time.txt`, and the appendix relabels the 0.37. | Holds. |
| Minor 4 (diagnostics sentence) | 5.3 and 7 name only `nuisance_models` (the out-of-fold g, h, q, r and b), say that nothing checks the pseudo-regressions or the rate condition, and call the tools planned. This matches section 6's table (line 1899). | Holds, but the row it names is wrong (minor 1 below). |
| Minor 5 (step-5 list) | The design test, its spline tests and the population mode are listed, with the `TruePseudoRegression` assertion and its swap control. | Holds. |
| Minor 6 (IPSI g gap) | The g pilots used the cubic basis, and the engine pilot is expected between the oracle and cubic readings. | Holds. |
| Nits 1 to 4 | All applied; the p2 row reads "linear u and ṽ … one pseudo-learner slot fits both". | Holds. |
| Code side: limits, S0 b3 plug-in | `plugin86.txt` gives S0 (+3.067, −5.785, +0.011) and S (+2.610, −4.377, −0.113), and the plan reads (+3.07, −5.79, +0.01) and (+2.61, −4.38, −0.11). | Holds. |
| Code side: Lemma-1 class | See major 1. | Does not hold as worded. |
| Code side: `S_<label>__n_8000`, fit-rate label | Stated in step 5 and the appendix. | Holds. |

## Findings

### Major 1. The Lemma-1 class as worded does not give the stated limit

Location: 5.3 Learners ("per (a', z), least squares on 1 and the true E[b(a', z, M, W) c(z) |
A = a', Z = z, W] … Its limit is then the exact (−0.02, +0.03, −0.00)"); the remediation table's
code-side row; A.2, which does not mention the arm; and 8 PR 1 step 5 ("`lemma1_blocks` fitting
its own Z-conditional class").

The pseudo-outcome b·c is built from the fit's own g, q, h and r (`lemma1_blocks`: `view.q`). In
the q3 cell, c carries q3(z | a', W) / q(z | a', W) as a factor in W. "The true" E[b c | …] reads
as the conditional mean at the true nuisances, and that does not span the target. On the grid:

| class for the Lemma-1 u | q3+L1u limit (ide, iie, ite) | source |
| --- | --- | --- |
| exact conditional mean | (−0.021, +0.033, −0.001) | `lemma1_class.txt`, `limits86_S.txt` (whose `"waz"` key is never patched) |
| 1 and E[b c] at the true nuisances | (+0.425, +0.027, +0.573) | `lemma1_class.txt`; the code's first `Lemma1Regression`, `code_lemma1_population.txt` |
| 1 and E[b c] at the cell's limits (q3) | (−0.021, +0.033, −0.001) | `lemma1_class.txt`; the code's current `lemma1_q_version`, `code_lemma1_population.txt` |
| the pseudo-learner class | (+0.243, +0.004, +0.318) | `code_lemma1_population.txt`, as rev 8.6 cites |

So the true-nuisance reading is worse than the class rev 8.6 rejected as "a class error". If the
step-5 code followed the text, the reading's prediction would be off by 0.4 to 0.6 SD. The
difference would also come from the class, not from the Lemma-1 construction, so the M19 contrast
would mean nothing. With the feature at the cell's limits the contrast keeps its meaning. Both u
constructions are then consistent regressions of their own targets, so the reading differs from
the plan's q3 cell only by the construction. It predicts near 0, as 5.3 says, and the exact-law
pin of M19 (4.98e-3) still carries the difference. While this review ran, the other thread's
uncommitted code moved from the first construction to the second. Its pin
(`LIMITS["S"]["q3+L1u"] = (-0.02, 0.03, -0.00)`) then matches.

Fix, before the declaration:

- In 5.3, write the feature as E[b(a', z, M, W) c(z) | A = a', Z = z, W] at the cell's nuisance
  limits: the true g, h, r and b, and the cell's declared q version (q3 in the M19 arm, a fixed
  perturbed oracle). Add one sentence on why it differs from the static class, which is fixed at
  the truth. The arm contrasts two u constructions, so each must be a consistent regression of
  its own target. A class fixed at the truth would add a class error to the contrast.
- Mention the arm's class in A.2.
- In step 5, add a design-test control: with the true-nuisance feature swapped in, the q3+L1u
  limit pin fails (it reads +0.43 and +0.57 against −0.02 and −0.00). Without it, a regression
  back to the true-nuisance feature would pass nothing that checks the class itself.
- Correct the remediation table's code-side row to match.

### Minor 1. The tools pointer names X129, and the docs plan does not lead with the three principles

Location: 5.3 ("X129's learner tools are planned, not built"); 7, the static evidence page ("with
X129's tools planned"); 7, the user-guide mediation page.

The learner-assessment tools are row X130 (`guide/learner-assessment/plan.md`). The decision row lists them as
"the validation tools (X130)". It also says: "Docs and plans lead with the three principles: a
page that describes learners says that the user picks and validates them, and points to the
tools." The user-guide mediation page will describe six learner slots, `pseudo_learner`
included. Section 7 does not say it opens with that framing, and the evidence-page sentence says
only that users check the rate conditions.

Fix: point to X130 in 5.3 and 7. In 7, say that the user-guide mediation page and the static
evidence page state that the user picks and validates the learners, the pseudo-regressions
included, and point to X130's tools, which are planned.

### Minor 2. The g2+b1 pilot figures are spline-era and are not marked as such

Location: 5.1, the R-floor paragraph ("its pilot's one-sided 95% lower bound is 0.39 … 0.89 at the
R = 400 pilot (0.468) and 0.75 predictively over that pilot"); 5.3, the g2+b1 paragraph ("0.75
predictively over its R = 400 pilot").

The tables now say that the pilot column was drawn with the spline pseudo-regressions. These
sentences do not, and they set 0.89 and 0.75 beside 0.15 as if they all described the same
class. The pilot's |mean| of 0.468 sits about 1.4 pilot SE above the new prediction of 0.396.

Fix: add "(drawn with the spline pseudo-regressions)" after the pilot figures in both places, and
say that the prediction under the 5.3 class gives 0.15. The engine pilot decides either way, so
no rule changes.

### Nit 1

5.4, law S table: g1+b1 te[2] reads +0.27, but `limits86_ipsi_S.txt` gives +0.264, so it should
read +0.26. The rev 8.5 value was +0.265. Only the reference limit changes; the kind does not.

### Nit 2

5.1 (calibration bullet), 5.3 (Learners and the label paragraph): cite the decision row as
`guide/decisions.md`, 2026-11-30 (decided 2026-11-29). The row is now headed 2026-11-30.

## What I found no problem with

- The u/ṽ class and the IPSI W-only class add no consistent-cell bias on either law. Every
  consistent static and IPSI cell reads 0.000.
- Section 3.3, 5.3 and 7 state the label consistently, and match `guide/studies.md` and the
  decision row. No support key, learner field or label reads a learner.
- The restored disclosure is accurate to the cited files, and the `static-2` root is unused.
- The cost figures are unchanged, apart from the fit-rate relabel. The Lemma-1 class's one-column
  least squares adds nothing measurable.

## Remediation (rev 8.7)

| finding | decision | section changed | reason |
| --- | --- | --- | --- |
| Major 1 | adopted | 5.3 Learners; A.2; 8 PR 1 step 5; `plan-review-12.md` code-side row | The Lemma-1 feature is now E[b c \| A = a', Z = z, W] at the cell's nuisance limits: the true g, h, r and b, with the declared q version (q3). One sentence says why it differs from the static class: that class is fixed at the truth, while this arm contrasts two u constructions, each of which must be a consistent regression of its own target. Its limit is the exact (−0.02, +0.03, −0.00) (`lemma1_class.txt`). A.2 now names the arm. Step 5 adds the control that the q3+L1u pin fails with the true-nuisance feature (+0.43 and +0.57). |
| Minor 1 | adopted | 5.3; 7 (static evidence page, user-guide mediation page) | The tools are now X130's. The user-guide page opens with the three principles of the 2026-11-30 row: the user picks the six learners, `pseudo_learner` included, owns their validation, and uses X130's planned tools. The evidence page says the same, and the 5.3 sentence follows. |
| Minor 2 | adopted | 5.1 R-floor paragraph; 5.3 g2+b1 paragraph | The pilot figures (0.39, 0.468, 0.89, 0.75) are marked as drawn with the spline pseudo-regressions, and 0.15 is the chance at the prediction under the 5.3 class. The engine pilot decides, and no rule changes. |
| Nit 1 | adopted | 5.4 law S table | g1+b1 te[2] is now +0.26. |
| Nit 2 | adopted | 5.1 calibration bullet; 5.3 Learners and label paragraph | The citation is now `guide/decisions.md`, 2026-11-30 (decided 2026-11-29). |

No new majors were introduced; with these fixes the plan loop closes.
