# F4 implementation review (multi-arm missing-outcome DR-TMLE)

Reviewer: implementation reviewer, 2026-10-02. Branch `agent/beta-f4`, commits a90c4e9c (code +
tests), 09ef2878 (docs), afb18154 (study declaration), reviewed as `git diff origin/main...HEAD`.
The worktree was not edited. All probes are scripts in `C:/Users/erics/f4-review-scratch/`, run
with the worktree venv (`cleverly.__file__` asserted under the worktree). Probe seeds are outside
the study's seed stream, so no study verdict was seen.

Severity: blocker / major / minor / info.

## Verdict

The code is correct and the K = 2 route is untouched. No blocker. One gating item (finding 8) must
land before compute is spent. Five minor fixes. The study design is powered in every cell I
could measure (finding 6).

Tests run: `test_drtmle_missing_multi_arm.py`, `test_drtmle_missing.py`,
`test_refusals_before_the_nuisance_fit.py`: 191 passed (-n 4, 25 s). Capability sweep, assessment
contract and summary tests, `-k drtmle`: 51 passed.

---

### 1. Armwise tilt, influence curve and joint covariance are correct. (info)

- `_solve_missing_treatment_mechanism` / `_missing_treatment_score` (targeting.py) send K >= 3 to
  `solve_armwise_bounded_mechanism` / `armwise_mechanism_score`. Each column `g_a` gets one
  logistic tilt with response `1(A=a)` and covariate `+e_a/g_a` (bounded `g`, via
  `Propensity.truncate` column clip). The loop and the closing re-evaluation take the same route.
  That is Step 3 of the paper per indicator, and R `drtmle`'s one-vs-rest loop.
- `missing_outcome_correction_parts` K branch: `(n, K)` input with a shape check, columns bounded
  separately, `clipped` reduced with `any(axis=1)`. `D_A`, `D_Delta`, `D_Y` formulas are the
  unchanged per-arm loop. W8 checks them against an independent numpy computation.
- No parameter is shared across arms: outcome extra block is per arm, observation tilt per arm,
  reductions per arm, treatment tilt per arm. W9 (independent one-indicator Steps 1-5) agrees to
  3e-9 in psi and 2.3e-6 in the curve under live drift with all tilts nonzero. That is strong
  evidence that the stack is the stack of per-arm estimators.
- Covariance: W10 checks `cov = centred'centred/(n(n-1))` and that the ATE SE reads the
  off-diagonal (zeroing it moves the SE > 1%). Band covers all nine names; rr/or on the log scale.
- Readers at K = 3 (probe `probe_readers.py`): `summary()`, `diagnostics.corrections()` (9 rows,
  contract "theorem"), `assess()`, `to_frame()` with simultaneous columns, save/load (W11) all work.

### 2. The K = 2 path is untouched. (info)

Every edited function branches on `len(arms) == 2` first and keeps the original expression inside
(`targeted_g`, covariate, solver, score, correction parts; `clipped` is the same boolean). The
`_known_treatment_probabilities` K = 2 path changes only the branch that raises. The literal pin
(`rel=1e-12`, float.hex of mar-drtmle replicate 0) plus the structural pin (targeted mechanism is
`(n,)`) would catch a route change; the local exact replay was recorded `==` in F4-progress.md.

### 3. The W6 rationale is half right. Fix the docstring. (minor)

Claim: a sign flip of the solver covariate is undetectable at K >= 3. Probe `probe_sign.py`
negates column 1 of the K = 3 solver covariate on the live fit:

- every estimate and every influence curve is **bit-identical** (max gap 0.0). So the claim that
  the mutation is result-neutral is verified, and testing the curve sign instead (W6 as built,
  caught by the W9 reference with gap > 1e-2 on the mutated arm) is the right witness;
- but `correction_check` **does** flag it: one identity failure, arm 1, `D*_A` (stored score is
  the negated residual; identity tolerance is 1e-12).

The W6 docstring says "Nor can a sign mutation of the solver's covariate at K >= 3" be seen by the
correction check. That is false as written. Required fix: reword to "a sign flip of the solver's
covariate is result-neutral (one tilt solves the same equation with -h); the identity check sees
it only through the unsolved residual, so the sign that matters is the curve's". Same wording fix
in F4-progress.md's deviation note. No new test needed.

### 4. No K >= 3 test has a binding treatment bound. (minor)

CLAUDE.md asks for a nonzero witness for any guard that can vanish. Every K = 3 fit in the suite
has a non-binding `g` bound (exact law min `g` = 1/8; live fit margin 0.18; W8 bounds 1e-6). So the
K >= 3 bounding code (column clip of `g`, and the `g_bounds` clip of `gamma_a` in `D_Y`) is
unwitnessed. Probe `probe_bounds.py`:

- unmutated live fit with `g_bounds=(0.30, 0.99)`: the bound binds on 56% of rows of the initial
  `g`; corrections and score checks **pass** (behavior is correct);
- mutation "curve ignores `g_bounds` at K >= 3" (wrap `missing_outcome_correction_parts` with
  `g_bounds=(1e-12, 1-1e-12)` when the mechanism is 2-D): 2 identity failures at the binding
  bound; at the suite's non-binding bounds it is invisible.

Required fix: add one live K = 3 fit at `g_bounds=(0.30, 0.99)` asserting the initial clip share
> 0, `corrections().passed` and `score_equations().passed`, plus this mutation as a control.

### 5. Some existing refusals are not pinned at K = 3. (minor)

Plan DoD row: "every existing missing-outcome DR-TMLE refusal test is parametrized over two and
three arms". Not parametrized: `test_an_unguarded_cross_fitted_missing_outcome_fit_is_refused`,
`test_cross_fitted_missing_outcomes_refuse_before_a_fold_draw`,
`test_bootstrapping_known_probabilities_is_refused_without_a_guard`, and the missing-treatment
`DataError` test. (Simulated confounding is pinned at K = 3 by the sweep kind
`drtmle+missing+multi_arm`, whose row set omits it.) Required fix: add `@ARMS` to these four.

### 6. Study design: measured at n = 2,000 on off-stream seeds, every cell is powered. (info)

Probes `probe_bothwrong.py` (80 reps) and `probe_drift2.py` (240 reps), seeds 7.7e6+/8.8e6+:

| configuration | ate_low bias | ate_mid bias | emp SD | mean SE / emp SD | 0.25 SD margin |
| --- | ---: | ---: | ---: | ---: | ---: |
| both correct (240) | +0.0013 | -0.0017 | 0.036-0.038 | 1.00 / 1.01 | 0.0090-0.0095 |
| outcome drift (240) | +0.0015 | -0.0021 | 0.037-0.038 | 1.00 | 0.0093-0.0095 |
| observation drift (240) | +0.0011 | -0.0020 | 0.036-0.038 | 0.98-1.01 | 0.0089-0.0094 |
| both wrong (80) | +0.0193 | -0.0212 | 0.035 | 1.08-1.09 | 0.0087 |

- Positive drift cells: |bias| about 0.002 against a margin of about 0.009 and a 99% MC
  half-width of about 0.003 at R = 800. They pass with margin. (An 80-rep pilot showed +0.0055,
  which was noise; 240 reps settle it.)
- Both-wrong control: at R = 800, the bias CI lower ends are about 0.016 and 0.018. They clear
  both the shared margin (0.0087) and the floors (0.008, 0.013). The control is powered.
- Calibration: SE ratio about 1.00 at both-correct, inside (0.93, 1.07).
- Correction necessity (48 reps, outcome drift): the initial max-score has mean 0.0118 and min
  0.00117, against a floor of 1e-3. The closed score is at most 3.2e-10. Powered.
- Every fit exits at the 100-round cap (`exit_reason="cap"`, 48/48), as the binary path does. The
  final dual check passes. The cost matches the declared about 10 CPU-h.
- Seeds 20261010/20261011 occur nowhere else in the repo. Property seeds come from
  `stream_seed(STUDY, "property_sample", family, cell, r)` and are distinct per family and cell.
- The red-cell policy is committed in the record docstring with `publication_policy="reporting"`.
- R runner (`plans/_f4_run_study.R`, sha256 89c81c4f…, ASCII, LF): it matches the binary runner's
  settings (`glm_Qr="gn"`, `glm_gr="Qn"`, `Qsteps=2`, `cvFolds=1`, `tolIC=1e-8`, `tolg=0.01`),
  with `a_0 = 0:2` and joint `gn_k = g_k pi_k`. The labels are in code order `high, low, mid`, so
  the reference is right. The smoke run already ran it at three arms.

### 7. The ate_low both-wrong floor does not bind, and it came from N = 100k, not n = 2,000. (minor)

The floor 0.008 for `l3_ate_low` sits below the shared `bias_discriminated` margin (0.25 SD,
about 0.0088 at n = 2,000). For that contrast the shared rule is the binding gate, and the floor
adds nothing. Plan 3.4 asked for half the both-wrong bias measured **in the smoke run**. The floors
come from a rounded-L3 large-N limit instead (+0.0166 / -0.0260). At n = 2,000 the bias is
+0.0193 / -0.0212 (finding 6). Required fix, before the run: in the declaration, state the
binding gate for each contrast and record an n = 2,000 both-wrong measurement on off-stream seeds
(these numbers, or a re-measure). Keep the floors as declared. Do not raise them.

### 8. The declaration is incomplete. Gate the run on it. (major, already planned)

These items are still missing: the `simultaneous_coverage` cells (`arms__simultaneous_band`,
`arms__pointwise_joint_control`) and their switch of the calibration fits to
`simultaneous=True`; RM36's design numbers (p0 = 0.822, the oracle band critical value, the
control power); the `registry.py` entry; `tests/studies/evidence/simultaneous.py` in the module
list; and the R runner in the tree. In the meantime two committed texts claim more than the
branch backs:

- the `evidence.md` row says the study checks "the simultaneous band at three arms";
- the record docstring says "Declared before any verdict".

Required: land all of these in one declaration commit before any full or property run. Then run
`tests/unit/test_study_provenance.py`. The completeness check cannot see the record until it is
registered. Then run `test_canonical_runner_parity`, which is expected to stay red until the
manifest exists.

### 9. The study measures only the known-probability route. (minor)

The primary and property fits pass the W-stratified `G` as known probabilities (the binary study
does the same). `randomized=True` with an estimated categorical `g` at K >= 3 is the default user
path. Only unit tests cover it: W9, W11 and the study-route test. Required: one line under Limits
on the new method-evidence page, and in the `evidence.md` "cannot see" column of the study row.

### 10. The K >= 3 working state is labelled `simplex=True`. (info)

`_propensity_from` builds the off-simplex armwise state with the default `simplex=True`. No reader
acts on the flag above two arms (`__post_init__` and `truncate` both branch on two arms), so the
label is harmless and the floats do not change. Optional: pass `simplex=False` when
`len(arms) > 2`, so that the flag matches the comment that this PR added.

### 11. Docs: accurate, with layout nits. (minor)

The claims check against the code: the two-route table, the no-shared-parameter table, the
`(n,)` refusal, W-dependent known probabilities, and the composite-comparator boundary with
`R/fluctuate.R#L98` and `R/estimate.R#L1117-L1126`. Fix these:

- The edits leave lines unwrapped past 100 columns in `theorem.md` (the line ending
  "...not an intervention. `correction_check` reports `D_A`, `D_Delta`" and the "randomized
  treatment at any number of arms" paragraph) and in `scope-and-refusals.md` ("A source could
  close one entry ... Each would be answered by a different estimand, with its own"). Rewrap them.
- `theorem.md` "evidence" row: once finding 8 lands, name the study page by link.
- After the X18 merge, re-check the `scope-and-refusals.md` row this branch deletes and adds,
  because X18 relabels it.

### 12. Mutation controls are real witnesses. (info)

W5 (rolled covariate), W5b (response swap, seen as unsolved `D*_A` rows), and both W7 variants
fail on the live fit. The "exact frame cannot fail them" deviation is sound: at the oracle `g`,
every W-measurable covariate solves the treatment equation. The extra mutations I ran:

| mutation | result |
| --- | --- |
| renormalize the K >= 3 working state in `_propensity_from` | caught: 6 identity failures, score check fails |
| ignore `g_bounds` in the K >= 3 curve | caught only at a binding bound (finding 4) |
| unbounded `g` in the K >= 3 solver covariate | moves the first round only; the final state is bounded and the fit stays valid. Not a defect class |

## Required before merge (summary)

1. Finding 8: complete the declaration in one commit before any run.
2. Finding 4: add the binding-bound K = 3 witness and its mutation control.
3. Finding 5: add `@ARMS` to the four refusal tests.
4. Finding 3: correct the W6 docstring.
5. Finding 7: state the binding gate and record the n = 2,000 both-wrong measurement in the declaration.
6. Finding 9: add the Limits sentence. Finding 11: rewrap the lines.
