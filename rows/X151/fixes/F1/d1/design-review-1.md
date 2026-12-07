# X151-F1 D1 design review 1

Reviewer: Opus (medium), 2026-12-07. Against plan rev 3.1 (`453588b0`), guide/studies.md and the
D1 files at runner commit `e2225e93`, with the brief and declaration at `efb270e2`.

I read `d1.py`, `cells.py`, `family.py`, `d1_select.py`, the declaration, the smoke record and the
brief. I spot-ran `d1.py run --smoke --reps 4` on four cells (`re+_fewlarge`, `ltmle_re+_ltmle5`,
`jk1_iid_psu_giant0.5`, `iid_attc_giant0.3`) in a scratch copy, against
`/tmp/claude-0/cleverly-main` at `7fec4e78`. No errors, and 0.18 to 0.23 CPU seconds per
replicate. I also ran two checks: ATT inside the fit, and the exact binomial pass probabilities.
No repo file was changed.

## Verdict: fix first

The driver, the family code and the selection code are a faithful and careful implementation of
plan section 4. The laws are reasonable readings, the smoke is thorough, and the brief is
mechanical. Four items should be settled before the runners start:

- two cheap code fixes to the run guard (finding 1);
- one pilot read on disjoint seeds (finding 2);
- two decisions the row thread must declare before the run, because the rule is fixed before the
  first replicate (findings 3 and 4).

None of them changes a floor or a threshold.

## Findings

1. **Medium: the run guard has two holes.** `d1.py` `main`, `provenance`.
   - It refuses a dirty plans tree or a wrong cleverly commit, but it never checks the plans
     commit. Run outside a git tree, `plans_commit` is `''` and `plans_dirty` is `False`, and my
     scratch copy ran past the guard that way, with `--smoke` only because I passed it. Refuse an
     empty `plans_commit`, and refuse a HEAD whose commit does not contain `e2225e93`'s
     `d1/` files (for example, compare `git rev-parse HEAD:rows/X151/fixes/F1/d1` with the run
     commit's tree).
   - `plans_dirty` reads `git status -- d1/` only. The run also imports `../screen/cand3.py`
     (`gstar`, `satt`, `icc`) and `../../studies/S1-cluster-mass/_law.py` (the outcome law), and an
     edit there goes undetected. Widen the status check to those two paths.

   The brief's manual `git rev-parse` covers the runner case, but `d1_select.py`'s provenance
   check relies on the recorded commit being real.

2. **Medium: fewlarge `re+` will likely decide whether D1 ends in "none passes", and the plan's
   pass figures are stale.**
   - The implementer's figures are right, and mine in the rev 3 check (R3-3, "about 0.6 at
     0.922") were wrong. At R = 12,000 the exact 99% Clopper-Pearson lower end reaches 0.92 only
     at an observed coverage of 0.92642 or higher. That happens with probability 0.005 at a true
     0.920, 0.036 at 0.922, 0.285 at 0.925, 0.755 at 0.928, 0.939 at 0.930 and 1.000 at 0.934.
   - The smoke's leader reading, 0.928 on 250 replicates (SE 0.016), cannot distinguish 0.92 from
     0.94.
   - The implemented `re+` law is harsher than the oracle edge the plan sized from. The treated
     arm's cluster offset `-b0 + N(0, 9)` has SD 3.5 on the logit scale, so the ATE's ICC of 0.26
     comes from large between-cluster effect heterogeneity. The oracle's 0.933 to 0.935 was a
     normal outcome mean. The correlated slope is a fair reading of "a cluster random treatment
     slope", since an independent slope tops out at 0.18, but it is a choice that can decide D1's
     outcome.
   - The plan's "a candidate as good as the leader fails rule 2(a) by chance with probability
     about 0.02" (section 4) no longer holds. This cell alone gives 0.06 to 0.7.
   - Fix before launch:
     - Run a disjoint-seed pilot of `re+_fewlarge`, for example `SeedSequence([crc32("pilot:" +
       cell), rep])`, 2,000 replicates or about 5 core-minutes. Record each leading candidate's
       ATE coverage (V3tc/Ktest, and the Krho and KA forms, which can widen the df there).
     - Record the pilot in smoke.md, correct section 4's 0.02 and section 8's sentence in rev 3.2
       or 4, and declare now that a "none passes" caused only by this cell goes to plan review.
       That routing is already the plan's, and the outcome is no surprise if it happens.
     - If the pilot puts every candidate below about 0.925, raise it with the row thread before
       the run. Whether the slope law is the intended stress is a design decision, not a
       post-run one.

3. **Medium: rule 4's width key makes the declared preference order inert.** `d1_select.py`
   `key`, plan section 4 rule 4.
   - Widths are continuous and compared to 1e-9, so in practice the narrowest tied candidate
     always wins. "Design-only before rho_hat before plug-in, IK before CSS, V3t before ... V1,
     without the condition before with" will never be reached.
   - Within the tied set, narrowest means the least conservative candidate that passed rules 1
     and 2. Selection among 110 candidates then favours the one nearest the safety edge, which is
     the winner's curse. The registered study's fresh seeds protect against it, but only after
     implementation.
   - The code is faithful to the plan text, so this is a plan-level decision. Before the first
     replicate, decide and record in the declaration either a relative width tolerance (for
     example, widths within 2% are tied) or that narrowest-wins is intended.

4. **Medium: the LTMLE `re+` cell cannot carry the claim the plan makes for it.**
   - The plan presents `ltmle5` as a measured floor-4 calibration cell, with the pilot read at a
     curve ICC of 0.2.
   - The implemented `ltmle_re+_ltmle5` uses the floor study's Rademacher latent, and its curve
     ICC is about 0.06 (smoke: 0.060 and 0.051). The law cannot go higher.
   - So D1, and the registered study after it, would certify floor-4 `supported` at a dominant
     share of 0.3 only up to an ICC of about 0.06.
   - Either add a logit-scale cluster random intercept to the LTMLE outcome. That is a driver
     change, and the truth then needs Monte Carlo over the latent. Or state the limitation in the
     declaration and in rev 4 (G2 and G3 text), so that no doc claims floor-4 calibration under
     strong correlation.

5. **Minor: the brief and branch hygiene.**
   - About 140 MB of force-added `.npz` files go to two plans branches. Name both results
     branches in the declaration (or in `progress.md`), so `tools/branches.py` keeps them until
     rev 4 records the result.
   - The checkpoint branch doubles as the results branch rather than `<run branch>-ckpt`. That is
     acceptable, but say so.
   - The keepalive uses `sleep 300` in the foreground. Some harnesses block a long foreground
     `sleep`, so add a fallback: an `until` loop through the session's monitor tool, or shorter
     sleeps.
   - Section 6's `git commit` stops the chain when nothing changed. That is harmless, but say so,
     so a runner does not read it as a failure.

6. **Minor: errored replicates.** `d1_select.py` drops them from every denominator with no cap. A
   cell where 5% of fits fail for a design reason (for example, an empty arm in a small cluster
   draw) would be read on a selected subset. Flag any (cell, estimand) with an error rate above
   0.5% in the output, and declare that such a cell goes to diagnosis before selection. The smoke
   had none, so this is cheap insurance.

7. **Minor: the declaration's readings, checked.**
   - **Item 9 (ATT in the fit).** I refitted with and without `att` on `ct_fewlarge` and
     `iid_mix6`, 8 draws each. The ATE, EY1 and EY0 estimates and variances are identical
     (max |Δpsi| 0, max relative Δvar 0). Only the library label changes, to experimental, and no
     candidate reads it.
   - **Item 11 (JK1).** Today's control reads `supported` on the JK1 giant (raw J = 41 against the
     floor 10), but the library labels it `experimental` (spot run). In the D1 table, describe
     today's control on JK1 cells as "the raw-J cluster rule", not the library's label.
   - **Items 7 and 8 (equal201 as 201 x 10, unif2-18 not renormalised).** Both are sound. The
     first is needed for rule 1's identity. The second is the law of the study whose evidence
     section 1 discusses.
   - **Item 5 (`v` in adjustment).** Correct: without `v` the propensity learner is misspecified
     on `ct`, `cv`, `mix6` and `attc`, which would confound learner error with the variance
     question.
   - **Items 1 to 3 (the laws).** ct+ at intercept SD 1.5 gives ICC 0.25 on equal100. The ct
     ICC of 0.095 matches the plan. For `re+`, see finding 2.

8. **Minor: `d1_select.py` against rules 1 to 4.** I read it line by line and it matches the
   plan:
   - **Rule 1:** the minimum 3-level label agreement of at least 0.99 over the six rule 1 cells
     and three estimands, and the relative identity at 1e-12 for V0 to V3, and for V3t on
     non-rejecting replicates. V3a is exempt.
   - **Rule 2(a):** R ≥ 4,000 and a share ≥ 0.95, over all replicates, with a withheld replicate
     counting as not covering. The 99% percentile bootstrap of the SE ratio and CP coverage give
     G1 with lower end ≥ 0.93, coverage lower end ≥ 0.92, and calibrated, conservative or
     finite-sample red.
   - **Rule 2(b):** everything else with ≥ 100 supported replicates; coverage upper end ≥ 0.935
     and SE-ratio upper end ≥ 0.93; `1/sd(z)` at random sizes; the JK1 interval taken from the
     library.
   - **Rule 3:** the score as declared.
   - **Rule 4:** the tied set is scores within 2 of the best, with the keys in the plan's order.
     Finding 3 is about the order's effect, not the code.

   Two small points:
   - The `reading` cache key for fixed sizes omits the count. That is correct, because `x` does
     not depend on it, but add a comment.
   - Rule 2(a)'s SE ratio over all replicates mixes the few `few_cluster_plugin` replicates of a
     95% to 99% supported candidate. That is acceptable and conservative in coverage.

9. **Minor: cost.** 168,000 replicates, about 6.4 CPU core-hours at the smoke's measured rates
   (point 0.142 s, LTMLE 0.101 s, JK1 0.160 s), which replace the plan's assumed 13. My spot run
   (4 jobs, 4 replicates a cell) read 0.18 to 0.23 s per replicate, warm-up included. The
   two-runner placement and the 15-minute rate check (about 20,000 replicates on 4 cores) are
   consistent.

## The brief

The brief is mechanical and complete:

- the fixed commits and worktrees;
- the thread variables;
- `nproc --all`;
- the guard read at launch;
- a status line per poll;
- a rate check at the first checkpoint;
- hourly pushes to a named branch from a second worktree, with the REST fallback;
- a restore-and-relaunch path after a restart: `cp -n` of pushed units, then skip existing units.
  The atomic, suffix-free temporary file means a half-written unit is never read;
- the finish check, with errors counted;
- a `Scratch:` line and cleanup after receipt;
- a header that bars `--reps`, `--smoke`, `--cells` and `--unit`.

Only finding 5's small additions remain.

## Remediation (row thread's decisions, implemented 2026-12-07)

The row thread decided the open points; the implementer applied them. Run commit after
remediation: `13c4b3ea` (declaration, brief and smoke record in `08b11751`).

| finding | adopted or rejected | changed | reason |
| --- | --- | --- | --- |
| 1, guard: empty plans commit | adopted | `d1.py` `main` (`125d541d`) | `run` without `--smoke` refuses an empty `plans_commit`; tested on a `git archive` copy, which the guard refused. |
| 1, guard: imported files | adopted | `d1.py` `provenance` (`125d541d`) | `plans_dirty` now covers `d1/`, `../screen/cand3.py` and S1's `_law.py`; a `cleverly_dirty` check on `src` and `tests/studies` was added. The HEAD-tree comparison was not added: the brief pins the worktree at the run commit, and the recorded commit is now always real. |
| 2, fewlarge `re+` pilot | adopted | `d1.py` `--seed-prefix`, `smoke.py pilot`, smoke.md section 6 (`28e57531`) | 2,000 disjoint-seed replicates: the design-only counts that support the ATE cover 0.914 to 0.919 (99% upper ends 0.929, 0.934); Krho and KA read K 4.2 to 4.5 and do not support the cell; today's rule 0.841. Below the review's 0.925 line, so it is reported to the row thread before the runners start; no rule, law or cell was changed. |
| 2, pass figures and the 0.02 claim | adopted | plan rev 3.2, sections 4 and 8 (`43007c40`) | Section 8 gives the exact figures (0.036 at 0.922, 0.285 at 0.925, 0.755 at 0.928, 0.939 at 0.930); section 4's 0.02 sentence is corrected. |
| 2, routing if none passes | adopted | plan rev 3.2 section 4 (`43007c40`); declaration, "What is fixed" and "After the run" (`08b11751`) | D1's table goes back to plan review with a remediation proposal, nothing is implemented, and no cell is rerun to change the outcome. |
| 3, rule 4 width tolerance | adopted | plan rev 3.2 section 4 rule 4, `d1_select.py` `key` (`43007c40`); declaration rule reading 5 | Median supported widths within 2% of the narrowest tied candidate's count as tied, and the declared theory order decides. On the smoke dry run the winner moves from the narrowest candidate to V3t/K0_ik. |
| 4, LTMLE `re+` | adopted (the law, not the limitation) | `d1.py` `ltmle_draw`, `ltmle_offset_truths`, `cells.LTMLE_RE_PLUS`, `truths.json` (`13c4b3ea`); declaration design reading 12; smoke.md section 7 | A logit-scale cluster random intercept and slope `b0 + b1 A1` (SD 5, slope `-3 b0 + N(0, 6^2)`), with truths by quadrature (checked against `make_longitudinal` at SD 0 and against Monte Carlo). Curve ICC at `ltmle5`, 300 replicates: contrast 0.220, `ey[always]` 0.169, `ey[never]` 0.088 (equal100: 0.263, 0.210, 0.109). The contrast, the floor-4 estimand the cell calibrates, is in the band; the regimen means flatten near 0.2 and are never supported at `J = 5`. A new boundary case (the library withholds the SE at an estimate of 1, 2% of replicates) is kept and counted, not dropped (declaration rule reading 7). |
| 5, results branches | adopted | declaration, "After the run" (`08b11751`) | `claude/x151-f1-d1-results-shard1` and `-shard2` are named, and also serve as the checkpoint branches. |
| 5, keepalive fallback | adopted | brief, keepalive and section 5 (`08b11751`) | A `python -c "import time; time.sleep(290)"` fallback, then shorter sleeps or a bounded loop. |
| 5, no-op push | adopted | brief section 6 (`08b11751`) | States that "nothing to commit" stops the chain harmlessly. |
| 6, errored replicates | adopted | `d1_select.py` (`43007c40`); declaration rule reading 6 | A cell with more than 0.5% errored replicates is printed under "DIAGNOSE BEFORE SELECTION" and the ranking is provisional until it is diagnosed; diagnosis never reruns a cell. |
| 7, JK1 control | adopted | `d1_select.py` D1 table note (`43007c40`); declaration design reading 10 | Today's control on JK1 cells is the raw-J cluster rule, not the library's label, and the table says so. |
| 7, other readings | no change | none | The review found them sound. |
| 8, cache-key comment | adopted | `d1_select.py` `reading` (`43007c40`) | A comment says why the fixed-size key omits the count. |
| 8, rule 2(a) SE ratio over all replicates | no change | none | The review found it acceptable and conservative. |
| 9, cost | no change | none | The LTMLE `re+` law adds about 0.1 core-hours; the restated 6.4 core-hours and the two-runner placement stand. |
