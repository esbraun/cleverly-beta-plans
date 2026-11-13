# Fix-8 Part C review: `patience=` on C-TMLE (implementation and pre-queue design)

Reviewed 2026-11-13. Code: cleverly-tmle `fix8-part-c` at `620c270` (base `776e367`), local and
not pushed. I read it from a snapshot at `/tmp/claude-0/fix8-C-review/src` and ran it with the
main venv and `PYTHONPATH=<snapshot>/src`. Mutations ran on a separate copy of the snapshot.

Inputs:

- plan rev 2.2.1, sections 2.3, 3.4, 4 (Part C), 5.0 (with the Part C whole-path bias note), 5.5
  and 6;
- `plan-review.md`, major 6 (mixture-cap sizing, the greedy-with-patience contrast);
- `plan-review-2.md` (the greedy 0.42 SD bias stated as a limit);
- the last Part C entry of `progress.md`.

## Verdicts

- **(A) Implementation: pass.**
  - The condition split is correct and its text is accurate. Fits on the four pre-ordered
    strategies carry a permanent `INFERENCE_GAP` with `roadmap=None`. Greedy fits keep X76.
  - The counter matches the R loop. The witness tests catch both of my own mutations.
  - Docs are accurate. The implementer's `sphinx-build -W` finished after the handback:
    `build succeeded`, exit 0 (`/tmp/claude-0/fix8-partC/docs.log`).
  - One nit on the alternative text (n1).
- **(B) Study design: queue.** No blocker and no major.
  - Gated cells: 6 cells at R = 1,600. They are 2 bias positives, 1 paired positive, 2
    stop-share witnesses and 1 mixture control.
  - At the pilot readings every positive passes with probability about 1. At the most adverse
    99% limits, the smallest is the whole-path cell at 0.993 (m2). Control power is 1.0.
  - m1 changes the declaration: declare the primary point-only. m2 and the nits change no
    declared quantity.

## Gated cells

| cell | role | rule | pilot reading (SD) | pass probability | control power |
| --- | --- | --- | --- | --- | --- |
| `patience_bias` (LC1 greedy, p* = 1) | positive | bias equivalent at 0.25 | -0.007 | 1.0000 | - |
| `ordered_whole_path` (LC3 ordered, whole path) | positive | bias equivalent at 0.25 | 0.023 | 1.0000 at the pilot; **0.993** at the adverse limits of m2, the smallest | - |
| `greedy_late_confounder` (LC3 greedy p = 2 minus greedy whole) | positive (paired) | Student 99% CI of the mean difference within ±0.25 × SD(whole) | mean 0.024, paired SD 0.205 | 1.0000 (also at 3 × the paired SD) | - |
| LC1 stop witness | positive | CP 99% lower limit of the stop share ≥ 0.3 | 0.853 | about 1 | - |
| LC3 ordered stop witness | positive | same, share excluding W1 | 0.696 (lower limit 0.669) | about 1 | - |
| `ordered_late_confounder` (LC3 ordered, p = 2) | control | bias beyond 0.25 | 1.36; limit 1.215 at the lower limits | - | 1.0 (at the 0.45 floor: 0.99999997) |

The primary truth row (LC1 greedy p*, R 1,600) is not gated. See m1.

## Independent checks (B)

| quantity | declared | independent |
| --- | --- | --- |
| LC3 truth (ATE) | 0.102948 | 0.10294797 by `scipy.integrate.quad` over W1 |
| LC3 treatment-index SD | sqrt(2.28) = 1.5100 | 1.50997 |
| truncation bound at (0.01, 0.99), outcome units | 0.000723 (150-node Gauss-Hermite) | 0.000708 by `quad` with the kinks as break points. The node rule integrates a kinked function, so it is 2% high, in the safe direction. The test's Monte Carlo check at 5% covers this |
| bound in SDs | 0.0235 (over the 99% lower limit of the whole-path SD) | 0.0235. The pilot's whole-path bias is 0.00073 in outcome units, so the reading sits on the bound |
| share of the population truncated | below 0.003 (asserted) | 0.00234 exact; the node rule gives 0.00200 (n2) |
| mixture control limit | 1.21 | 0.669 × 3.50 / sqrt(1 + 3.50² × 0.669 × 0.331) = 1.215, under the cap sqrt(p/(1 − p)) = 1.42 |
| LC1 stop share at p* = 1 | 0.853 | 0.8525 in the pilot CSV. p = 2 gives 0.515, so p* = 1 is the smallest p with at least half the draws stopped |
| paired gate's power to see a real loss | - | Greedy patience that dropped W1 on a share q of draws would shift the mean by about 3.65q SD. The gate goes red once q passes about 6% |

**Derivation of the whole-path bound.** It holds. In the limit the targeted fit solves
E[(A/g_t)(Y − Q*(1,W))] = 0, which is E[(g0/g_t)(Q0(1) − Q*(1))] = 0. So the arm-1 error is
E[(1 − g0/g_t)(Q*(1) − Q0(1))], and |Q* − Q0| ≤ 1 bounds it by E|1 − g0/g_t|. Arm 0 is the same
argument with 1 − g. The conditions are:

1. Y is binary, so Q* lies in [0, 1].
2. The fluctuation solves the score at the truncated mechanism, clipped at the declared
   `g_bounds`.
3. The selected treatment model is the full correct logistic model. On the ordered path, any
   selection that includes W1 is the full prefix {Z1, Z2, Z3, W1}, which is main-terms correct
   on LC3. The fit is unpenalized.

The docstring of `_option_patience_laws` states conditions 1 to 3. Condition 3 is asymptotic.
In the pilot the whole path drops W1 on 1.65% of draws, and m2 covers what that leaves at
n = 2,000.

## Decisions judged

- **The condition split now: accepted.** Plan OQ4 allows an `INFERENCE_GAP` with no roadmap.
  The permanence argument is sound. On a fixed order, noise candidates move the cross-validated
  risk by O(1/n) in either direction, so the stop probability before a needed candidate does not
  vanish. The LC3 pilot shows it at 69.6%. Greedy keeps X76 until C12.greedy registers, and
  `key alone keeps greedy patience off C01.greedy` is tested. The texts match the code. The
  pre-ordered text says "not a new minimum", and the counter counts only a risk strictly above
  the pointer. A tie resets the count, so the text is right.
- **No truth-row gating: the reasoning is accepted; the declaration should say it.** The
  primary's bias is the same estimator as the gated `patience_bias` cell, so not passing
  `truth_implementations` loses no gate. The primary's interval columns are the plug-in
  diagnostic (F18). As declared, though, they still produce coverage and SE-ratio legs that read
  as verdicts. m1 covers this.
- **The paired margin, 0.25 × SD of the whole-path cell: right, and not too lax.** It is the
  margin plan 5.5 specifies. It is the same tolerance every bias positive gets, and in outcome
  units it compares like with like: `standardized_bias_verdict` returns its interval in raw
  units (`properties.py` around line 905), and the margin is overridden in raw units. A margin
  in SDs of the paired differences would be the wrong unit. That SD shrinks with the 98% of
  identical fits, so it would test "identical" rather than "no material bias". The cost is
  sensitivity: the gate tolerates up to about 6% of greedy draws losing W1 (table above). That
  matches the claim C12 needs, which is about bias, so no finding. Reporting the identical share
  next to the cell (0.9825 in the pilot) would show the stronger fact without gating it. The
  Student interval sits on a mixture with about 98% zeros (about 28 nonzero differences at
  R = 1,600). It is still far from the margin (mean 0.024, half-width about 0.013 SD).
- **The whole-path bound at `g_bounds = (0.01, 0.99)`, 0.0235 SD: correct as a limit bound.**
  The default bounds would give 0.056, so declaring them is right. See m2 for the finite-sample
  wording.
- **LC1 stop share 0.853 at p* = 1: accepted.** Patience does stop early, and the witness test
  shows the early stop keeps the estimate. The `patience_bias` positive therefore reads the
  early-stopped fit, as C12 needs.
- **The LC3 control limit, 1.21 SD at the 99% lower limits: accepted.** The arithmetic
  reproduces, the limit sits under the cap, and even with b = 1 the limit clears the 0.45 floor
  (a test asserts this).
- **Inlined coverage verdicts: accepted.** `coverage_limit_verdicts` reads the Clopper-Pearson
  limits of the summary row, refuses a non-positive row, and matches the design test's
  `share_lower`. When Part A's helper lands on main, deduplicate (n3).
- **LC2's own seeded selection split: accepted.** `selection_folds` draws from
  `SeedSequence(entropy=seed, spawn_key=(1,))`, a stream apart from the sample's. The folds are
  balanced at 400 per fold, reproducible, and differ by seed (tested). LC2 rows are reported
  only (`reported_stop` and `reported_displacement`), so not matching R's folds gates nothing.
- **The greedy 0.42 SD bias stated as a limit: accepted.** The collaborative-tmle page explains
  it (W1 is selected with a varying subset of the instruments, so neither nuisance is
  consistent) and calls it a property of the estimator, not of `patience=`. The method-evidence
  page records it as a limitation row of the greedy path.

## Findings

### Blockers

None.

### Should-fix (major)

None.

### Minor

**m1. Declare the primary point-only (changes the declaration).** `canonical_option_patience.STUDY`
sets `publication_policy="reporting"` but not `point_only_scenarios`. So `_truth_payload`
(`evidence/failures.py:1014`) builds coverage and SE-ratio legs for the `lc1` truth row, and
`se_comparable` stays true. Those columns are the plug-in diagnostic that F18 withholds as
inference, and the design test's comment says so. `survival_ctmle.py:340` is the precedent for
this exact case ("Its claim is points only (F18)"). It sets
`point_only_scenarios=frozenset(GATED_SCENARIOS)`, so the row passes on bias alone and still
publishes coverage and the SE ratio.

- **Fix:** add `point_only_scenarios=frozenset({PRIMARY_SCENARIO})`. Optionally pass
  `truth_implementations=("cleverly",)` to `gating_findings` in
  `test_option_patience_design.py`, since the bias leg is then the only one gated.
- **Declaration:** this changes it (the StudyRecord), so make the change before the study is
  queued.

**m2. Call the 0.0235 SD figure a limit bound and size the whole-path cell at n = 2,000 (does
not change the declaration).** The progress entry and the `test_the_bound_is_below_the_pilot_ceiling`
docstring present the bound as the cell's bias. The test feeds it to
`bias_equivalent_probability`. Condition 3 fails on 1.65% of pilot draws (33 of 2,000). Each such
draw is 3.65 whole-path SDs off, so the expected bias at n = 2,000 is about 0.023 + 0.06 SD. At
the 99% upper limits (share 0.0253, conditional bias 3.96 SD) it is 0.124 SD, where the pass
probability is 0.993, just above `POSITIVE_PASS = 0.99`. The pilot reading of 0.023 already
includes the mixture, and `test_each_bias_positive_reads_below_the_ceiling` gates on that
reading, so the cell's sizing holds. Only the word "rigorous" overstates.

- **Fix:** in the docstring and the test, say "limit bound" and add the finite-sample exclusion
  term, p_excl × b_excl at their upper limits, to the bias the test sizes.

### Nits

- **n1. Alternative text (no declaration change).** The permanent condition's alternative says
  "On strategy='greedy' each step adds the candidate that lowers the risk most." That reads as
  an endorsement, but greedy with patience still carries X76. Add "which carries its own study
  condition", or point to `patience=None` only.
- **n2. `lc3_truncated_share` (no declaration change).** It integrates an indicator with
  Gauss-Hermite nodes and returns 0.00200 against an exact 0.00234 (2 Φ(−ln 99 / 1.51)). The
  `< 0.003` assertion holds either way. Use `norm.sf` for the exact value.
- **n3. Coverage verdict helper (no declaration change).** `coverage_limit_verdicts` and
  `coverage_limit_rule` duplicate what Part A adds. Fold them into Part A's helper when the two
  parts stack. The property hash moves with the module but no result moves (a provenance note
  is enough).

## Checks with no finding

- **Tests.** `test_option_patience_design.py` and `test_option_patience_witness.py` pass: 41 in
  30 s.
- **My mutation 1.** `patience_conditions` with its branch inverted (`!= "greedy"`) gives 6
  failures in `TestTheSupportLabel`, over the support, option, patience, witness and support-row
  tests (715 others pass).
- **My mutation 2.** The counter off by one (`count > patience`) fails
  `test_the_counter_equals_the_transcribed_loop` on every sequence. The implementer's own
  mutations (counter never stops; the permanent branch on greedy) are in-test and also in file.
- **The LC3 score identity and the role of truncation.** Without truncation the bound is below
  1e-12 (tested). The default bounds give a bound above 0.05 SD (tested), which justifies
  declaring (0.01, 0.99).
- **The mixture formula against the pilot.** At the point readings (p 0.696, b 3.55) the
  formula reads 1.29 against the cell's 1.36 (the test allows ±0.15).
- **Budget.** About 3 CPU-h of fits and about 6 CPU-h with the harness, under the plan's 10.
  This matches my estimate from the pilot: 55 min at 2 processes for 2,000 draws per stream.
- **Compatibility and docstrings.** No migration code and no aliases. New docstrings use
  numpydoc `name : type`.

## Runner commands

```bash
cd <cleverly-tmle checkout at the pushed commit>
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python tests/canonical/option_patience/regenerate.py --output /path/outside/repo/op-run-1 --jobs 16
```

- **Before the run:** apply m1, push, and run under the run guard, which needs a clean tree with
  HEAD equal to its upstream.
- **Outputs:** the artifacts, `manifest.json` and `run.log` are written to `--output` and then
  copied into `tests/canonical/option_patience/`. Commit all of them.
- **Resume:** run again with a new empty `--output`. `--fresh` discards the checkpoints.
- **Cost:** about 25 minutes at 16 jobs. There is no comparator.
- **Order:** rebase onto the other Fix-8 parts first. The `UNCOMMITTED_MODULES`,
  `clause-bindings.csv` and `property_differential.py` edits are likely to conflict.
