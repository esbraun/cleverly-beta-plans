# X106 part K2d acceptance review

Reviewer: Opus acceptance review, independent of the implementer's context. 2026-11-20.
Scope: [K2d-acceptance.md](K2d-acceptance.md) against [K2d-plan.md](K2d-plan.md) rev 3.1 ("Mode
and replay rule", "Gates", "Acceptance cells", "Witnesses"), X106 `plan.md` 2.2 and 2.4, the
review procedure, the evidence under `evidence/k2d-stage1/`, `k2d-accept/` and `k2d-replay/`, and
cleverly-tmle `git diff 4fca30081 88fc8356e`. Scratch work is in `/tmp/claude-0/k2d-acc-review/`.
All runs used one thread. Neither repository was changed except for this file.

## Verdict: ACCEPT AFTER FIXES

The engineering result holds. Every number I recomputed matches the packet, the default-path
replay is clean, and no declared limit moved: P1 1.20, P2 1.40 and P3 3.60 were committed in
`87792d1c` (05:00) before the pilot (06:41), and the tolerances in `fcefa674` (05:23) before the
replay. P1, P2, N1 and N2 pass, and the replay has no decision flip and no membership flip.

The fixes are to the record, not to the code. The packet handles the P3 miss under a rule written
for something else, and it calls K2d READY on a scope that still includes P3 (finding 1). A few
figures in the packet go beyond their evidence (finding 2), and the docs say more about glmstar
than G3 measured (finding 3). No run needs to be repeated.

## Findings

### 1 (major) The P3 miss is handled under the wrong rule, and the READY verdict covers a failed claim

**Evidence.** The plan's partial-gate rule ("Gates", Stage 1) concerns projections. It says that
"a primary claim whose *projection* misses its margin becomes descriptive", and that K2d "is
withdrawn before any replay only if neither does". Stage 1 used no partial gate: P3's projection
of 3.99 cleared its threshold by construction, and `RESULTS.md` says "the partial-gate rule is not
used". At acceptance, X106 `plan.md` 2.2 applies: "If the pilot ratio is at or below the
threshold, the formula has no n and the claim is REVISE." P3's pilot was 2.85 [2.61, 3.11]
against 3.60. `stats.py derivative_cv 100000 pilot fit 3.60 --seed 605` prints `"pairs_needed":
"REVISE (pilot at or below threshold)"`. The acceptance pairs, 2.725 [2.649, 2.803], confirm it.

The review procedure defines READY as "the scoped claim meets semantic and performance limits",
and says that "a revised plan records the reason and retains the earlier attempts". X106 has
precedents: K1 ("a cell whose measured value misses its limit is REVISE for that cell, not
re-thresholded") and C2 ("a cell that misses its limit stops the claim and the plan is revised").
The packet's Scope line still lists "the derivative fit with `lambdas=None` at 100k". Its verdict
reads "K2d READY (P1, P2, N1, N2 pass; P3 missed and reported)". Its Results line calls P3
"descriptive under the partial-gate rule". `accept.sh` reclassified P3 as "now descriptive" after
the pilot, citing no rule.

The handling is honest in the parts that matter. The threshold was not moved, the miss is
reported with its pairs, and the cause is diagnosed. I reproduced the diagnosis: over the 18
calls in `p3_calls.log`, the old solver took 27.88 s and the new one 9.005 s, so r = 3.10.
`1 / (1 − 0.986 (1 − 1/3.10))` = 3.01. The cause is a stage-1 method error. P3's gate took r from
the default lasso grid ("the r at p = 4 is used for P3 because the derivative fixture has p = 4"),
but the derivative fit's paths run a 101-penalty grid that ends at 0.

**Fix (text only, no rerun).**
- In the packet's Procedure block and timing table, mark P3 **REVISE (claim fails, not
  re-thresholded)** under X106 2.2's pilot rule. Drop the partial-gate wording.
- Narrow the Scope line and the verdict to what passed, for example: "K2d READY on P1, P2, N1, N2
  and the replay; the P3 claim (derivative fit, lower bound ≥ 3.60) fails and is withdrawn; its
  2.72× is reported as descriptive."
- Add a short dated amendment note to the plan (rev 3.2, or a note under "Gates") that records
  three things: the withdrawn P3 claim; the reason, which is the default-grid r used for a
  `cv_penalty` grid, per-call r 3.10 and projection 3.01; and that no threshold was changed.
- Add a one-line erratum to `k2d-stage1/RESULTS.md` under the P3 projection. Do not edit the
  recorded numbers.
- State the withdrawn claim in the merge line to the X106 lead.

### 2 (minor) Figures in the packet that the evidence does not support

- **The explained key's margin.** The packet says tier two "holds by six orders of magnitude".
  The row's baseline SE is 0.02572, so the tier-two bound is 1e-6 × 0.02572 = 2.57e-8. The change
  of 3.31e-12 is about 7,800 times smaller, under four orders of magnitude (1.3e-10 SE). The key
  is still explained: its in-call gaps are 3.5e-14 in probability and 9.8e-15 in gradient against
  the 1e-12 deltas, and the SE change is 1.2e-13.
- **P3 per-call r.** The packet gives "2.88 to 3.39 per call" over the 18 calls. In
  `p3_calls.log` the 15 `cv_penalty` calls range from 2.78 to 3.39, and the 3 pair solves from 2.31
  to 2.46. The aggregate r of 3.10 is right.
- **The RSS range.** The packet says "at 100k … the signed differences are symmetric (−168 to +95
  MiB)". At p = 4 and 100k the per-pair differences run from −107.6 to +94.5 MiB. The −167.9 is
  from the p = 50 cell. The baseline modes at p = 4 are 2,800 to 2,804, 2,882 and 2,707 MiB, not
  only two. Every ratio is still within 1.05: at most 1.0349 at p = 4, 1.0264 at p = 50 and 1.0023
  at 10k.
- **The 1m cell.** "The memory is outside the solver (both arms reached it)" is not shown. Both
  arms hit the 12 GiB guard during the fit (`memory-guarded`, returncode −9). That shows K2d does
  not introduce the limit. It does not show where the memory goes. Say that instead.

### 3 (minor) The G3 docs generalize beyond the one measured cell

G3 timed one configuration: `lasso_default`, binary, p = 4, 100k, with glmstar polishing nothing
(`l1_polished` all 0). The README now says "It is no faster than the built-in solver". The user
guide leads with "It is no longer faster than the default solver" and gives the measured cell
after that. Nothing measured glmstar against the new solver on the derivative fit's
`cv_penalty` paths (101 penalties ending at 0, 99% of that fit), at p = 20, or on three classes.
The plan asked the guide to stop calling glmstar faster and to state the measured ratio. Both
pages do that. The unqualified general sentence goes further than the evidence, which CLAUDE.md
forbids ("simplify by choosing what to say, not by saying something false").

**Fix.** Qualify both sentences to the measurement, for example (README) "In a benchmark it was
no faster than the built-in solver". Alternatively, run G3 pairs on `derivative_cv` and p = 20
before keeping the general wording. Rerun `python -m tests.prose` after the edit.

### 4 (minor) The negative-weight refusal reaches further than the packet says

**Evidence.** The check is in `_normalized` (`_l1_logistic.py:180-185`), which `_Problem`,
`kkt_residual` and `default_penalty_grid` all call. So it also applies at penalty 0 (`_mle`), and
to `L1Logistic(0.0)`, the omitted-variable refit that the plan's "Readers of the path" calls
"unchanged". I checked it both ways. Main's module (`git show 4fca30081:…`) accepts a weight of
−0.5 or −50 silently at penalties 0.05 and 0. The K2d head raises `ValueError` at both. Public
estimators never reach it: `cleverly.data.validate.check_weights` refuses negative weights with
`DataError` while the data are built. In the replay, no call refused across 524,442 path calls.

**Fix (packet text).** State that the refusal covers every entry to the module, penalty 0 and
`L1Logistic(0.0)` included. State that only the private module can reach it, because public data
weights are refused earlier. State that `_mle` stays bitwise on valid inputs, which is what the
invariant witness checks. No code change is needed.

### 5 (nit) The tolerances leave out the fixtures that plan item 4 names

Plan item 4 sets each δ and tolerance at 10 times the largest change "on the fixtures and on the
pilot". `tolerances.json` records `"fixtures": false`. Stage 0's fixtures reached 2.1e-13 in
probability, which would have set `delta_probability` to 2.1e-12 instead of 1e-12. Leaving them
out only tightens the judge, and the replay's largest in-call probability change was 8.1e-14, so
no outcome changes. State the deviation in the packet.

### 6 (nit) Some handoff checks have no record in the evidence

No log in the evidence supports the 4,650-test run after the weight refusal (`11d1de649`), the
5,664 documentation tests, or `nox -s docs` on the final head. "The solver-touching files again
after the fixes" names no files. I reran `tests/unit/test_l1_solver.py` and
`tests/unit/test_l1_glmstar.py` on `88fc8356e`: 91 passed in 28 s, with none skipped. List the
commands and the head of each check, or attach their logs.

### 7 (nit) Say how the glmstar REVISE keys are accepted

All 678 REVISE keys in `glmstar-run/` are among K2c's 1,451 REVISE keys. None is new, and their
maxima (7.59e-8 and 5.42e-9) equal K2c's. That supports "the same pattern K2c explained". These
changes, up to 2.6e-6 SE, exceed K2d's own tier two (1e-6 SE). They are accepted under K2c's
acceptance of the glmstar arm, not under K2d's rule. Write that in the packet's item 7 paragraph,
with the subset fact.

## What I checked and found sound

- **Timing, recomputed with `stats.py`.** Every row matches the packet:
  - pilots: P1 1.324 (n = 7), P2 1.603 (n = 7), N1 1.220 (n = 7), and P3 2.850 (REVISE by 2.2);
  - P1 1.3164 [1.3035, 1.3295];
  - P2 1.6399 [1.5955, 1.6857];
  - P3 2.7249 [2.6493, 2.8025];
  - N1 1.2047 [1.1834, 1.2264], so K2d / baseline has an upper bound of 0.845;
  - N2 wall 2.0032 [1.9292, 2.0800];
  - G3 1.0036 [0.9821, 1.0257] with median 0.9998, and the glmstar arm really ran glmstar
    (`l1_solver: "glmstar"`, `import_l1` about 0.32 s);
  - descriptive cells: 422.1 against 147.6 s, and 324.1 against 239.3 s.

  Every pair completed with isolation, and the arm order follows the seeds. `accept.sh` was written
  after the pilot and declares 7 pairs per gated cell. The pilot pair counts follow the 2.2
  formula.
- **No limit moved.** The plan and stage-1 thresholds date from `87792d1c`, before the pilot. The
  plan has had no later commit. The tolerances and replay keys date from `fcefa674`, before the
  replay. The judge's caps are K2c's, and nothing is over a cap.
- **Replay, re-judged.** I unzipped both arms and ran `judge.py replay` with `pilot/tolerances.json`
  and the candidate environment. The verdict is byte-identical to `run/replay-verdict.json`:
  22,022 keys, 22,021 agree, 1 explained, and regenerate none. Other checks on the raw lines:
  - 0 error lines on either arm;
  - 524,442 path entries equal to 524,442 calls (370,450 `cv_penalty`, 96,000 `L1Logistic.fit`,
    37,050 pair solves, 20,942 C-TMLE lasso paths);
  - 0 flips, 0 refusal mismatches, 0 measure errors, 0 bypassed calls;
  - largest probability change 8.09e-14 and gradient change 1.75e-14, both under the 1e-12
    deltas;
  - smallest baseline margin 2.59e-10;
  - CPU 27.54 h on the baseline arm and 37.64 h on the candidate.

  `selftest.py judge` prints 33 cases ok, blob guard ok and tolerance controls ok.
- **The explained key.** `ctmle-derivative`, `double_robustness/both_wrong`, replicate 709. The
  estimate moved 3.306e-12 against the 3.159e-12 tolerance, and every other column is within its
  own tolerance. This is plan item 6's tier two as declared before the replay: in-call gaps
  within the deltas, no indicator flip, and changes under 1e-6 SE and 1e-6 relative. The judge's
  tier two is stricter than the plan on rows without a finite SE (it fails them), so the rule was
  not loosened.
- **Code identity.** The blobs of `_l1_logistic.py` (`c55ab2f2`), `_glmstar.py`, `ctmle.py` and the
  three imported modules are the same at `11d1de649` (pilot), `2455a6ab6` (timing and replay) and
  `88fc8356e` (final head). The diff since `2455a6ab6` touches docs and one blank line in
  `tests/unit/_l1_reference.py`. The baseline blob `7b432364` is main's. Both arms record the same
  harness hash.
- **Replay set and pilot.**
  - The 22,022 keys are the union the plan asks for: near ties within the K2d deltas from K2c's
    margins, missing records included (5,411); 50 per study with seed 20261121; the first key of
    each of the 29 path-reading cells; 14,861 K2c replay keys; 2,400 learner-cell keys; 30 K2c
    pilot keys.
  - The pilot drew 10 keys from each of the 11 strata in the plan's order, without replacement,
    with seed 20261120, both arms fresh, and all 110 agree.
  - No other study in `tests/studies` or `tests/canonical` refits through the path. The R witness
    (`ctmle_sequence_witness`) uses it only in its regeneration screen, and its fast test passes.
- **Plan item 7.**
  - Keys: 1,550 polished or fallback keys plus 50 from the rest with seed 20261122 make 1,600, run
    on `2455a6ab6` with K2c's harness and tolerances (`replay-environment.json`).
  - Results: 3,200 fits with 0 errors, 41,038 glmstar path calls with 0 flips and 0 fallbacks
    (136,642 polished penalties), and every REVISE an over-tolerance change with no flip.
  - The technical reference's restated figures (at most 8e-8, about 3e-6 SE, 6e-9) are correct
    upper bounds, and they name the solver compared against.
  - `test_l1_glmstar.py` passes on the new solver.
- **Witnesses.** `test_l1_solver.py` has 38 tests and covers the plan's list: the contract
  against the frozen copy (four-class included); stored against independent residual; the
  weights-dropped and residual-only mutations; determinism; grid and `_mle` bitwise with the
  C-order mutation; the strong-rule fixture and the violator-step mutation; the quadratic stop
  rule and the zero-coordinate and free-coordinate controls; the pinned line-search allowance;
  and the work guard (782 passes against a bound of 978, and 19,004 for the old solver).
- **G3's docs consequence, apart from finding 3.** README, `methods-learners.md` ("The optional
  glmstar solver", with the measured ratio and interval correctly rounded) and the technical
  reference no longer call glmstar faster. No source page, docstring or the installation page
  still claims speed. Nothing linked the old "A faster lasso path" heading. `python -m tests.prose`
  runs with only ledger-listed findings.
