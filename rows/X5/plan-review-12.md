# X5 plan review 12 (rev 8.5, narrow review of the learner-policy revision)

**Verdict: amend, then run the fresh static pilot.** Rev 8.5 removes every spline arm and every
reading that depended on a study-chosen learner. Its cost arithmetic recomputes exactly. Theorem
3's rationale, S's under-coverage limitation, the conservative reading, the screen, its thresholds
and R = 8,000 all survive.

The new u/ṽ class, per-arm least squares on the law's true pseudo-regressions, does contain the
truth. On the law S grid every consistent static and IPSI cell keeps a limit of 0 under it. But
it changes the large-n limit of every cell where b, or q together with g, is wrong. The plan's
limits and predictions, and the design test's population mode, still assume the exact conditional
mean (major 1). No cell changes kind. Some recorded predictions do change, and one changes sign.

Two more majors. The class is not defined for IPSI's two W-only regressions, Δs and q2 (major 2).
The plan also does not say which label a default-library or adaptive cross-fitted fit gets, which
"X5 claims no adaptive fits" needs (major 3).

None of the three blocks PR 1 step 5. Majors 1 and 3 must be fixed before the declaration, and
major 2 before PR 2.

Plan read: `git diff 7f7bdca8 b2334dc7 -- rows/X5` (rev 8.4 to rev 8.5, branch `x5-plan-rev8.5`).
I read it with `guide/process.md` (narrow repeat review), `guide/studies.md`, the 2026-11-29 row
of `guide/decisions.md` and `guide/x129-assessment.md`. In cleverly-tmle, read-only, I read
c139caff0 and the uncommitted step-5 module `tests/studies/_mediation_static_law.py` in the main
checkout (`TruePseudoRegression`, `true_pseudo_features`, `learners`). That module is another
thread's work in progress, and I did not modify it. Eric's calibration route was not reopened.

Counts: blocker 0, major 3, minor 6, nit 4.

## Scripts (`rows/X5/scripts/review12/`)

Run them from `rows/X5/scripts/plan/` with `/home/user/cleverly-tmle/.venv/bin/python`. Together
they took under 0.01 CPU-h.

- `oracle_limits.py` reruns `final3.py`'s weighted-submodel static population TMLE on the 16 × 20
  grid, with `pop.cm` replaced, for the pseudo-regression keys, by rev 8.5's class. That class is
  per-arm weighted least squares with an intercept on the true u_a'(a, W) and v_a'(a, W), which is
  exactly `true_pseudo_features`. `R12_PSEUDO=exact` reproduces `f8_S_static_w.txt` and
  `f8_S0_static_w.txt` to three decimals. Outputs: `limits_{S,S0}_{exact,oracle}.txt`.
- `oracle_limits_ipsi.py` does the same for the IPSI loop. ū and Δv are per-arm fits on the same
  features. Δs and q2 are pooled W-only fits on 1, the true Δs(0, W) and Δs(1, W), and the true
  q2(W). Outputs: `ipsi_limits_{S,S0}_{exact,oracle}.txt`, and, with `R12_WFEATS=static` (the
  static truths as W-only features), `ipsi_limits_S_wstatic.txt`.
- `retention.py` (`retention.txt`) rescales the affected predictions and recomputes g2+b1's
  chance of staying must fail.
- `fit_time.py` (`fit_time.txt`) is the CPU time of one cross-fitted n = 2000 truth-cell fit under
  the step-5 learners. It ran on an export of c139caff0 with the in-progress law module copied
  over it.

## (a) Policy application

Every spline arm is gone: the h/r spline arm, its 27 readings, its rate and efficiency refits, the
type-I and power claims "with the study's spline h and r", the IPSI spline readings, and the
evidence-page limitation. Every family now uses one correctly specified set. No support row keys a
learner. `mediation_support` (c139caff0, `mediation.py:110`) keys only the functional, the outcome,
cross-fitting and the arm count. What is left over is wording (minor 3) and the label question of
major 3.

## (b) The correctly specified u/ṽ class

The class is well defined for every static block and law:

- S, Sv and S-cont have the features (1, u_1, v_1, u_0, v_0) in each arm.
- S0 has (1, v_1, v_0): no Z, so no u, no q tilt and no r.
- On null-ide, u_1 = u_0 and v_1 = v_0, so the design is rank-deficient. The minimum-norm
  `lstsq` solution still gives unique predictions (nit 3).

Each block's target at the truth is a feature in the arm where the block is evaluated: u at
A = a*, and v_a'(a*, W). The truth cells reproduce the truth blocks to six decimals under the
class.

The remainder argument holds. In 2.4's R, u enters only through (∫b1 p* − u1)(q1 − q), and v
only through (v1 − v)(1 − g*/g1*). The class's fitting error is O_p(n^-1/2), since its features
are fixed, bounded functions. So each product is O_p(1/n), and the features are trivially Donsker.

Wherever a consistent cell needs u or v at its pseudo-outcome's conditional mean, that mean is a
true pseudo-regression. The q-wrong consistent cells have b right, and the g-wrong ones have b
and q right. So no consistent cell loses consistency. The grid confirms it: every consistent
static cell on S and S0, and every consistent IPSI cell, reads 0.000.

Where b is wrong, though, the conditional mean of the pseudo-outcome is not in the span, and the
fit converges to its projection. Major 1 follows. For IPSI, ū(a, W) = v_a(a, W) and
Δv(a, W) = u_a(a, W) are in the span, but Δs and q2 condition on W alone (major 2).

## (c) Costs, pilot cells and the step-5 list

All recomputed:

- Static central: 104,000 + 32,000 + 5,250 + 2,000 + 2,000 + 4,000 + 8,000 + 16,000 = 173,250
  equivalents, or 44.3 CPU-h at 0.92 s.
- Static worst case: + 74,000 + 148,000 + 48,000 = 443,250, or 113.3 CPU-h, against a budget of
  150.
- IPSI central: 215,300 equivalents, 149.5 CPU-h.
- IPSI at R_max: 247,700, 172.0 CPU-h.
- IPSI worst case at R = 8,000: 379,700, 263.7 CPU-h.
- IPSI at the R the budget covers, 19,600: 402,900, 279.8 CPU-h, covering c up to 3.04. At the
  coverage cap of 15,600 the worst case is 394,900 equivalents, 274.2 CPU-h.
- Stage 1: 16,000 fits, 4.1 CPU-h. A follow-up: 12,000 fits, 3.1 CPU-h.
- Engine pilot: 58,000 fits, 14.8 CPU-h. Second cycle: 122,000 fits, 31.2 CPU-h. IPSI engine
  pilot: 47,000 fits, 32.6 CPU-h.
- A default-library law-S truth cell: 395 × 1,000 s, or 109.7 CPU-h, taking the worst case to
  about 223 CPU-h.

The rate stays conservative. The step-5 set measures 0.19 to 0.22 CPU-s on S and 0.09 on S0 on
one thread (`fit_time.txt`). The step-5 file list misses the design test and the population mode
(minor 5).

## (d) What rests on theory

Theorem 3's condition and its h_lim ≠ h term are kept, and so is S's under-coverage limitation,
with its numbers and the u/ṽ caveat. Also kept:

- the conservative reading and its bounds, 1.07 and 0.92;
- both screen stages, the 3.56 SD bound and the refusal regions (0.952, 1.092, 0.9279);
- R = 8,000;
- the IPSI R rule and its cap;
- the n = 8000 reading.

One reason was dropped: the "Never game" disclosure that justified the calibration arm (minor 2).

## Findings

### Major 1. The class changes the limits of the b-wrong cells, and the plan's limits and population mode still use the exact conditional mean

Location: 5.3, the law S and S0 robustness tables, the g2+b1 retention text (5.1, 5.3), "in the
study by S0 g2+b4 (prediction 1.21)" and "largest other limit 0.126". Also 5.4's table, A.2 ("A
correct pseudo-regression is the exact weighted conditional mean"), and PR 1 step 5 ("The design
test recomputes every limit of 5.3"). The in-progress `learners(..., population=True)` still uses
`GroupMean`.

Under rev 8.5's class, a cell with b wrong fits u and v to E[b1-based pseudo-outcome | A, W],
which lies outside the span of the true pseudo-regressions. The fit converges to the projection,
not to the conditional mean that every limit, every own-SD prediction (`ownsd.py`'s 22-column
basis) and the population mode assume. The old spline arm had the same gap in principle, but the
removed text bounded it ("declared limits shift by at most 0.025 efficient SD") only for h and r.
On the grid (`limits_*_oracle.txt` against `limits_*_exact.txt`, in efficient SD):

| cell | rev 8.5 limit (plan) | limit under the class | consequence |
| --- | --- | --- | --- |
| S g2+b1 iie | −0.456 | −0.437 | prediction about −0.39; P(kept must fail at the engine pilot) 0.27 → 0.13 |
| S g1+b1 (ide, iie, ite) | (−0.12, +0.02, −0.14) | (−0.13, +0.14, −0.06) | reading prediction stale; largest other S g+b limit now 0.14, not 0.126 |
| S g1+q3 (ide, iie, ite) | (+0.16, −0.00, +0.20) | (+0.20, −0.09, +0.18) | reading prediction stale |
| S0 g2+b4 nie | +1.48 | +1.22 | prediction about 1.00, not 1.21; still must fail |
| S0 g1+b4 (nde, nie, nte) | (+0.04, −0.57, −0.28) | (−0.01, +0.28, +0.15) | the sign flips; reading prediction −0.37 becomes about +0.18 |
| S0 g2+b3, g1+b2, g1+b3, g2+b2 | ≤ 0.11 | ≤ 0.08 | small |
| IPSI S q1+b1 te[2] | −1.69 | −2.17 | still must fail |
| IPSI S0 g2+b3, g1+b4 te[2] | +0.30, +0.36 (reference) | +0.19, +0.22 | g cells are pilot-predicted |
| every consistent cell, static and IPSI | 0.00 | 0.00 | none |

No kind changes. g2+b1's prediction, about 0.39, still clears 0.377, and S0 g1+b4 stays a reading.
But a reading is read against its recorded prediction (5.6). S0 g1+b4 would show a spurious
departure on nie, and g2+b1's demotion is now about twice as likely as stated.

Fix, before the declaration:

- Make the design test's population mode fit the class itself on the grid: per-arm weighted
  least squares on the true features, with cell masses as weights, as `oracle_limits.py` does.
  Keep `GroupMean` only for the p1/p2 comparisons, if those need it.
- Recompute every limit and prediction of 5.3 and 5.4 under it.
- Restate g2+b1's retention chance, S0 g2+b4's prediction, the "largest other limit" figure and
  the S0 g1+b4 row.
- Say in A.2 that a correct pseudo-regression's limit is the projection onto the true-feature
  span, which equals the conditional mean whenever the cell is consistent.

### Major 2. The class is undefined for IPSI's Δs and q2

Location: 5.4, first paragraph ("ū, Δv, Δs and q2 fitted through the pseudo-learner by the same
construction (per-arm least squares on the law's true pseudo-regressions)"), and 2.6 ("… on fixed
covariates (A, W), W or …").

Δs(a, W) = E[b(a, 1, M, W) − b(a, 0, M, W) | W] and q2(W) = E[u(M, 1, W) − u(M, 0, W) | W]
condition on W only, so their regression has no arm. Fitted per arm, they would target
E[· | A, W], a different function on every law where M depends on A.

Their true values are g-weighted mixtures, such as Σ_a'' g(a'' | W) u_a(a'', W). These do not lie
in the constant-coefficient span of the static truths. `TruePseudoRegression`, reused on a
W-only design, would also treat W1 as the arm.

Getting this wrong makes Δs and q2 a "p" error. That is harmless alone, but it enters through
g+p and q+p. With the static truths as W-only features, IPSI g1+q1 te[2] reads +0.104 against
+0.018 with the correct class (`ipsi_limits_S_wstatic.txt`).

Fix: state that Δs and q2 are pooled least squares, with no arm split, on a W-only design whose
features are 1, the true Δs(0, W), Δs(1, W) and q2(W), computed by the law's quadrature with the
true g. The ū and Δv per-arm fits may use the static features. A design-test assertion checks
that each fitted class reproduces its own truth on the grid. With that class, every consistent
IPSI cell reads 0.000 (`ipsi_limits_*_oracle.txt`).

### Major 3. The label of a default-library or adaptive fit is not stated

Location: 5.3, the paragraph "X5's claim is the interval of [1] Theorem 3 … so the study has no
default-library arm"; 7 (the static evidence page); 3.3 (support labels).

`mediation_support` reads `supported` for any cross-fitted two-arm fit, whatever learners fill
the slots, and that includes an empty-slot fit on the default Super Learner. So the label does
cover adaptive fits, by assumption. The 2026-11-29 decision row asks, "where the claim covers
adaptive fits", for a default-library arm, and lists the default library as one of the library's
own constructions that stay its burden. The plan says only that X5 "does not cover adaptive
nuisance fits". It does not say what a default or adaptive fit's label reads, or why the decision
row's default-library clause does not apply.

Fix: pick one and state it in 5.3, 3.3 and 7.

- (i) Any cross-fitted fit reads `supported`. The label's limit text says that the interval
  assumes Theorem 3's rate conditions, that the study measured only correctly specified
  nuisances, and that no default-library arm was run. The plan gives the reason: the 2026-11-30
  timeline words, that nuisance estimators are not tracked, and the cost of about 110 CPU-h.
  The coordinator confirms this reading of the decision row.
- (ii) A fit that leaves a learner slot to the default library reads `experimental`, with that
  reason, until an arm runs.

(i) matches the policy as Eric last stated it. Either way, the evidence-page sentence follows the
choice.

### Minor 1. The `static-2` seed root was never drawn

Location: 8, PR 1 step 7 ("A pilot drawn with the spline h, r, u and ṽ (the `static-2` seed root)
is not read; the fresh pilot takes a new root"), and progress.md ("The spline-learner (`static-2`)
pilot is not read").

c139caff0 declared `PILOT_SEED_ROOT = "static-2"`, but no pilot ran under it, so the root is still
fresh. Fix: say so, and either keep `static-2` for the fresh pilot (preferred: no code change) or,
if a new root is wanted, name it and add the `PILOT_SEED_ROOT` change to step 5's list.

### Minor 2. The "Never game" disclosure was dropped

Location: 5.1, the bullet on the calibration cell.

Rev 8.4 recorded that the gated arm was chosen after pilots were seen, and why that does not make
the gate easier: the spline arm passed more often on the same readings (0.80 to 0.82 against
0.25 to 0.34; 0.999 against 0.92). Rev 8.5 replaces this with the policy rationale. The policy
answers why, but `guide/studies.md` lists "substituting an oracle" under "Never game", and rev 8.5
now also substitutes an oracle-feature u/ṽ.

Fix: keep one sentence. The correctly specified set is what the learner policy requires; the h/r
choice postdates the pilots and the declaration says so; on the same readings the spline arm
passed more often (cite the two figures); and the u/ṽ change is policy-driven, with no pilot yet
drawn under it.

### Minor 3. Spline-era "study learners" are still unqualified

Location: 2.3 ("On S0, Sv and S-cont (400 draws each, study learners)"); 5.3, the b-cell paragraph
("flagged 21 consistent rows …, study learners", "the same fits, study learners"); 5.3's cost
paragraph ("the correctly specified set is cheaper, 0.37 against 0.49 to 0.55").

In the first two, "study learners" means the static-1 spline h, r, u and ṽ, which now reads as
the 5.3 set. The 0.37 was measured with `hr="correct"`, that is, true-logit h and r with spline
u/ṽ, not the set 5.3 now declares.

Fix: write "the static-1 pilot's spline learners" in the first two, and in the third cite 0.19 to
0.22 CPU-s (S) and 0.09 (S0) from `review12/fit_time.txt`, or relabel the 0.37.

### Minor 4. The evidence-page sentence names checks that mediation does not have

Location: 5.3 and 7 ("a user's learners are judged with the library's learner checks on the
user's data").

For a `MediationResult`, `nuisance_models` covers g, h, q, r and b (section 6), and nothing covers
the pseudo-regressions. The simulated refutations are a family refusal (3.5). X129's planned tools
are not yet built.

Fix: name what exists (out-of-fold fits of g, h, q, r and b). Say that the pseudo-regressions and
the rate condition are not checked by the library, and point to X129's tools as planned.

### Minor 5. The step-5 file list misses the design test and the population mode

Location: 8, PR 1 step 5.

The list names the five study modules, `property_verdicts.py` and `red_cells.py`. The change also
touches `tests/unit/test_mediation_static_design.py`, whose spline-arm tests at c139caff0 are at
560-583 and 864-883 (`S_iie__spline`, `calibration_spline`, `rate_spline`). After major 1 it also
touches `learners(..., population=True)`.

Fix: add both, and say that the design test asserts that `TruePseudoRegression` reproduces the
true u and v on the grid and that a spline or `GroupMean` swap fails it.

### Minor 6. The IPSI g-gap text describes a pseudo-regression class the study no longer fits

Location: 5.4, the paragraph after the S0 table ("With the pilot's in-sample 22-column cubic
pseudo-regressions it reads +0.30 …"), and "may read the g cells higher than the plan's in-sample
pilots".

The study now fits a five-feature parametric class, whose estimation error is closer to the
oracle arm (+0.06) than to the cubic basis. Fix: say that the plan's g-cell pilots used the cubic
basis, and that the engine pilot under 5.3's class is expected between the oracle and cubic
readings. Kinds are still set by the engine pilot.

### Nit 1

5.6, "Law S at n = 8000 is a reading (5.1): they have no colour". Change "they have" to "it has".

### Nit 2

5.1, conservative reading: "about half that with correctly specified h and r" is ambiguous. Say
"an excess of about 0.01 to 0.03".

### Nit 3

5.3 Learners: state the per-law feature sets: (1, u_1, v_1, u_0, v_0); S0 (1, v_1, v_0); and
null-ide's duplicated columns, solved by minimum-norm least squares.

### Nit 4

The in-progress step-5 `learners` maps p2 to `LinearRegression` for both u and ṽ, while 5.3's
table says "linear u, logistic ṽ". Align the table or the code during step 5.

## Remediation (rev 8.6)

| finding | decision | section changed | reason |
| --- | --- | --- | --- |
| Major 1 | adopted | 5.3 S and S0 tables, carrying text, a new moved-cells paragraph; 5.1 floor text; 5.4 S and S0 tables; A.2; 8 PR 1 step 5; appendix | The limits are recomputed by fitting the correctly specified class on the grid (`limits86.py`, `limits86_ipsi.py`, which reproduce review 12's outputs). Static S: g2+b1 iie −0.456 → −0.437, and its prediction −0.41 → −0.40 (own/eff 1.103); its retention at the engine pilot falls from 0.27 to 0.15 (`retention86.txt`), and P(discriminated) is still 1.000. g1+b1 moves to (−0.13, +0.14, −0.06) with prediction (−0.11, +0.11, −0.05); g1+q3 to (+0.20, −0.09, +0.18), prediction (+0.13, −0.06, +0.13); q1+b1 by at most 0.01. The largest other g+b limit is now 0.14. Static S0: g2+b4 nie +1.48 → +1.22, prediction 1.21 → 1.00, and it stays must fail. g1+b4 (+0.04, −0.57, −0.28) → (−0.01, +0.28, +0.15), prediction nie −0.37 → +0.18. IPSI: S q1+b1 te[2] −1.69 → −2.17, prediction −1.50 → −1.93. The reference limits of S g2+b3 (+0.34 → +0.28), g1+q1 (+0.07 → +0.02), S0 g1+b4 (+0.36 → +0.22) and g2+b3 (+0.30 → +0.19) move. Every consistent cell stays 0.00, and no cell changes kind. A.2 now defines a correct pseudo-regression's limit as the projection onto the true-feature span. Step 5 makes `learners(..., population=True)` fit the class on the grid. |
| Major 2 | adopted | 5.4 first paragraph; 2.6 | Δs and q2 are pooled least squares with no arm, on a W-only design (1, true Δs(0, W), Δs(1, W), q2(W)) computed with the true g. ū and Δv use the per-arm static features. A design-test assertion checks that each class reproduces its truth on the grid, and every consistent IPSI cell reads 0.000. |
| Major 3 | adopted, option (i), per the coordinator's ruling | 3.3; 5.3 (label paragraph); 7 | The label is learner-independent: a cross-fitted fit reads `supported` whatever learners fill the slots, the default Super Learner included. The limit text says the interval is validated with correctly specified nuisances and holds under Theorem 3's rate conditions, which users check for their own learners. The claim is conditional on the nuisance rates, not a claim about adaptive learners, so the decision row's default-library clause does not apply. |
| Minor 1 | adopted | 8 PR 1 step 7; progress.md | `static-2` was never drawn. It stays as the fresh pilot's root, so no code change is needed. |
| Minor 2 | adopted | 5.1 calibration-cell bullet | The disclosure is restored: the h/r choice postdates the pilots, the spline arm passed more often (0.80 to 0.82 against 0.25 to 0.34; 0.999 against 0.92), and the u/ṽ change is policy-driven, with no pilot drawn under it yet. |
| Minor 3 | adopted | 2.3; 5.3 b-cell paragraph; 5.3 cost | The spline-era runs now read "the static-1 pilot's spline learners". The cost cites 0.19 to 0.22 CPU-s (S) and 0.09 (S0) from `fit_time.txt`. |
| Minor 4 | adopted | 5.3; 7 | The text names only `nuisance_models` (out-of-fold g, h, q, r and b). It says that nothing checks the pseudo-regressions or the rate condition, and that X129's tools are planned. |
| Minor 5 | adopted | 8 PR 1 step 5 | Added `test_mediation_static_design.py` (spline-arm tests at 560-583 and 864-883 go) and the population mode, with the assertion that `TruePseudoRegression` reproduces the true u and v on the grid and that a spline or `GroupMean` swap fails it. |
| Minor 6 | adopted | 5.4 g-gap paragraph | The plan's g pilots used the cubic basis. The engine pilot under the five-feature class is expected between the oracle and cubic readings, and kinds are still set by the engine pilot. |
| Nit 1 | adopted | 5.6 | "it has no colour". |
| Nit 2 | adopted | 5.1 conservative reading | "an excess of about 0.01 to 0.03". |
| Nit 3 | adopted | 5.3 Learners | The feature sets are stated: (1, u_1, v_1, u_0, v_0) with Z, (1, v_1, v_0) on S0, and minimum-norm least squares on null-ide. |
| Nit 4 | adopted (the table follows the code) | 5.3 p2 row; step 5 | One pseudo-learner slot fits both u and ṽ, so p2 is linear for both. p2 cells are consistent or removed by the tilt, so their limits stay 0.00. |

### Code-side input (cleverly-tmle 4f325646d)

| item | decision | section changed | reason |
| --- | --- | --- | --- |
| Recomputed limits | adopted, they match | 5.3 moved-cells paragraph and tables; `targeting_necessity` | S g2+b1, g1+b1, g1+q3, q1+b1 and S0 g2+b4, g1+b4 agree with `limits86_*.txt` to three decimals. The S0 b3 plug-in (3.067, −5.785, 0.011) matches `plugin86.txt`, so the plan now reads (+3.07, −5.79, +0.01). S is unchanged at (+2.61, −4.38, −0.11). |
| Lemma-1 arm | its own correctly specified class (corrected in rev 8.7, review 13 major 1) | 5.3 Learners; A.2; 8 PR 1 step 5 | Per (a', z), least squares on 1 and E[b(a', z, M, W) c(z) \| A = a', Z = z, W] at the cell's nuisance limits: the true g, h, r and b, with the cell's declared q (q3). The limit stays at the exact (−0.02, +0.03, −0.00). With the feature at the true nuisances it would read (+0.43, +0.03, +0.57), and with the pseudo-learner's class (+0.24, +0.00, +0.32); both are class errors in an arm that exists to contrast u constructions (M19). A design-test control checks that swapping in the true-nuisance feature fails the pin. |
| `static-2` root | kept | 8 PR 1 step 7 | Already stated: never drawn, used by the fresh pilot. |
| Reading suffix | adopted | 8 PR 1 step 5 | The rows are `S_<label>__n_8000`. |
| Fit-rate figure | relabelled | 5.3 cost; appendix | The 0.37 CPU-s was true-logit h/r with spline u/ṽ. The 5.3 set runs at about 0.2 to 0.27 CPU-s on S and 0.1 on S0. |
