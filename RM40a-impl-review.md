# RM40a implementation review

Reviewer: implementation review, 2026-10-11, high effort. Branch `claude/project-thread-b90xjy`
at `2c933ff` (PR #278): `agent/beta-rm40a` (`0c95386c`) with `origin/main` (`f1840ad`) merged in.
Diff reviewed: `git diff origin/main...HEAD` (commits afd31525, 4da8ce36, f5788574, 0c95386c).
Nothing in either repository was edited. Probes ran in the scratchpad only.

## Verdict

**No blocking finding. Nine should-fix items, nineteen nits.** The mathematics of the new theorem
section checks out line by line (identities, projection, H1 conditions, Anderson's inequality,
cross-fit score averaging). Every cited probe number matches `drdr_summary.log` and
`lra_summary.log`. The two new fast modules witness what they claim, and an in-process mutation
probe (no file edits) reproduced the claimed failures. The refusal lift is clean. The main
problems are one wrong sufficient condition in the central table, summaries that omit the
mechanism-wrong branch, one broken Markdown list, and a thin float tolerance.

## What I verified

| check | how | result |
| --- | --- | --- |
| `R_{3,n}` identity, tower step, `A = 1` conditioning | by hand | correct. `P(W ∈ · \| A=1, g_n, g_0) = P(W ∈ · \| g_n, g_0)` because `g_0` is measurable in the conditioning set |
| `R̃_5` printed with `(Q̄_0 − Q̄_n)`, and the equal-`P_0` remark | by hand | correct: the braces are `A` times a function of `W` |
| Appendix B step `P_0{(Q̄_n − Q̄_0)(g − g_0)/g} = −P_0{g_{2,0n,r}(Q̄_n − Q̄_0)}` | by hand | sign correct |
| `h`, `E[h \| Q̄_0] = 0`, and `h ≡ 0 ⇔ 1/ḡ − 1/g_0` a function of `Q̄_0` | by hand, and on the 4-cell mirror law | correct. `P_0[h·(−k)] = 0.208333` reproduces the test's pin |
| projection: `R_3 ≈ −c'I⁻¹P_nS`, `Cov(D*,S)`, `Cov(D_A,S)`, `Cov(D#,S) = c`, variance `Var(D#) − c'I⁻¹c`, arm-0 sign flip, ATE residual | by hand | correct |
| cross-fit `(1/V)Σ_v P_{n,−v}S = P_nS`; Anderson's inequality for the band | by hand | correct (equal fold sizes) |
| numbers cited in `theorem.md`, `index.md`, notebook | against both summary logs | all match: 1.136–1.149, coverage 0.969–0.984, projected 0.977–0.983, cf 1.231/1.047, slow-`g` −0.66/−0.84/−1.22 and 0.928/0.918/0.867, mirror −0.88/−1.13/−1.34 and 0.845/0.752/0.680, `lra` `ey[1]` −0.24/−0.60/−0.98, SE ratio 0.88–1.10, 0.850 |
| `pool_se_ratio.py` | ran it | 1.1441 ± 0.0148, lower 90% 1.1251, as the PR body states |
| paper-law H1 for the registered `drtmle` and `drtmle_stratified` learners | read `canonical_drtmle.py`, `canonical_stratified_drtmle.py`, `stratified_alternating_law.py` | main-effects GLMs, symmetric under `(W1,W2)→(−W1,1−W2)` at fixed `V`; the argument holds per stratum |
| two new modules | `pytest` (45 passed) | green |
| mutation, in process | monkeypatched `reduced_correction_parts` (flip `d_g`, flip `d_q`), scratchpad `mut_probe.py` | flip `d_g`: (i) and (iv) fail at every estimand and step (relative error 0.18–0.27). Flip `d_q`: the mirror pin fails (0.1917 vs 0.2083) and mirror H1 fails (1e-4, 1e-3) |
| control leftovers vs `ZERO = 1e-13` | scratchpad `zero_probe.py` | all between 0 and 9e-17 |
| refusal lift | grep for the constant, the message and "bootstrap reason" over src/docs/tests; ran `-k bootstrapping` (4 passed) | nothing dangling |
| documentation prose, links, API tests | `pytest -n 2` (2,163 passed) | green |
| result-determining change | grep committed artifacts and notebooks for the old runtime text; `drtmle_properties.py` comment only; no study can have used the refused composition | none. PR claim confirmed |
| merge with main | files touched by both the merge and the PR | only `docs/roadmap.md`; RM39 status text and RM40 insertion are consistent |
| CI at `2c933ff` | `gh api` check-runs | docs, lint, typecheck, package, minimal-install green; tests 3.11/3.12/3.13 still running at review time |

## Should-fix

**S1. The "negligible bias" row is not a sufficient condition for `o_P(n^(−1/2))`.**
`docs/technical-reference/dr-tmle/theorem.md:506-511`. The table is headed "When the term is
`o_P(n^(−1/2))`". Its last row says the term is negligible when the bias of `g_n` along `F/g_0`
is `o(n^(−1/2))`. The page's own text contradicts this. Line 483 says the stochastic part of
`g_n − g_0` "changes the variance". The projection section shows a zero-bias parametric `g_n`
with `R_{3,n} ≈ −c'I⁻¹P_nS = O_P(n^(−1/2))`, not `o_P`. Negligible bias removes the first-order
*bias* only. Fix: take the row out of this table, or retitle the table "When the term adds no
first-order bias" and add one sentence. H1, H2 and both-consistent make the term `o_P`. Negligible
bias leaves an `O_P(n^(−1/2))` stochastic part. Its effect on the interval is derived only for a
parametric index (conservative). The `nuisance-conditions.md:32-35` bullet frames it as necessary
("must"), which is correct; keep it.

**S2. The summaries omit the mechanism-wrong branch and the product rates.**
`theorem.md:596-604` (the release claim), `index.md:28-33`, `index.md:85`,
`estimators/drtmle.py:97-102` and `:291-294`, and `dr-tmle.ipynb` cell 0 each say "valid for a
known mechanism, conservative for a correctly specified parametric mechanism, not established for
a data-adaptive learner". Every clause is about the mechanism as the consistent nuisance. The case
table's row "`g` wrong, `Q̄` a correctly specified parametric model: not established" appears in
none of them. A reader with a correct parametric outcome GLM and a doubtful `g` reads "not
data-adaptive", so "not excluded". Add one clause: "With the mechanism wrong, the interval is not
established, even for a correctly specified parametric outcome regression." The same sites, and
`theorem.md:546-547` and `roadmap.md:135-136`, say "valid when both nuisances are
consistent". Theorem 1 needs the product rates (the case table's first row says so). Add "at the
product rates".

**S3. A paragraph split broke the Díaz and van der Laan list item.** `docs/references.md:2023`.
"Lemma 2" sits at column 0 after a blank line, so the bullet ends there. "Lemma 2 bounds …" and the
following "The package applies Theorem 2 …" paragraph render outside the list. The docs build does
not warn. Fix: indent "Lemma 2" by two spaces (or join it to the line below). No other split site
has this defect; I checked every added doc line that starts at column 0.

**S4. Identity (i) has a 3x float margin at `rtol=1e-12`, `atol=0`.**
`tests/unit/test_conditioning_remainder_drtmle.py:230`. On this Linux machine the relative error
is 3.4e-13 at `ey0`, `t = 1e-3` (1.2e-14 to 1.3e-13 elsewhere). The leftover is about 1.35e-4 and
comes from `psi − truth + mean(IC)` with `psi` near 0.4, so the absolute rounding error is
about 5e-17. A different numpy summation order can double it. The brief warns about CI ULP
differences. The mutation moves the quantity by 0.18–0.27 relative, so `rtol=1e-10` loses no
power. Fix: `rtol=1e-10` (or `atol=1e-15`). The plan's "relative error ≤ 3e-16" is not what runs.

**S5. "The interval is then conservative" attaches to the wrong cases.**
`docs/technical-reference/dr-tmle/diagnostics.md:74-77`. The split turns the plan's parenthesis
into a sentence. It now says the interval is conservative where both rate conditions hold and
where the mechanism is known, which is false (valid there). Fix: "Where the treatment mechanism is
a correctly specified parametric model and the outcome regression is wrong, the interval is
conservative."

**S6. One one-wrong validity claim was missed.** `tests/studies/evidence/descriptions.py:786`:
`"corrected_mar_inference": "randomized missing-outcome DR-TMLE retains valid inference when
either the outcome regression or observation mechanism is correct"`. The three missing-data
families reuse it. `claim()` feeds only the completeness check in `test_method_evidence.py:2109`,
so it renders nowhere, but plan 1.2 corrects test prose and this is the same claim. Fix: "…keeps
bias and coverage within the margins when one nuisance is wrong and the other is the exact law
table". Result-neutral (Python module hashes are not gated; no artifact holds the string).

**S7. The lifted refusal is a behavior change outside the plan, and the PR body does not list it
as a deviation.** Plan section 0 says "No code behavior changes" for RM40a. The PR body has a
section on the lift but omits it from "Deviations from the plan". The lift itself is sound. The
X15 reason was generic. The estimated-`g_A` route was already admitted under the same remainder,
and decision Q2 keeps the analytic interval on every route. No constant, call site, taxonomy
clause or doc sentence is left (grep over src, docs, tests). The admission test checks
`n_failed == 0` (the `_FailIfFit` witness; `run_bootstrap` keeps a failed replicate), the route
and the declared mechanism. Fix: add a deviations row, and get the orchestrator's sign-off,
because it reverses an X15 decision.

**S8. "Law L" is undefined where it is cited.** `theorem.md:514-515` says "a constant `ḡ` on law
L below". No law L appears below or anywhere on the page. `roadmap.md:144` part (e) also uses the
name. Fix: one line defining law L (`W1, W2 ~ N(0,1)`, `g_0 = expit(0.6W1 + 0.3W2)`,
`Q̄_0 = expit(−0.2 + 0.5A − W1 + 2W2)`), or point to the test module's docstring.

**S9. The missing-outcome parametric row claims more than the evidence.** `theorem.md:219`: "a
correctly specified parametric model | the projection argument … applies". The page derives the
projection only for complete outcomes with a logistic `g`. The committed `lra_summary.log` `piglm`
row is the only measurement of this case. It shows no conservative excess (SE ratio 0.93–1.03)
and an `ey[0]` bias of −0.26 SD (3.1 MC SE) that its term proxy (−0.02) does not explain. Plan 5.11
makes this a defect suspect for RM40b. Fix: "The projection argument suggests a conservative
interval. The probe's GLM cell (n = 4,000, R = 150) showed no excess and an unexplained arm-0
bias. RM40 re-checks it."

## Nits

| id | site | finding | fix |
| --- | --- | --- | --- |
| N1 | `theorem.md:517` | "`g_n = φ(g_0)` with `φ` not the identity is the one-wrong case where the DR-TMLE interval holds". With a fixed `φ ≠ id`, `g` is inconsistent too, so the case is both-wrong. The plan (T4) means `φ_n → id` | write `g_n = φ_n(g_0)`, `φ_n` tending to the identity (also in the H2 row, `:509`) |
| N2 | `theorem.md:527-528` | `R_{3,n} ≡ 0` holds at `g_n = g_0`. The targeted `g*` moves along `Q_r/g_0`, so the term is a product (second order), not identically zero. Row 528 says "zero" for H1 and H2, where only the first-order part is zero | "second order (its first-order part is zero)" |
| N3 | `theorem.md:513-514` | "A limit `ḡ` that is constant on the level sets of `Q̄_0` does not meet it". On the paper law it does | "need not meet it" |
| N4 | `theorem.md:105` | "This is the case where …" implies uniqueness; H1 and level-set-keeping cases also qualify | "a case" |
| N5 | `theorem.md:226-228` | "The `ate` bias cancelled … A known `g_A` alone is therefore not enough" is a non sequitur. The arm-mean bias is the reason | move "A known `g_A` alone is not enough" after the `ey[1]` sentence; drop "therefore" |
| N6 | `theorem.md:483` | "Only the bias of the error moves the estimate". The stochastic part moves it too, with mean zero | "Only the bias of the error moves the centre of the estimate" |
| N7 | `estimators/drtmle.py:417` | the inserted sentence makes "Without either" refer to "an estimated treatment mechanism, and `n_bootstrap=`" | "Without `randomized=True` or a declaration, …" |
| N8 | `methods.py:882` | `guard`: "named by the nuisance they target". Given the crossing (`"Q"` adds equation (9), which fluctuates `g`), "target" reads either way | "named by the nuisance whose misspecification each one corrects: `"Q"` adds equation (9), `"g"` adds equation (10)" |
| N9 | `tests/unit/test_remainder_drtmle.py:427` | cites "Benkeser et al. 2017, Appendix C". RM40 read Appendices A and B, §3.2 and §6 of the 2017 article. `references.md` records appendix C for the 2016 working paper (pp. 21–22, read by RM19) | cite `theorem.md`'s "Appendix C" section or the working paper |
| N10 | `tests/studies/drtmle_properties.py:33-36` | the inserted H1 sentences separate "Those have the same appearance …" from its antecedent | move the H1 sentences after "opposite meanings." |
| N11 | `method-evidence/stratified-dr-tmle.md:187-189` | "`test_drtmle_h1_symmetry.py` pins the symmetry". The test pins the unstratified paper law only | "pins it for the unstratified law; the argument is the same per stratum" |
| N12 | `validation/score.py:453-455` | "Theorem 1 makes it valid" (it = the curve) and "it holds" are loose | "Theorem 1 makes its interval valid under its conditions. With one wrong nuisance the interval holds only in …" (update the two pins) |
| N13 | `index.md:11`; `theorem.md:71`; `diagnostics.md:81` | the heading says "in one paragraph" over three paragraphs. `R_{Q,n}`, `R_{g,n}` are still called "second-order terms", which the new section shows they need not be | rename the heading; "the appendix remainder terms" |
| N14 | `index.md:151` | "(Appendix C)" is unlinked and ambiguous between the paper and `theorem.md` | link `theorem.md#appendix-c-a-correction-that-is-not-needed-costs-nothing` |
| N15 | `reviews/rm40/lra_mar_sim.py:19` | the docstring still says "`cleverly.__file__` is asserted"; the edit removed the assertion (the header discloses it) | none needed beyond the header, or add "(removed in the committed copy)" |
| N16 | `validation-programme.md:28` | "where one nuisance is badly estimated". The same page now says `g-drift` is both-wrong in the limit | "in the drift cells" |
| N17 | `references.md:1946-1949` | the WP 356 entry gains "Read first-hand by the RM19 review", which the plan did not ask for (only "RM40 did not read this version"), and an unwrapped 160-character line | keep the attribution only if git history confirms it; rewrap |
| N18 | `method-evidence/multi-arm-dr-tmle.md:161` | "The law is not H1" cites no test or derivation (the audit says so; no file in the repo does) | cite the audit's reason in one clause, or "is not H1 by construction (…)" |
| N19 | `tests/unit/test_drtmle_missing.py:670` | the admission test checks the point fit's route, not each replicate's | optional: assert the replicate count equals `n_bootstrap` |

## Item-by-item answers

1. **Mathematics.** Correct apart from S1, S9, N1–N3, N6. The case table and routes table agree
   with plan 2.3 and the audit. Release-claim wording needs S2.
2. **Fast tests.** Nonzero witness: `|leftover/t|` 0.188–0.191 (arm 1), 0.134–0.135 (arm 0), from
   the library path (`counterfactual_means` with `reduced_corrections(guard=("Q",))`). The closed
   forms are computed from the law; identity (i) is the algebraic statement
   `R_2 − P_0 D_A = P_0[F(g_0 − ĝ)/ĝ]`, so it tests the library's `D_A` sign and denominator, and
   pin (ii) (numbers from the plan's independent numpy run) guards the shared `_conditional`
   helper. Flipped `d_g` fails (i) and (iv); flipped `d_q` fails the mirror pin. Controls are
   non-trivial cancellations (both `R_2` and `P_0 D_A` first order), measured at about 1e-17. The
   H1 module's paper-law zero tests could pass vacuously if level sets degenerated to singletons;
   `test_a_covariate_coefficient_would_break_h1` is the control that rules that out. No `.hex()`
   pins. Tolerance: S4.
3. **Refusal lift.** Justified and complete (S7 for process only).
4. **Claim sites.** All plan 1.1–1.3 sites changed. Missed: S6. Plan-exempt sites
   (`omitted_variable.py:190`, `validation/nuisance.py:11`, name uses of "doubly-robust inference")
   are acceptable.
5. **Roadmap.** RM40 row at 0.2, tier a, parts (a)–(f) delivered, (g) half, (h) and (i) open for
   RM40b; F5 wording and step 4 updated. The status column follows the RM39 precedent. Part (c)
   "the pages of results that inherit a DR-TMLE interval state the limit" is met by the theorem
   routes table; the consumer pages carry no claim to correct (PR body table). Anchors resolve
   (docs build green).
6. **Result-determining.** None. Merge with main is consistent.
7. **Docstrings, STE, references, probes.** numpydoc forms in touched source are valid (docs build
   and `test_documentation_api.py` green). No em dash or `--` in added doc text; prose tests green.
   Probe headers record command, seeds, top-ups, threads and edits; no machine-local paths. The
   `drdr_sim.py` `limits` usage line is new relative to the copy that ran, and the header says the
   usage text changed.

## Probes (scratchpad, not committed)

- `mut_probe.py`: monkeypatches `cleverly.inference.influence.reduced_correction_parts` in
  process; no file is modified.
- `zero_probe.py`: control leftovers against `ZERO`.
