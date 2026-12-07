# X143 part 1 plan review 2

Plan: `rows/X143/plan.md` at plans commit `4308c26e` (rev 2). Previous review:
`rows/X143/plan-review-1.md` at plans commit `a6114b13`. Reviewed 2026-12-07.
Scope: a narrow repeat review. I checked the rev 1 to rev 2 diff against review 1's findings and
its remediation table. I did not re-review the unchanged parts of the plan. Code read: cleverly-tmle
`claude/project-thread-1qxgmk` at `fa73ef9a` against baseline `4e57880a`. Checks: scratch scripts,
venv Python, one thread each.

## Verdict: REVISE

The revision is narrow. Findings 3 to 6, 8 to 10 and 12 to 13 of review 1 are fixed correctly:

- The row-generation tolerance, batch, worst case and work guards are now stated. The work guards
  at 15% and 40% match the measured 1,847 pairs at n = 6,000. Review 1's 5% suggestion was my
  arithmetic error.
- The mutation control and the band witness now bite. In the mutation control, the first optimum
  is above the threshold, more than one round runs, and the infinite-tolerance mutant returns
  `True`.
- The frozen baseline copy of `_binary_calibration` is a faithful copy of `4e57880a`. Its design
  construction matches the baseline `_calibrate`, and the helpers it imports
  (`_block_columns`, `_weights_are_constant`) did not change. So for point fits it does compare
  against the baseline's behaviour.
- The measurement cells, the notebook checks and the evidence link are fixed.

The early exit is exactly correct. Each round adds constraints, so the restricted optima form a
non-increasing sequence of upper bounds on the full optimum. A restricted optimum at or below the
threshold therefore implies the final verdict `False`, the same verdict the loop would reach
without the exit. A non-success status returns `False`, as the baseline's
`status == 0 and ...` does.

The conditioning floor is a sound *routing* guard on every law I tried, and nothing it rejects is
wrong. A rejected design takes the baseline primal path, so a false rejection costs time but never
correctness.

The fit took the dual route and agreed with scikit-learn's primal fit, or with a well-conditioned
reparametrization of the same column space, to at most 1.1e-9 in predictions on these designs:

- near-collinear pairs, three-way and five-pair near-combinations at ratio 1.1e-6 to 5e-6 (p = 20
  and 100, n up to 100,000, a tied outcome among them);
- uncentred columns with mean/sd up to 3e5 (ratio down to 1.7e-6);
- column scales 1e4 apart, Cauchy outcomes, and weights spanning 1e-6 to 1.

The fit fell back to the primal path on:

- designs under the floor;
- column scales 1e6 and 1e-6, and an outcome on scale 1e-6. On these two the duality-gap check
  rejected the dual, though the floor had passed it.

The remaining problem is the certificate (finding 1). Rev 2 describes it as a certificate of
optimality. It does not detect the failure it is there for, so the floor alone carries the
correctness claim, on empirical grounds.

## Findings

1. **major: §2 Guards, "Certificate after the dual solve" (and `_dual_certified`).** The
   certificate cannot detect the failure it is meant for. On review 1's law (m = 1,600, p = 21,
   a column `x0 + eps*noise`, floor bypassed by calling the dual directly), `_dual_certified`
   returned `True` on three of the four failing solves:
   - eps 1e-9 at tau 0.2 and 2/3;
   - eps 1e-8 at tau 0.2.

   On those, the dual's check loss was 7e-6 to 3e-5 higher than the primal's, with predictions
   off by up to 0.16. Two causes make the check blind:
   - The residual test divides by `max_j ||Z_j||_1 * max|d|`, which grows with m.
   - The "strong duality" test compares the loss at the read coefficients with `y'd`. When
     `Z'd != 0` the two differ by `beta' Z'd`, and the read coefficients are exactly where that
     term is hidden. The remediation note says as much.

   The plan text still says the check certifies optimality, and so does the code docstring
   ("Whether a dual solution and the coefficients read from it are optimal"). The mutation
   control ("certificate forced to fail") tests only the plumbing.

   **Fix:** replace the residual test with the size of the range-space component of `d`. That
   is `max|P d|`, with `P` the projection onto the column space of the column-normalized `Z`
   (reuse the floor's normalization: a thin QR, or `lstsq`), relative to the largest box width
   `max_i w_i`. This is what moves the dual values, and it does not depend on the column scale.
   Measured values:

   | case | `max\|P d\| / max w` |
   | --- | --- |
   | failing solves (eps 1e-9, 1e-8) | 1.8e-2 to 4.1e-2 |
   | agreeing solves (eps 1e-7, 1e-6, 1e-5) | 4e-12 to 5e-10 |
   | well-conditioned, uncentred-mean and y-scale cases | 1e-16 to 5e-12 |
   | column scales 1e6 and 1e-6 | 1.6e-7 |

   A threshold of 1e-8 separates the failing solves from the agreeing ones. Fix it now, and add
   a witness that calls the dual path with the floor bypassed on the eps 1e-9 law and asserts
   that the certificate rejects it and the primal path runs. Without such a witness, the
   certificate's ability to catch a real failure is never tested.

   If you keep the current test instead, restate §2 and the docstring: the check is a sanity
   check and does not detect this failure. The floor is then the only guard, and its factor-10
   margin is empirical. That alternative is weaker. It should at least cite the laws above in
   the plan.

   Optional, and it would also remove the two certificate rejections on extreme column scales:
   pass HiGHS the column-normalized design (`A_eq = (Z D^-1)'`) and rescale the coefficients by
   `D^-1`. Its equality rows are then the ones whose conditioning the floor measured.

2. **minor: §2 equivalence claim, small-scale outcomes.** On a unit-scale law multiplied by 1e-4:
   - the dual route ran;
   - predictions differed from scikit-learn's by 8.3e-8 absolute, about 8e-4 of sd(y);
   - the dual's check loss was 4e-7 *lower*.

   The baseline primal fit is the inexact one here. scikit-learn passes absolute HiGHS
   tolerances on a programme whose costs scale with y. On user outcomes measured in small units,
   the candidate therefore differs from the baseline beyond the witnesses' 1e-8. **Fix:** state
   that the equivalence is to the exact optimum, and that on outcomes much smaller than unit
   scale the baseline primal fit can be off by more than its tolerance. Keep the witnesses'
   laws at unit scale, or express their tolerances relative to sd(y). SH1 is unit scale, so the
   study claim is unaffected.

3. **minor: §1(b) witnesses, chunked prediction never runs in more than one chunk.**
   `_PREDICTION_ROWS` is 65,536. Every calibration witness fixture has at most a few hundred
   rows, and no test patches the constant. The chunk loop, the slice alignment of
   `fitted.baseline[start:stop]`, and the 1e-12 tie contract are never exercised across a
   boundary. **Fix:** in at least one frozen-baseline witness (the weighted categorical fixture),
   monkeypatch `_PREDICTION_ROWS` to a small odd number (for example 37), so that several
   chunks and a ragged tail run. Assert `==` against the frozen copy as before.

4. **minor: §1 witnesses, baseline comparison narrowed to point fits.** Rev 1 compared the
   longitudinal and continuous-treatment tables with the baseline, and review 1 finding 7 asked
   to add survival and continuous time. Rev 2's frozen-baseline fixtures are all point fits.
   The longitudinal, survival and continuous-time tests check only that the *new* code gives the
   same rows for one covariate as for two, plus call counts. These callers' loops were rewritten
   (`_simulated_confounding_longitudinal.py`, `_simulated_confounding_survival.py`,
   `_simulated_confounding_continuous.py`, and `event_model_separates`). A wrong target or row
   mask shared by both runs would pass. The remediation table does not record this narrowing.
   **Fix:** either extend the frozen copy to one longitudinal and one survival fixture, or add
   to the evidence a one-off comparison of `surface.calibrations` at `4e57880a` and at the
   candidate on the existing longitudinal, survival-panel and continuous-time fixtures, required
   equal. Then state which one the plan does.

5. **nit: §2 Affected study, SH criterion wording.** The 1e6 gap-to-drift criterion is adequate.
   The boosted candidate's risk does not change, so only the linear candidate's risk can drift.
   Under a continuous gap distribution, the smallest gap over all 8,800 SH1 draws (2,000 primary
   and 6,800 property) is expected to be about 44 times below the smallest over the 200 replayed
   draws, far inside the factor 1e6. But it is a probabilistic argument, not the guarantee that "no selection can flip"
   states. **Fix:** say "makes a flip in the unreplayed draws implausible (expected count about 4e-5)" rather than "no selection can flip".

6. **nit: code docstrings left behind.** The `_LinearQuantile` class docstring still says that
   on IPM failure "the dual simplex method solves the same programme". The fallback is now
   scikit-learn's primal fit. Fix it together with the `_dual_certified` docstring (finding 1).
   The verdict witness's docstring "so rounds run" is true only for separable laws: with the
   early exit, the non-separable laws end after one round. Rounds on non-separable laws are
   exercised by the mutation and band witnesses.

## Remediation (plan rev 3)

| finding | adopted | plan section changed | note |
| --- | --- | --- | --- |
| 1 | adopted | §2 guards, witnesses | certificate is now the projection of `d` on the normalized design's column space, at 1e-8 of the largest weight; witness with the floor bypassed at tau 0.2, 0.6 and 2/3. The design is not renormalized for the solve (optional suggestion): the floor and certificate already route the extreme-scale cases to the primal solve, which is exact |
| 2 | adopted | §2 | equivalence stated to the exact optimum; witnesses stay at unit scale |
| 3 | adopted | §1 witnesses | `_PREDICTION_ROWS` set to 37 in the weighted frozen-baseline witness |
| 4 | adopted | §1 witnesses | one-off byte comparison at baseline and candidate for the longitudinal, survival-panel and continuous-time replays (identical), in `evidence/part1/` |
| 5 | adopted | §2 Affected study | criterion stated as an expected-flip count |
| 6 | adopted | code | `_LinearQuantile` and `_dual_certified` docstrings rewritten; the verdict witness's claim that rounds run is accurate for every law here (each has more pairs than the first programme; the early exit ends overlapping laws after one round), so its docstring now says the first programme cannot hold every pair |
