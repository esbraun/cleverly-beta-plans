# Fix-6 pre-queue design review

Reviewed at cleverly-tmle `5ccba0ba` (branch `claude/project-thread-f0dx8m`, clean tree), against
plan revs 2.1 to 2.5, `plan-review.md`, the pilot summaries and rows (`pilot/`, `pilot/ext/`,
`pilot/first200/`), `guide/studies.md` and `guide/science.md`. Probes and scripts are in this
directory (`merged.py`, `lvl.py`, `dbl.py`, `dblB.py`, `dblC.py`, `slope.py`, `truths.py`,
`probe_bw.py`, `codecheck.py`). The three Fix-6 test files pass (91 tests, 9 s).

## Verdict

**Queue after fixes.** `drtmle-foldwise-n1500` and `multi-arm-drtmle-foldwise` can be queued as
they are. `stratified-drtmle-foldwise` needs one declaration fix first (B1). As declared, its 12
gated `treatment_correct` rung rows pass together with probability about 0.11 when the estimator
behaves as the pilot shows. Each red is forced to read `defect suspect`, so the X8 acceptance
fails about 89% of the time for a reason the plan calls finite-sample. The fix changes the
declaration and needs a plan-review ruling.

Counts: 1 blocker, 2 should-fix, 5 nits.

## Gated cells

Pass probability means the predictive probability that the cell passes when the estimator is
correct (second-order hypothesis for the slopes, as rev 2.5 rules). "code" is the value the
record's sizing rule returns. "indep." is my own recomputation.

| record | cell | R | pass probability | control power | smallest cell |
| --- | --- | --- | --- | --- | --- |
| n1500 | primary `both_correct` (ate, ey0, ey1) | 2,000 | 0.979 code; lowest coverage 0.937, CP floor met with margin | n/a | n = 1,500, 10 folds: 150 per held-out fold, about 1,350 per training slab |
| n1500 | `double_robustness/outcome_correct` | 5,600 | about 1.000 (z = 0.004) | n/a; pooled RM18 cell red on the same draws | as above |
| n1500 | `double_robustness/treatment_correct` | 5,600 | 0.975 code (both cells); 0.974 indep. (z = 0.149 ± 0.032, needs ẑ ≤ 0.216) | witness: fold-wise minus pooled 0.026 (about 1 SD) against a 1e-3 floor; pooled refit reproduces committed RM18 estimate to 1e-10 | as above |
| n1500 | family | | 0.954 code | | |
| multi-arm | primary, 9 rows (RR/OR on log scale) | 1,200 | 0.990 code | n/a | n = 2,000, 5 folds; min g(a\|W) = 0.050 over 1e6 draws (bound 0.025) |
| multi-arm | `double_robustness/outcome_correct` (ATE medium vs high, n = 1,000) | 800 | 0.997 code | n/a | n = 1,000 |
| multi-arm | family | | 0.987 code | | |
| stratified | primary, 9 sized rows | 4,000 | 0.957 code | n/a | V = 2: 400 rows at n = 2,000 (about 164 treated), 40 per held-out fold, 360 per training slab |
| stratified | primary `ey[1][V=2]` (excluded, expected finite-sample) | 4,000 | clean 0.60 code / 0.58 indep.; finite-sample 0.00; defect suspect 0.40 to 0.42 | n/a | as above |
| stratified | slope, marginal ATE | 6,000 / 800 / 6,000 | 1.000 indep. | first-order truth reads `consistent` with P = 0.005 | as above |
| stratified | slope, `v1` | same | 0.974 indep. (joint with marginal: 0.962 code, 0.974 indep.; 0.79 on the raw pilot values, accepted by rev 2.5) | first-order truth: 0.005 | |
| stratified | `both_wrong` slopes (marginal, `v1`) | 400 per rung | 1.000 code; indep.: z = 10.1 and 5.8 at n = 2,000, slope SD about 0.006 against the 0.5 margin | (this is the control) power to fail to contract about 1.000 | |
| stratified | 12 `treatment_correct` rung rows (coverage and SE ratio, read at 800) | 800 each | **0.10 to 0.12 jointly** (indep.; never computed by the code). Worst rows: marginal n = 2,000 0.49; `v2` n = 2,000 0.59; `v0` n = 2,000 0.68; `v0` n = 4,000 0.81; `v0` n = 8,000 0.85 | n/a | as above |

Chance of at least one false red across all gated cells: about 0.94 as declared (0.954 × 0.987 ×
0.957 × 0.60 × 0.11 × 0.962 ≈ 0.06 all-green). Leaving out the declared `ey[1][V=2]` row it is
about 0.91. If B1 is fixed so the rung rows pass at 0.95 or more, it falls to about 0.13 plus
`ey[1][V=2]`'s 0.40.

## What was checked and holds

- **Truths.** Recomputed with my own quadrature: binary paper law `ate` 0.0380264273 (code
  matches to 4e-16). All seven stratified truths, the marginal included, match to ≤ 2e-15
  (Gauss-Legendre, 400 nodes). The six multi-arm arm means and contrasts, computed by 1-D
  Gauss-Hermite on the 0.7-SD linear index, match the code's 2^18-point QMC to ≤ 1e-7 (about
  1e-5 SD, negligible). Estimands are well defined. The marginal is the declared `P(V)` mixture.
- **Positivity.** Stratified true g lies in [0.083, 0.917] against bounds (0.01, 0.99). Binary g
  lies in [0.12, 0.88]. Multi-arm min g is 0.050 against 0.025.
- **Pairing.** The design tests pin frame equality on two replicates for unit B (RM18 offsets
  11,000 and 12,000), unit M primary and cell, the unit S primary, and the ladder's
  `treatment_correct` n = 2,000 rung against `x8._draw`. Each stream also continues past the
  registered budget. All pass. The other rungs draw fresh, disjoint streams.
- **Fold-wise witness.** `test_unit_b_foldwise_fit_is_a_nonzero_witness_against_the_registered_pooled_estimate`
  has teeth. A study wired pooled would read a difference of about 1e-16 against the 1e-3 floor.
  A study on the wrong draw would miss the committed RM18 estimate by far more than 1e-10.
- **Slope gate.** Under a first-order truth (constant standardized bias) the gate reads
  `consistent` with P = 0.001 jointly (`slope.py`), so it is not vacuous. The rev 2.5 pool is
  computed as the plan says (`second_order_pool`: weights top.R and low.R/0.25, pooled R 3,000;
  marginal 0.2461, `v1` 0.1454). `Rule` draws every row of one fit jointly through the influence
  covariance. My budget recomputations agree (unit B cell 0.974 against 0.975; slopes 0.974
  against 0.962).
- **Control.** A fold-wise `both_wrong` was never piloted, so I probed four fits
  (`probe_bw.py`, fresh probe label). At n = 2,000 they took 3.5 to 9.5 s with ATE errors 0.17 to
  0.30; at n = 8,000, 5.5 s. No failures or warnings. Costing them at `treatment_correct` speed
  is conservative.
- **Declaration.** `RM18_ACCEPTANCE` and `X8_ACCEPTANCE` match the accepted texts (tests pin both).
  Every record has `publication_policy="gated"`, a declared red reading and failure bound 0.01.
  Property rows carry `estimate`, `std_error`, `truth` and `covered`, which is enough to rebuild
  identity-scale bounds. The unit M cell is an ATE, so the identity scale is right there.
- **Runability.** `publish_run` copies every artifact and the manifest before re-raising a gated
  failure (`tests/canonical/declared_run.py:131-152`). `_regenerate` checks the gates only after
  `write_manifest` (`tests/canonical/regenerate.py:2577-2690`), so a red `ey[1][V=2]` cannot stop
  the run early. Replicates are checkpointed one by one under
  `~/.cache/cleverly/runs/<slug>/<key12>/checkpoints`, kept for declared runs, and reused when the
  same command runs again at the same commit with a new empty `--output`.
  `python -m tests.canonical.<dir>.regenerate --output <dir> --jobs N` reaches `declared()`
  correctly for all three records.

## Findings

### B1 (blocker). The stratified rung rows fail about 89% of the time when the estimator is correct, and every such red reads `defect suspect`

Changes the declaration: **yes**, and it needs a plan-review ruling.

**Evidence.**

- Each `treatment_correct` rung row is gated and passes only when `clean`: CP lower bound ≥ 0.90
  and the SE-ratio interval inside [0.8, 1.2] (`stratified_drtmle_foldwise_ladder.py:208-216`,
  `:521-527`). It is read on its first 800 replications (`VERDICT_REPLICATES = 800`, `:236`;
  `at_verdict_budget`).
- The X8 acceptance needs no rung row to be a `defect suspect` (`x8_acceptance`, `:579-586`).
- At R = 800 the 99% CP lower bound reaches 0.90 only at x ≥ 742 (0.9275). The interval contains
  0.95 only for x in [743, 775]. So **any coverage-floor red at R = 800 has its upper end below
  0.95**, the finite-sample clause cannot hold, and the row reads `defect suspect` (`lvl.py`).
- The merged pilot puts the n = 2,000 rung's coverage at 0.927 (marginal, z = 0.51), 0.933 (`v0`)
  and 0.930 (`v2`), on 600 replications. That is the coverage the bias itself implies: z = 0.5
  gives 0.921 at SE ratio 1. At n = 8,000, `v0` reads 0.940.
- A double bootstrap of the pilot rows (`dbl.py`) gives P(all 12 clean) = 0.10, and
  P(no defect suspect) is the same 0.10. Per-row pass probabilities are in the table.
- The ladder's sizing sizes only the slope half-width and the control (`planned_outer_budget`,
  `planned_control_budget`). No code computes the rung rows' pass probability, so the rule's
  "0.95 when nothing is wrong" does not cover them.
- This contradicts the plan's own reading. Plan §5 says "A red level row with a second-order slope
  is a finite-sample limit and goes to `X8-drtmle-one-sided-bias`". Plan §2.2 says a first-order
  term shows as SE miscalibration, not as coverage loss from a published bias. Gating coverage at
  z ≈ 0.5 gates the bias that rev 2.2 says is published and not gated.

**Smallest fixes, for the ruling to choose from.**

1. Gate the rung rows on the SE ratio under the finite-sample rule, and publish coverage beside
   the coverage implied by the row's own bias and SE ratio. This changes "SE-ratio or coverage
   row" in the X8 text to "SE-ratio row". I recommend this one: it matches §2.2 and the §5
   reading.
2. Keep the X8 text. Read the rung rows on the full outer budgets (6,000), raise the middle rung,
   and add all 12 rows to a joint sizing rule. My estimate is 0.57 at 6,000/800/6,000 and 0.86 at
   6,000/2,400/6,000 (`dblB.py`). That is still short of 0.95, because the n = 2,000 marginal
   coverage (0.927 ± 0.011) sits close to the floor whatever R is. The middle rung costs about
   +6 to +12 CPU-hours.
3. Keep the text, but declare before the run that "coverage consistent with 0.95" means
   consistent with the coverage the row's own measured bias and SE ratio imply.

### S1 (should-fix). The finite-sample route for `ey[1][V=2]` cannot be reached at R = 4,000

Changes the declaration: **yes**.

**Evidence.**

- `small_stratum_reading` needs the SE-ratio interval to contain 1
  (`stratified_drtmle_foldwise.py:114-141`).
- The fold-wise pilot's SE ratio for this row is 0.905. Its 99% interval, [0.854, 0.956], already
  excludes 1 at R = 1,000. At 4,000 the half-width is about 0.025.
- The double bootstrap (`dbl.py`) gives clean 0.58, finite-sample 0.00 and defect suspect 0.42.
  The rule itself gives the coverage clause 0.60 at 4,000.
- The docstring's "no budget makes it pass" (`:33-35`) is the pooled reading (coverage 0.900,
  SE ratio 0.939 with interval [0.881, 1.008] at R = 800). Fold-wise, the pilot reads coverage
  0.914, which gives pass 0.60 at 4,000 and 0.73 at 8,000.
- The exclusion is still justified: R-d would set the row aside, since 0.73 is below 0.80 and no
  acceptance text reads the row. R-d says such a row is "named in the declaration with its
  predictive pass at the 8,000 ceiling", and the declaration does not give that number.

**Smallest fix.** Name the 0.73 ceiling pass and the 0.40 red probability. Then either declare
honestly that a red reads `defect suspect` and is diagnosed under Fix-3's
`X8-drtmle-small-stratum`, or get a ruling for a reading against the pooled SE ratio, such as
reading the row on its 800 paired draws.

### S2 (should-fix). Finite-sample owners are not named

Changes the declaration: **yes** (docstrings and the reading only).

Plan §2.4 routes "any other [finite-sample red] to a new owner named in the declaration". Plan §5
routes a red level row with a second-order slope to `X8-drtmle-one-sided-bias`. The declarations
fall short of both:

- The ladder's `finite-sample` rung reading has no owner at all.
- The unit M docstring promises "an owner named in the declaration" and names none.
- Unit S says any other red primary row is a defect suspect. That is stricter than the plan, which
  is acceptable, but it should be stated as the ruling.

**Fix.** Name the owner, or write "none: defect suspect", in each record.

### N1 (nit). The unit B "published" displacement is never computed

Changes the declaration: wording only.

`drtmle_foldwise_n1500.py:17-18` and `:32` say the pooled-minus-fold-wise displacement is
published. Nothing writes it: there is no property artifact, and the code only notes that a reader
can pair the two parquets. Either add a small artifact or reword to "computable from the two
committed `property-replicates.parquet`".

### N2 (nit). The ladder sizing does not check the upper-end clause

Changes the declaration: no.

`ladder_resolution_pass` checks only half-width ≤ 0.25, not upper end < -1/2. Under the
second-order plan the difference is about 0.001 (0.975 against 0.974), so a sentence saying so is
enough.

### N3 (nit). The sizing rule's coverage floor uses Wald, the verdict uses exact CP

Changes the declaration: no.

The threshold gap is about 0.003 at R = 800 and about 0.0005 at 4,000. No declared budget moves.

### N4 (nit). Cost in the brief

Changes the declaration: no.

- The stratified record is a single declared run of 63.1 CPU-hours (primary 8.4 plus ladder
  54.7). That is about 15.8 h on 4 cores, not 14 h, and still under the plan's 20-hour split
  threshold. The pilot seconds were measured under 4-way contention: 12.0 s mean and 32 s max at
  n = 2,000; 16.1 s mean and 46 s max at n = 8,000.
- Units B and M together cost 8.4 CPU-hours, not the "about 3" in plan §5.
- The brief should also warn that a gated red exits non-zero *after* the copy, so the runner
  still commits the copied files.

### N5 (nit). The control is far larger than it needs to be

Changes the declaration: no.

The `both_wrong` control fails to contract with probability 1.000 already at 400 per rung, where
its slope SD is about 0.006 against a 0.5 margin. The cost is about 4.7 CPU-hours. It can stay as
it is.
