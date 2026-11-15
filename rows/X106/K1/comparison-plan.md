# X106 part K1 comparison plan

**Rev 3, 2026-11-15 00:45Z (before any pilot).** Part K6's cleverly-tmle PR #692 lands the
same multiply-and-add rewrite of the Mammen fill as K1c part 2, bitwise. K1 therefore splits:
K1a goes in its own PR from `claude/project-thread-bhbvsj`; K1c keeps only part 1 (the raw-word
draw `_uint32_words`), rebased on main after #692 merges, in a second PR from
`claude/x106-k1c`, and its baseline arm is that main commit (not `claude/x106-k1a-only`). From
the stage-0 per-block kernels (`stage0/records.jsonl` line 8: `integers` 8.8 ms, `random_raw`
4.2 ms, multiply-add 4.6 ms; matmul with abs/max about 6 ms per block, design review 1), the
expected band-stage ratio after #692 is about 1.28. The K1c limits are re-declared now, before
any K1c run: K1c-A `bands` lower bound at least 1.15, K1c-F `fit` lower bound at least 1.08; the
withdrawal rule is unchanged. Everything else in the K1c sections stands except part 2, which
#692 owns.

Rev 2.1, 2026-11-15 (cloud thread "Trim point TMLE copies and share nuisances"). Rev 2.1 adopts
the minors of [design review 2](design-review-2.md) (both components READY; findings 19 to 25).
Rev 2 adopts
every finding of [design review 1](design-review.md) (K1a REVISE, K1c REVISE; 5 majors, 9
minors, 4 nits); finding numbers are cited where each change lands. Rev 2 also changes K1c's
kernel (a second stage-0 measurement, recorded before any pilot; see K1c).

Plan: `rows/X106/plan.md` rev 3, section 3.11 (K1) and the 3.13 rows "point TMLE arm-design
copies, stage profiles", "shared nuisance state across ATT/ATC/RR/OR/PAR/PAF" and "score
accumulation". Procedure: `external-review/scaling-assessment-2026-11-14/review-procedure.md`.
Worked example: `rows/X106/A/`.

Owner (implementation and implementation review): this thread; the implementation review is an
Opus medium subagent independent of the implementer's context. Baseline: cleverly-tmle main
`b2cc2573` (merge of #691), re-pinned to the branch point when the PR opens. Candidate: branch
`claude/project-thread-bhbvsj`. A third arm, branch `claude/x106-k1a-only` (`d463f38b`, K1a
alone on the baseline), is K1c's baseline, so the K1c cells measure K1c alone (13). Evidence:
`rows/X106/K1/evidence/<date>/`. Machine: the assessment's cloud class (4-core quota, 16 GiB,
thread variables at 1), recorded in `environment.json`. Neither component has a cache, so every
run is cold and no warm/cache-hit case exists (18).

## Stage 0: the profile this plan rests on

K1 is profile-first (plan 3.11). Stage 0 ran on this container at `b2cc2573` with the
assessment's point fixture, reproduced inline in the scripts (the law and settings of
`estimators/probe.py` case `point_tmle`: seed 20261114, standard-normal covariates, binary `A`
and `Y`, `GLM(family='binomial')` outcome, `LogisticRegression(max_iter=1000)` treatment,
`n_folds=3`, `random_state=20261114`) (12). The scripts are in `evidence/2026-11-15/stage0/`;
the table's runs are rerun there with their records and `environment.json` before the first
pilot (12), and any figure the rerun does not reproduce within 10% is corrected here.

| fit | n | `simultaneous` | fit seconds | note |
| --- | ---: | --- | ---: | --- |
| `ate` | 1m | default (on) | 3.76 | one target: the band is the normal quantile, no draws |
| 7 targets `ate, att, atc, ey0, ey1, rr, or` | 1m | default (on) | 120.5 | |
| `ate` | 1m | off | 3.77 | |
| 7 targets | 1m | off | 4.51 | |
| 10 targets (the 7 plus `par, paf, ey_obs`) | 1m | off | 4.70 | |
| `ate, att` | 100k | on | 9.90 | profiled: 9.31 s in `simultaneous_bands`, of it 8.04 s in `_fill_multipliers` (250 blocks of 40 x 100k) and 1.27 s in `_two_point_statistics` itself (matmul, abs, max) |
| any single target | 100k | on | 0.35 to 0.40 | |

Memory (`tracemalloc`, absolute within `fit`, bands off, `ate`): 418 MiB at 1m, p = 4; 899 MiB
at 300k, p = 50. The design review measured the phases: the fit's peak is inside the outcome
regression's `cross_fit_companion` call in all of 1m/p = 4, 300k/p = 50 and 20k/p = 50, and the
two counterfactual designs are 76, 233 and 15.6 MiB of it.

What the profile says about each plan 3.11 K1 item:

1. **Shared nuisance state across targets: already shared.** One and ten targets both make 2
   `cross_fit_companion` and 6 `fit_on_rows` calls (design review), and ten targets cost 0.93 s
   more than one at 1m with bands off. No change; "assessed, already shared".
2. **The multi-target cost is the simultaneous band**: `10,000 x n` Mammen multipliers
   (`inference/multiplier.py:604-639`), 96% of the 1m seven-target fit. Fewer draws or Gaussian
   multipliers are analysis changes (plan 1.2). Component K1c works on the draw kernel.
3. **Arm-design copies: real, linear in keys x p.** Component K1a.
4. **Controlled direct effect: no guard (11).** `check_level` admits only 0.0 and 1.0
   (`direct_effect.py:308-323`) and `TMLE.fit` with an intermediate uses `levels = (0.0, 1.0)`
   (`tmle.py:1840`), so a CDE fit has at most `2K` counterfactual designs, the same order as a
   `K`-arm fit, which carries no guard. The predictions are already batched in one fold pass
   (`_nuisance.py:2664-2701`). After K1a the `2K` designs are no longer held whole; the remaining
   cost is `2K` prediction vectors, the result itself. Plan 3.11's 2.1 guard on the arm-by-level
   design is therefore not added; this deviation is recorded in `plan.md` 3.11 by this rev's PR.
5. **Stage records** are taken in the harness, not added to the API (part I owns the planned-fit
   API). Wrapped (13): `_nuisance.fit_on_rows` (training), `_nuisance.predict_mean` and
   `_nuisance.predict_probabilities` (prediction), `TMLE._retarget_detailed` (targeting) and
   `cleverly.estimators.tmle.simultaneous_bands` (bands, patched where `tmle.py:227` imports it).
   Timers sum per fit and are reported per stage; the stage records run in separate profiling
   runs, never in timed acceptance runs.
6. **Score accumulation: below practical threshold (12).** Threshold: a component is worth a
   change only if it could save at least 10% of the public fit. Targeting took 0.07 s of a
   0.38 s single-target 100k fit (18%, of which score accumulation is a part, beside the
   Newton steps and loss evaluations); at 1m ten targets add 0.93 s over one (20% of 4.70 s),
   about 0.1 s per target, all of targeting included. The accumulation is a few NumPy reductions
   over `n` per iteration; no library or native route removes the reductions, so the saving
   available is a fraction of that share, below 10%. No change.

Part F's shared nuisance report (`validation/nuisance.py`, F4, merged in #686) is not touched:
K1 changes no report code, and the report reads the fitted nuisance vectors, which K1a leaves
bitwise unchanged.

## Entry points and consumers (14)

- **K1a** reaches `TMLE.fit` (binary and `K`-arm treatments, per-row categorical policies,
  continuous-dose policy shifts, data-tuned caps' probe doses, intermediates, learned rules,
  continuous MSMs, missing outcomes), `DoseResponseTMLE` (quadrature nodes), `DRTMLE` with
  `reduced_crossfit="foldwise"` (`fit_inner_designs`) and `AdaptiveIPTW` (`fit_fold_mechanisms`),
  plus every facade route to them. Excluded and unchanged: vector treatments (below), CTMLE's own
  designs (`ctmle.py:3409`, `:4767`), the longitudinal, density and sensitivity callers of
  `predict_designs`.
- **K1c** reaches every Mammen band through `multiplier_critical_value`: TMLE
  `simultaneous_bands`, `effect_curves.py:416`, dose response, conditional contrasts and every
  other caller. Rademacher and Gaussian bands are unchanged.

## Components

Both components are **E, bitwise**. A component whose witnesses show any non-bitwise output is
withdrawn from K1, not relabelled. Neither moves a study (plan 2.4).

### K1a: counterfactual designs built per fold

**Change.** `CausalData.counterfactual_rows(value, intermediate_value=)` runs the same validation
as `counterfactual_design` (shared private `_counterfactual_blocks`) and returns a `RowDesign`
holding the encoded treatment block (`n x (K-1)`, or the dose with its atom indicators), a
reference to the data's covariates and the level. `RowDesign.rows(index)` returns
`np.hstack([treatment[index], covariates[index], level column])`, and `rows(None)` the same
`np.hstack` over whole blocks that `counterfactual_design` makes. `cross_fit_companion` reads a
design through one helper, `_design_rows(design, rows)`, in `predict_all`, in its stacked branch
and in `_companion_matrix`.

**Key families and read sites (1).**

| key family | built at | read at | route |
| --- | --- | --- | --- |
| arm, `(arm, level)` | `fit_nuisances` `designs` loop | `predict_all` | per fold |
| policy shift (continuous dose, per-row categorical) | same loop | `predict_all` | per fold |
| continuous MSM arm | same loop | `predict_all` | per fold |
| dose-response node | same loop | stacked branch of `predict_all` | per fold, stacked; whole once at `cross_fit=False` |
| probe dose (`probe:{key}`) | `fit_nuisances` probes | `predict_all` | per fold |
| mechanism arm and shift (missingness, intermediate, `fit_fold_mechanisms`) | `_mechanism_designs` | `predict_all` | per fold; vector treatments whole |
| DR-TMLE foldwise | `fit_inner_designs` | `predict_all` and the companion slice `_design_rows(design, own)` | per fold and per `own` slice |
| plug-in rule companions | `fit_nuisances`, `fold_plug_in_rules` | `_companion_matrix`, every row, every fold | **whole, built once** (every fold reads every row, so a per-fold build would only add `K` copies) |
| companion data (`companion.counterfactual_design`) | `fit_nuisances` | `_companion_matrix` | **whole, unchanged** (an external sample of `m` rows read whole by every fold) |
| observed design | `treatment_design` | training and `predict_all` | **whole, unchanged** (the training design) |

**Vector treatments stay whole (7).** `counterfactual_rows` returns the full
`counterfactual_design` for a vector treatment: `component_design` validates against the whole
sample, and the source-text mutation tests `test_point_vector_mutations` (M4) and
`test_point_vector_coarsened` (MC1-MC3) read whole arrays and the line
`designs[_arm_key(code)] = data.counterfactual_design(policy_set.shifted[:, index])` in
`_mechanism_designs`, which is kept on the vector branch.

**Why bitwise, layout included (2).** Every block is row-wise, so the values match. A learner's
prediction can depend on memory order (the review found `LinearRegression` and
`LogisticRegression` non-bitwise between C and F input), so layout must match too. `from_frame`
stores covariates F-ordered: the full binary design is F-contiguous and its fold slice
`full[rows]` C-contiguous; `rows(index)` is C-contiguous, and `rows(None)` repeats today's
`np.hstack` and so today's order. The witnesses compare bytes, dtype, shape and the C/F flags
against today's arrays.

**Refusal order (6).** `counterfactual_rows` is called at exactly the call sites that called
`counterfactual_design`, so a bad value is refused at the same point as today (for the outcome
designs, after the treatment and mechanism fits) with the same class and message.

**Existing guard (1).** `DoseResponseTMLE._preflight_memory` (`dose_response.py:735-746`, fixed
4 GiB `NODE_MEMORY_BUDGET`) counts one full design per node. Under plan 2.1 R2 K1 leaves it
unchanged, so its refusals are unchanged; it now overstates the designs' share. Part D (D3 owns
that guard) is told through `rows/X106/progress.md`.

**Process pools (17).** joblib memmaps large argument arrays, so today each design is one memmap
dump; after K1a it is the covariates and the small per-key blocks. Not measured; no claim.

**Expected effect.** Removes the counterfactual designs held through the outcome fit (two keys
for a binary ATE, `2K` with an intermediate, `K` for `K` arms) and adds one fold's rows of one
design at a time during prediction. Predicted: 233 MiB of 899 at 300k/p = 50; 76 MiB of 418 at
1m/p = 4. What remains: the observed design, the stored covariates, the training slice and the
learner's own copies. Added work: a fold-slice build per key, the same bytes today's `full[rows]`
copies, so no added time on the cross-fitted path; at `cross_fit=False` one whole build per key,
as today.

### K1c: Mammen fill from raw generator words, written in place

**Change (rev 2).** Two parts, both in `_fill_multipliers(kind="mammen")`:

1. `_uint32_words(rng, shape)`: when `type(rng.bit_generator) is np.random.PCG64` exactly,
   `sys.byteorder == "little"`, no half word is buffered (`state["has_uint32"] == 0`) and the
   count is even, read `random_raw(count // 2).view(np.uint32)`; otherwise call
   `rng.integers(0, 2**32, shape, dtype=np.uint32)` (15).
2. Replace the fill-then-masked-copy (`np.copyto(out, high); np.copyto(out, low, where=flags)`)
   by `np.multiply(flags, step, out=out); out += high` with `step = low - high`. Exact: a
   cleared flag gives `high + (-0.0) = high`, a set one `high + step`, which rounds to `low`
   (asserted at import), so the buffer holds the same two values bit for bit.

**Why rev 2 changes the kernel (5).** Rev 1 replaced only the draw and expected about 1.2x; the
design review measured 1.117x on `multiplier_critical_value` at 100k, too close to the 1.10
limit. A second stage-0 measurement (before any pilot, recorded in `stage0/fill_kernels.py`)
found the masked `copyto` is the larger cost: per 40 x 100k block, 23.8 ms for the two `copyto`
against 4.8 ms for multiply-and-add, with the raw draw 4.8 ms against about 8 ms for
`integers`. One 100k seven-target fit ran 11.02 s at baseline and 4.89 s with both parts, with
identical result digests (`stage0/quick-records.jsonl`; the record list is in
`stage0/README.md`) (22). What remains: the `10,000 x n` draws, one compare, two buffer passes
and the matmul.

**Why bitwise.** For full-range `uint32`, `Generator.integers` returns `next_uint32` draws, and
PCG64's `next_uint32` returns the low then the high half of each 64-bit output: the
little-endian `uint32` view of `random_raw`. After the fill the generator draws the same next
values on both routes; the state's `uinteger` slot can differ, and is never read while
`has_uint32 == 0` (3). An odd count, a buffered half, another bit generator or a big-endian
machine takes `integers`. A default band's blocks are multiples of four rows, so every block of
a default band takes the fast route; a band whose `n_replicates` and row count are both odd takes
`integers` on its last block only (16). By induction over blocks the whole band is bitwise.

**Rejected alternatives**: a lookup gather `np.take(lut, flags.view(uint8), out=)` (31.5 ms per
fill, slower); folding the affine form into the matmul (`high * colsum + step * (flags @
centred)`, not bitwise, since centred column sums are not exactly zero); `numba` or a native
kernel (a new dependency; the procedure's gate is not met).

**Withdrawal rule (5).** If the K1c-A pilot ratio is at or below its threshold, or the 2.2 rule
asks for more than 30 pairs, K1c is withdrawn from the PR and recorded as "assessed, below
practical threshold", as A3b was in part A.

## Harness (13)

`rows/X106/K1/evidence/<date>/` copies part A's `drive.py`, `child.py` and `stats.py` and keeps
their rules: fresh subprocess per run with `PYTHONPATH=<arm worktree>/src`, `cleverly.__file__`
and the worktree's `git rev-parse HEAD` recorded and checked, a per-component sentinel (the
code-object hash of `cross_fit_companion` for K1a and of `_fill_multipliers` for K1c) whose two
arm values must differ and whose run value must equal its arm's, seeded arm order per pair, 20 ms
process-tree RSS polling, a 12 GiB parent guard, flushed stage markers, every attempt kept,
budget stops censored. Arms: K1a cells compare `b2cc2573` with the candidate head; K1c cells
compare `claude/x106-k1a-only` with the candidate head. Budgets: 600 s per subprocess at 1m and
for every band cell, 300 s at 300k, 120 s otherwise. Timed stages: `fixture`, `fit`, and for K1c
`bands` (the patched `simultaneous_bands`, a single wrapper whose cost is one call). Each run
writes a digest of every estimate's `psi`, variance and influence curve and the bands, and the
pair must match.

**Memory metric (10).** The M cells use the absolute `tracemalloc` peak of `fit`, which is
deterministic and isolates NumPy's allocations, where plan 2.2 names peak RSS; whole-process
peak RSS from separate untraced runs is reported beside each M cell. Three traced runs per arm;
the cell is judged on the candidate's largest peak against the baseline's smallest, and a spread
above 1 MiB within an arm is reported.

## Cells, counts and limits (fixed now)

Plan 2.2 counts: a 5-pair pilot per timed cell, pilot pairs set `n` and do not count toward it,
`n` from the 2.2 formula (at least 7, REVISE above 30), acceptance on the lower 95% bound of the
mean paired log ratio (baseline over candidate), nonregression on the upper 95% bound
(candidate over baseline).

| id | component | fixture | metric | limit |
| --- | --- | --- | --- | --- |
| K1a-M1 | K1a | 300k, p = 50, `ate`, bands off | `tracemalloc` peak of `fit` (run rule above) | reduced by at least 150 MiB and at least 15% |
| K1a-M2 | K1a | 1m, p = 4, `ate`, bands off | as M1 | reduced by at least 50 MiB |
| K1a-M3 | K1a | 100k, p = 20, four arms, default point estimands, bands off | as M1 | reduced by at least `0.8 x` the predicted `K x n x p x 8` (19) |
| K1a-M4 | K1a | 100k, p = 20, binary intermediate (both levels) | as M1 | reduced by at least `0.8 x` the predicted `2K x n x (p + 1) x 8` (19) |
| K1a-T1 | K1a | 100k, p = 4, `ate`, bands off | `fit` wall ratio | upper bound at most 1.10 (0.05 s floor) |
| K1a-T2 | K1a | 300k, p = 50, `ate`, bands off | `fit` wall ratio; peak RSS beside it | upper bound at most 1.10 |
| K1a-T3 | K1a | 100k, p = 20, `cross_fit=False`, `ate` | `fit` wall | 3 descriptive pairs (9) |
| K1a-S | K1a | 10k, p = 4, `ate`, bands off | `fit` wall ratio; incremental RSS | plan 2.2 small-data limits |
| K1c-A | K1c | 100k, p = 4, seven targets, bands on | `bands` stage wall ratio | lower bound at least 1.5 |
| K1c-F | K1c | 100k, the same fit | `fit` wall ratio | lower bound at least 1.3 |
| K1c-L | K1c | 1m, the same fit | `bands` and `fit` wall | 3 descriptive pairs |
| K1c-S | K1c | 10k, the same fit | `fit` wall ratio | plan 2.2 small-data limits |

The rule-companion path keeps today's whole designs (built once rather than aliased: one
`n x width` copy per arm and level, the bytes today's fit already held), so it gets no timing
cell (9). K1a's p = 20 fixtures use the same law with 16 more independent standard-normal columns;
the four-arm fixture draws `A` from a multinomial logit in `W1, W2` (coefficients fixed in the
harness) and `Y` with arm effects `0, 0.3, 0.5, 0.7`; the intermediate fixture draws `Z`
Bernoulli(`expit(-0.2 + 0.6 A + 0.3 W1)`) and `Y` with a `0.4 Z` term, and fits
`TMLE(..., intermediate_learner=LogisticRegression(max_iter=1000)).fit(..., intermediate="Z")`.
Predicted sizes are computed in the harness and printed before the run. A `RowDesign` keeps
each key's treatment block, so only the covariate and level columns count toward the predicted
reduction (19). A cell whose measured value misses its limit is REVISE for that cell, not re-thresholded.

## Witnesses (fast suite)

K1a (`tests/unit/test_counterfactual_row_designs.py`):

- `rows(index)` against `counterfactual_design(...)[index]` and `rows(None)` against the whole
  design: bytes, dtype, shape and C/F flags (2), for a binary and a three-arm treatment, per-row
  categorical codes, a continuous dose with a declared atom (per-row shifted and fixed), and an
  intermediate level; rows empty, one, permuted, sorted, `arange(n)`. The covariates are held by
  reference, not copied.
- Whole-fit equality against the materialized route, in-process: a test switch patches
  `counterfactual_rows` back to `counterfactual_design`, and every float or integer array of
  every estimate and every `NuisanceEstimates` is compared by bytes. Fits (1): binary, single
  fold, three arms, intermediate, missing outcomes, `n_jobs=2` process pool, continuous-dose
  shift, data-tuned cap (probe keys), foldwise DR-TMLE (predict designs and companion slice),
  plug-in learned rule (rule companions), `AdaptiveIPTW` with missing outcomes
  (`fit_fold_mechanisms`), `DoseResponseTMLE` cross-fitted (stacked) and at `cross_fit=False`
  (stacked at `rows=None`). The continuous-MSM key is built by the same loop and the same
  fixed-dose call as a dose node, which the row witness and the dose-response fits cover.
- Refusals: unknown arm, wrong-length row array, a level without an intermediate column and a
  non-finite dose raise the same class and message from `counterfactual_rows` as from
  `counterfactual_design`.
- Each fit witness also counts `RowDesign.rows` calls and requires a positive count, so a
  rerouted path cannot pass trivially (the process-pool fit builds its rows in the workers and is
  exempt) (20). A plug-in learned rule with a binary intermediate is in the fit list (25).
- Routing: a spy on `cross_fit_companion` asserts the outcome regression receives the observed
  design as an array and every other key as a `RowDesign`.
- Mutation control (plan 2.3): `RowDesign.rows` patched to write the observed treatment block
  must move the binary fit's fingerprint.
- Memory guard (8): one test fits both routes in one process (20k, p = 50, binary `ate`,
  `LinearRegression`/`LogisticRegression`) and asserts the row route's `tracemalloc` peak is at
  least `0.6 x` the two counterfactual designs' bytes below the materialized route's. No recorded
  number, so floating library versions cannot move it.
- Existing tests that read these paths stay green unchanged: `test_point_vector_mutations.py`,
  `test_point_vector_coarsened.py`, `test_causal_data.py`, `test_drtmle_crossfit.py`,
  `test_learned_rule_stacked.py`, `test_exact_lookups_and_curve_order.py`.

K1c (`tests/unit/test_multiplier_words.py`):

- `_uint32_words` against `integers`, and the fill against a frozen copy of the earlier fill,
  for shapes `(4, 7)`, `(8, 100_001)`, `(256, 3)`, `(3, 3)`, `(1, 1)` and `(5, 0)`, three
  consecutive draws on one generator: bytes, then the generator's state without the `uinteger`
  slot while `has_uint32 == 0` (3), then the next `integers`, `random` and `uint8` draws.
- A buffered half word (after a one-element draw) and the `MT19937`, `Philox` and `SFC64`
  generators take the `integers` route and match.
- Fast route proven (4): with `default_rng` replaced by a `Generator` subclass that records
  `integers` calls, a default-shape band (`n = 1,000`, 400 replicates) makes no `integers` call.
- Mutation control (4): high-then-low halves give different multipliers from the frozen fill.
- `multiplier_critical_value` against the frozen fill, `repr`-equal, for `n` in {999, 10,000},
  `n_replicates` in {7, 10,000}, with and without clusters.
- Existing pins stay green unchanged: `test_inference.py`
  (`test_filling_in_place_draws_what_allocating_drew`, the block-independence test) and
  `test_band_scale.py:229`.
- No CI timing guard: the work is the same count of draws.

## Study impact

None. Both components are bitwise on their witnesses, so no registered study's result can move
and none is regenerated (plan 2.4). K1 adds no option (no option-table row) and no guard (stage 0
item 4).

## Library and native decision

NumPy only, no new dependency. K1c uses the public `BitGenerator.random_raw` and documents the
equivalence it relies on, pinned by the witnesses on whatever NumPy CI resolves.

## Rollback

K1a: revert the call sites to `counterfactual_design` (the helper accepts arrays). K1c: one
branch in `_uint32_words` and two lines of the fill.
