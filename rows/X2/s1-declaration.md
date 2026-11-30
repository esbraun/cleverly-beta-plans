# X2 S1 `replicate-weight-tmle`: declaration

Plan rev 6, section 5.1. This is the declaration for the design review. No runner brief yet.

- **Declaration commit:** `88c9bd767` on `claude/project-thread-xe2yph` (cleverly-tmle), pushed.
- **Design-review revision:** `cf83f210d` (2026-11-30). It resolves every finding of
  design-review.md: B1, S1 to S3, and N1 to N4.
- **Design-review-2 revision:** `e24432a2b` (2026-11-30). It resolves every finding of
  design-review-2.md: B1, S1 to S3, and N1 to N3.
- **Design-review-3 revision:** `f38af531a` (2026-11-30). It resolves every finding of
  design-review-3.md (S1 to S3, N1 to N4). Config B keeps its fixed ensemble: the package
  default library cost 7 to 17 times as much per fit (X129; plans guide/studies.md, #1107).
- **Design-review-4 revision:** `82446c9cc` (2026-11-30). It resolves design-review-4.md:
  S1 and N1 to N4.
- **Design-review-5 revision:** `e259c9fb1` (2026-11-30). It resolves design-review-5.md: S1
  and N1.
- **Design-review-6 revision:** `da16ef672` (2026-11-30). Verdict: queue as is. It fixes N1
  (an in-band guard in `calibration_failure`) and N2 (the witness comment).
- **Pilot commit:** `283db93a3` (2026-11-30). The pilot keeps its finished keys and oracle chunks
  in its `--output` and resumes into it; `pilot-run.json` pins the arguments and the commit. The
  runner brief is `s1-pilot-brief.md`. The sections below describe this revision.
- **State:** declared, not sized. `PILOT_READ = False`, so a declared run refuses with "declared
  and not sized" until the pilot is read and the sizing is recomputed. Both
  `generate_property_rows` and the declared primary (`draw_and_fit` at 1,000) refuse.
- **Record:** `STUDY` in `tests/studies/replicate_weight_tmle.py`. It is gated, not registered,
  and declares no comparator (deviation 2 in progress.md). Seed 20260201, resampling seed
  2026020101, family `replicate_variance`.

## Files

| file | holds |
| --- | --- |
| `tests/studies/replicate_weight_laws.py` | the law, the levers, the truths, stratified and unstratified draws, oracle nuisances and curve, `Q_BOUND` |
| `tests/studies/replicate_weight_designs.py` | BRR (Hadamard), Fay (rho 0.5), JKn, JK1, Rao-Wu bootstrap (m_h = n_h - 1, 200 replicates), post-stratification |
| `tests/studies/replicate_weight_tmle.py` | arms, cells, controls, the oracle Monte Carlo, per-cell sizing, red reading, budget, record, primary phase |
| `tests/studies/replicate_weight_tmle_properties.py` | property rows, the `replicate_variance` rule, verdicts, differential hooks |
| `tests/studies/replicate_weight_tmle_pilot.py` | the pilot driver: levers, withheld rule, oracle Monte Carlo, plug-in centres, per-cell sizing, control power, timing |
| `tests/canonical/replicate_weight_tmle/regenerate.py` | declared-run driver with `--shard` and `--merge`; its docstring holds the red-cell reading |
| `tests/unit/test_replicate_weight_design.py` | fast-tier design test, 55 tests |
| `tests/unit/test_replicate_weight_shards.py` | fast-tier shard and merge test (stand-in fits, smoke and declared merges), 7 tests |
| shared | `UNCOMMITTED_MODULES` (test_method_evidence), `SYNTHETIC_MODULES` (property_differential), eleven witness rows in `clause-bindings.csv` |

## Law

Two PSUs per stratum (three in S3, 31 unstratified in U). The levers are `alpha=2.0`,
`sigma_c=1.2`, `gamma=0.8`, `beta=1.0` and `tau0=1.0`, and the truths are EY0 0.25, EY1 1.25 and ATE 1.
Selection depends on W1, so the unweighted fit is biased. The design test checks the lever targets
on oracle curves:

- the IID/replicate ratio is about 0.72;
- the cluster-IC/replicate ratio is about 1.15;
- the P unrecalibrated ratio is about 1.5.

On the 2-draw smoke the levers came out as:

- iid: 0.69 on A31 and 0.68 on B31;
- cluster: 1.52 on A31 and 1.25 on B31;
- P: 1.34.

## Cells and R

**Config B keeps its fixed ensemble, and the arm certifies no learner** (X129 Path B,
2026-11-29). Plans guide/studies.md (#1107) allows the default library in estimator studies but
does not require it. On the same cells, on the same machine, single-threaded, the package
default library costs 7 to 17 times as much per fit as the ensemble (see the timings), so the
ensemble is kept. Cross-fitting with 5 folds reduced to min(5, n_h) within strata, the declared
strata and `q_bounds` are unchanged. The rows key the configuration (in sample or
cross-fitted), never a learner, and no string in the record or its `CONFIGURATION` names a
learner class. Config A is the correctly specified arm. A_mis keeps its declared parametric
marker, which (R)'s learner rule reads.

| cell | layout | config | arms | R |
| --- | --- | --- | --- | --- |
| A15, A31, A63 | 15/31/63 strata x 2 | A (correctly specified, in sample) | (L) BRR, Fay, JKn, bootstrap; (R) BRR, Fay, JKn | 40,400 / 10,800 / 7,200 |
| B15, B31, B63 | 15/31/63 strata x 2 | B (cross-fitted, 5 folds, fixed ensemble) | (L) BRR, Fay, JKn, bootstrap | 8,000 / 9,200 / 6,800 |
| A31m | 31 x 2 | A_mis (drops W1) | (R) BRR, Fay, JKn; (L) under misspecification as a control | 41,600 |
| S3 | 10 x 3 | B | (L) JKn, bootstrap | 16,800 |
| U | 31 unstratified | B | (L) JK1, bootstrap | 11,600 |
| P | 31 x 2, post-stratified | B | (L) BRR, plus the not-recalibrated control | 10,400 |
| R0 | 31 x 2, no strata declared | B | (L) BRR, JKn, as a diagnostic | 3,200 |
| UW | 31 x 2 | unweighted | unweighted bias control | 2,000 |

The gated counts are `SIZED_REPLICATES`, provisional until the pilot. They are `size_cells` at
`PLANNED_CENTRES` and `PLANNED_CENTRE_SES` (0.004 on the A cells and A31m, 0.006 elsewhere,
the centre SEs the extended pilot is planned to reach). The pilot replaces both.

On cells of two PSUs per stratum (A15 to B63), the (L) Fay and JKn rows equal (L) BRR by the
linear identity (`IDENTITY_ARMS`, review N1). They are published, but they are not counted as
separate measurements. The two mutation controls are arithmetic witnesses.

Controls sit on A31 and B31, each paired with its arm:

The A31m refit-path control has a deliberate-mutation witness (design review 3, S3). On 12
draws the refit's learners are frozen to the full-sample fits. The (L)/(R) BRR ratio then reads
0.94 against 1.39 unmutated, and the control turns red.

| control | paired with | passes when |
| --- | --- | --- |
| IID | (L) BRR | below 0.8 |
| cluster-IC witness | (L) BRR | at least 1.05 |
| Fay with BRR constants | (L) Fay | below 0.8 |
| JKn with JK1 constants | (L) JKn | above 1.2 |
| Fay with (1 - rho) for (1 - rho)^2 | (L) Fay | below 0.8 |

Three more controls sit on their own cells:

- the P not-recalibrated control, paired with (L) BRR, passes above 1.2;
- on A31m, the (L) arm under misspecification (formerly a diagnostic), paired with (R) BRR,
  passes above 1.2. It witnesses the (R) refit path: if the refits did not move the variance,
  (R) would read the (L) ratio;
- the UW control passes when its bias is at least half an SD.

The Fay swap control (design review 2, S1) is a real design, `fay_with_one_minus_rho`: scale
1/(r(1 - rho)) with rscales 1. Its expected ratio is sqrt(1 - rho), about 0.71 at rho 0.5. Each
control's power is computed at the planned centres and re-checked on the committed pilot
(≥ 0.95).

Every arm's df was checked against the package's own value:

- BRR, Fay and JKn read 15, 31 and 63;
- S3 reads 20 and U reads 30;
- each bootstrap arm reads its nu_eff = 1/(1/df + 1/199).

There are ten gated cells, and R is sized per cell at each arm's SE-ratio centre (review B1):

- A correct arm does not centre at c4. The law's oracle ratio is about 0.972, 0.985 and 0.987
  at df 15, 31 and 63, and fitted arms move from there: (L) on A15 sits at about 0.957, and
  (R) JKn on A31m at about 0.952.
- **The band is not moved.** [0.93, 1.07] stays as declared. A centre of 0.95 is the
  estimator's finite-sample SE ratio and stays visible in the report.
- An arm's SD is the larger of two (`arm_sd`, review N4):
  - the formula sqrt(((kappa - 1)/4 + 1/(2 nu) + mc)/R);
  - the oracle Monte Carlo's influence SD over root R.
- Every pass is **predictive** (design review 2, B1): it carries the centre's own uncertainty.
  An arm's pass is Phi((1.07 - h - c)/tau) - Phi((0.93 + h - c)/tau), with h = 2.576 sd,
  tau = hypot(sd, se_c), c the plug-in centre and se_c its SE. The plug-in pass ignored se_c
  and overstated the pass of a cell whose centre sits near a band edge.
- `size_cells` gives each gated cell its own R:
  1. Step from 5,600 by 400 until the cell's predictive G0 pass reaches 0.90. The cell's pass
     is the product over its counted arms.
  2. Then, only if every cell is sized, step the cell with the largest gain in log pass per CPU
     second until the family false-red chance is at most 0.10 (`FAMILY_FALSE_RED_CEILING`,
     design review 2, S3). The step stops when no cell gains, and it takes no step that would
     carry its cell's shard past 90 CPU-h (design review 3).
  3. The cap is 60,000 (design review 3, S1). A cell that cannot reach 0.90 by the cap is
     reported by `unsized_cells` and routed by `PILOT_ROUTE` (see the pilot plan); no other
     cell is stepped for it.
- At the planned centres and centre SEs every cell is sized and no cell falls back. The family
  false-red chance is 0.0987, which is computed and declared. A15 and A31m sit at 40,400 and
  41,600, with headroom below the 60,000 cap.
- **Power fallback** (design review 3, S1). A cell the pilot routes to `power_fallback` runs at
  its count with its G0 gate kept as a gate. The commit that reads the pilot states its designed
  predictive pass (`POWER_FALLBACK_PASSES`) and the family false red with it
  (`STATED_FAMILY_FALSE_RED`). The design test recomputes both.
- **Floor on a fallback arm's designed pass** (design reviews 4 and 5). In a `power_fallback`
  cell, each counted arm whose own designed pass (`g0_pass_at`) is below 0.5
  (`POWER_FALLBACK_FLOOR`) is reporting-only, together with that arm's identity rows.
  `G0_REPORTING_ONLY` is keyed `cell__arm` and holds each such arm's designed pass. The floor
  reads the arm, not the cell, so a well-powered arm keeps its gate beside weak siblings. Only
  G0's "inside the band" requirement is waived. A reporting-only row is still red, and a defect
  suspect, when its SE-ratio interval lies wholly outside [oracle (1 - a), oracle (1 + a)] or
  wholly outside [0.93, 1.07] (`g0_defect`), or when G1 or G2 fails. The summary marks it
  `g0_gated = 0`, and the family false red is stated without its G0.
- **Cost of a reporting-only arm** (design review 5, N1). Its cell still runs at its count,
  since the cell's other arms gate and G1, G2 and the defect clause still gate the arm. At the
  60,000 cap that is about 19.8 CPU-h for A15 (1.19 s a draw) and 28.7 CPU-h for A31m
  (1.72 s a draw), against 13.4 and 19.9 CPU-h at their planned counts.

## Gates

The rule is `replicate_variance`, in `replicate_rule()`. A positive arm passes when it clears all
three of these:

- **G0:** the 99% interval of the shown-draw SE ratio lies inside the calibration band
  [0.93, 1.07].
- **G1:** coverage passes on the two-sided exact 99% interval. A withheld refit counts as a miss.
- **G2:** the bias is equivalent.

The other rows are judged as follows:

- each paired control is judged by its threshold above;
- UW passes on a bias beyond 2 x the bias margin;
- the diagnostic rows (A31m (L), R0) are reported only.

The withheld-refit rule follows review S3. An (R) type stays a positive unless its pilot count
of draws with a withheld refit exceeds the one-sided 99% binomial quantile at the declared rate
of 0.015, which is 12 of 400.

The reason: G1 still passes with probability above 0.93 at coverage 0.93 with that share
withheld. The rule therefore withdraws an arm only on evidence that its rate exceeds what G1
tolerates.

The clause binding is 11 of 11, from a search with a 2,000-draw synthetic budget on A31, A31m, P and UW:

| clause | perturbation |
| --- | --- |
| G0 | se_high |
| G1 | coverage/0.5 |
| G2 | bias |
| seven paired controls | none |
| UW | pair_collapse |

The subject's differential tests pass: 76 passed.

**Primary phase:** (L) BRR on A31, 1,000 replicates, with targets EY0, EY1 and ATE. The smoke
ran through `regenerate.py --replicates 2` and failed only the gates expected at 2 replicates.

## Red-cell reading (declared before any run)

An arm's **reference** is the oracle Monte Carlo's SE ratio for its layout and type
(`pilot-oracle.csv`, 160,000 draws per layout), with its class's declared **fit allowance** a
(`FIT_ALLOWANCES`, design review 2, S1). The reference holds no fit of the arm itself, so a
defect of the arm cannot move it.

| class | arms | allowance | source |
| --- | --- | --- | --- |
| `in_sample` | config A on A15, A31, A63, (L) and (R) | 0.025 | A15 (L) 0.984 and (L) bootstrap 0.979 (in-sample residual shrinkage at 30 PSUs; B15's cross-fit reads 1.015); (R) 0.99 to 1.01 |
| `misspecified_refit` | A31m (R) | 0.04 | (R) BRR 0.990 and (R) JKn 0.966, from the misspecified outcome's added point variance (1.089 of the oracle's), which JKn's delete-one refits recover less of |
| `cross_fit` | config B on B15 to B63, S3, U, P | 0.025 | B15 (L) 1.015 and its bootstrap 1.010; the allowance covers fold-split noise |

The sources are the paired probes of design reviews 1 and 2 on this law. The allowances are
declared before the pilot and never move after a verdict.

**What the allowances are** (design review 3, N1). Each is an empirical margin that sits within
about one probe SE of its largest source. No theory gives it:

- `in_sample` 0.025 is 0.004 past the A15 (L) bootstrap probe, 0.979 ± 0.007.
- `misspecified_refit` 0.04 is 0.006 past the A31m (R) JKn probe, 0.966 ± 0.012. A31m (R) Fay
  was not probed and is assumed at JKn's. The mechanism, that delete-one refits recover less of
  the misspecified outcome's added point variance, is a hypothesis, not a derivation. An A31m
  (R) JKn row near 0.96 is therefore not a theory-backed property.
- `cross_fit` 0.025 is asserted for S3, U and P, which were not probed.

The evidence page does not exist yet. It inherits this text when the study is registered.

**Deviation from guide/studies.md "Red cells"**, which reads "contains 1" (review S1, both
rounds):

- The guide's reference of 1 is the ratio under a chi-squared-like replicate variance at large
  df. Under this law the oracle ratio is 0.97 to 0.99 at the declared df, because of
  heavy-tailed PSU totals, and fitting moves an arm by up to the allowance.
- Round 1 used the arm's own plug-in centre as the reference. Round 2 replaces it: that centre
  includes the arm's own fit factor, so a defect would move its own reference.

The reading:

- **power fallback:** a red G0 row of a cell the pilot routed to `power_fallback` is a
  power-shortfall red only when it is a finite-sample red by the G0 clause below: its SE-ratio
  interval meets [oracle (1 - a), oracle (1 + a)], the upper end of its exact coverage interval
  is at or above 0.95, and the diagnosis finds no defect. It goes to reporting with its designed
  predictive pass and is not a defect suspect. The status adds only the statement of the
  designed pass. An interval wholly above or below that band stays a defect suspect, as
  guide/studies.md "Red cells" requires (design review 4, S1).
- **G0:** a red G0 row is a finite-sample red only when all three of these hold:
  - the 99% interval of its SE ratio meets [oracle (1 - a), oracle (1 + a)];
  - the upper end of its exact coverage interval is at or above 0.95;
  - the diagnosis finds no defect.

  It then goes to reporting with an owner row in the Red-cell owners table.
- **df floor:** only a red df-15 row that is a calibration failure (`calibration_failure`), with
  green df-31 and df-63 rows of the same arm, sets `REPLICATE_DF_FLOOR` to 31, with no rerun.
  A calibration failure is any of these:
  - the SE-ratio interval lies wholly below 0.93;
  - the SE-ratio interval lies wholly below the reference's lower 99% bound,
    oracle (1 - a) - 2.576 se_oracle;
  - the coverage lower end is below 0.90.

  The clause reads the row's intervals directly, not its verdict (design review 5, S1), so it
  fires on a `power_fallback` or reporting-only A15 row as on any other: each of its conditions
  lies beyond any power shortfall inside the allowance (design review 4, S1). A red df-15 row that is not a
  calibration failure moves no floor (design review 2, B1).
- **(R) arms:** a red (R) arm with green (L) arms on the same cell, and no defect found,
  withdraws that type's (R) row and keeps the route experimental for it.
- **(R) on A31m:** A31m has no (L) positive. A red (R) arm there, with green (L) arms on A31
  (the same layout under the correct outcome) and no defect found, withdraws that type's (R)
  row under misspecification.
- **controls:** a red control, or any other red row, is a defect suspect.
- **fixed values:** no margin, sample size, replicate count, law, lever, learner, fold count,
  seed, allowance or reference moves after a verdict is seen.

## Pilot plan

```
python -m tests.studies.replicate_weight_tmle_pilot --output <new dir> --jobs 4 --stream pilot
python -m tests.studies.replicate_weight_tmle_pilot --output <new dir> --extend <pilot dir> --cells <cell> --factor 2
```

- The pilot runs on its own seed stream and refuses the `property` stream. Its draws per part
  are `PILOT_PLAN` (design review 2, B1):

  | cell | part | draws |
  | --- | --- | --- |
  | A15, A31, A63 | linearized (the shared point) | 4,000 |
  | A31m | linearized (the shared point) | 40,000 |
  | A31m | refit BRR, Fay, JKn | 2,000 each |
  | B15, B31, B63, S3, U, P | linearized | 1,600 |
  | other parts, R0, UW | all | 400 |

  In the A cells (R) and (L) share the point, so each cell's variance factor reads the cheap
  (L) draws; the pilot checks the shared point to 1e-8 and refuses a cell that does not share
  it.
- The oracle Monte Carlo runs on `pilot-oracle`: 160,000 draws for each of the six layouts,
  with no fits. It writes its chunk raw moments to `pilot-oracle-moments.csv` (N2), from which
  `summary_from_moments` rebuilds `pilot-oracle.csv` exactly.
- It writes `pilot-rows.csv.gz`, `pilot-failures.csv`, `pilot-summary.csv`,
  `pilot-levers.csv`, `pilot-withheld.csv`, `pilot-oracle.csv`, `pilot-oracle-moments.csv`,
  `pilot-plan.csv` (each part's fitted count), `pilot-centres.csv` (each arm's fit factor, its
  SE, its allowance, whether its 99% interval lies wholly outside 1 ± a, the centre and its
  SE), `pilot-sizing.csv` (each cell's R, predictive pass, status and reason; the family false
  red with every cell at its count; each shard's work; G1; control power) and
  `pilot-timing.csv`.
- The fit factor's SE is a joint bootstrap over an in-sample cell's shared-point draws
  (`_joint_relative`, design review 3, N3), so the two factors' covariance enters it.
- **Route** (`PILOT_ROUTE`, design reviews 2 and 3). Each gated cell gets the first status that
  applies:
  - `diagnose`: a fit factor's 99% interval lies wholly outside its class allowance. The
    declaration stops: no declared run starts, and the cell is a defect suspect until a
    diagnosis finds the defect (fixed under a fresh declaration) or finds none. In the second
    case the declaration states that arm's G0 row as reporting-only with its designed pass, or
    raises `R_CAP` for it with the budget stated.
  - `extend`: an arm's centre SE above 1.25 (`EXTENSION_SE_TOLERANCE`) times its cell's
    planned SE (0.004 or 0.006), with a part below its cap, whether or not the cell is sized.
    The trigger reads the SE alone, never where the centre sits (design review 3, N2). Its
    parts are refitted on the same stream from their fitted count, doubling it, never past
    `EXTENSION_FACTOR_CAP` (4) times the planned draws. The merged rows are one draw sequence
    per part and are analysed again.
  - `sized`: it meets the sizing rule.
  - `power_fallback`: it misses the rule at the cap or at its shard's ceiling with every fit
    factor inside its allowance. It runs at its count with its gate kept, and its designed pass
    and the family false red are stated. Each of its arms whose own designed pass is below 0.5
    is reporting-only, as stated under the floor above (design reviews 4 and 5).
  - **merge:** every extension is fitted and merged before `SIZED_REPLICATES` is set. The
    sizing is then fixed before the primary or the property phase starts, no pilot row is read
    after a declared row is, and the property stream is never a pilot's.
- After reading the pilot:
  - commit the pilot files under `tests/canonical/replicate_weight_tmle/`;
  - set `SIZED_REPLICATES` from `pilot-sizing.csv` and set `PILOT_READ = True`;
  - update `BUDGET_CPU_HOURS`.
- Once `PILOT_READ` is set, the design test (`_check_the_committed_pilot`) recomputes these from
  the committed files:
  - oracle moments chunk 0 and the summary rebuilt from the moments;
  - the plan's fitted counts, the withheld rule, the centres and each cell's R and status;
  - each sized cell's predictive pass ≥ 0.90, and each fallback cell's pass and the family
    false red as stated (≤ 0.10 when no cell falls back);
  - every control's power ≥ 0.95;
  - the levers;
  - the budget, each shard's work within `ONE_RUNNER_WORK_CEILING` (90 CPU-h), and the
    committed pilot files' hashes in `CONFIGURATION["pilot_files"]`, which the manifest records
    (design review 3, N4).
- If a lever misses its target, change it by a declaration edit and run the pilot again. A
  lever never changes after a verdict is seen.
- The pilot costs 13.8 CPU-h of work: 10.2 h of fits, 3.4 h for the oracle Monte Carlo, and
  0.2 h for the pilot rows' own oracle values. The declared `PILOT_CPU_HOURS` is 17.4 with the
  margin, about 4.3 h on 4 vCPU.
- The extended pilot was smoked at 4 draws on every cell with 2,000 oracle draws, and an
  extension of A31m doubled its fitted counts (400 to 800 and 20 to 40). Both exited 0.
- It runs after the design review and before the runner brief.

## Measured timings (2-draw smoke, this 4-vCPU cloud container, single-threaded)

Seconds per key, from `FIT_SECONDS`:

| cell | linearized | refit BRR | refit Fay | refit JKn |
| --- | --- | --- | --- | --- |
| A15 | 0.35 | 0.24 | 0.22 | 0.38 |
| A31 | 0.62 | 0.47 | 0.43 | 0.86 |
| A63 | 0.91 | 1.07 | 1.02 | 2.23 |
| A31m | 0.04 | 0.42 | 0.42 | 0.84 |

The single-part cells take these seconds per key:

| cell | ensemble (`FIT_SECONDS`) | ensemble, re-timed 2026-11-30 | package default library, 2026-11-30 |
| --- | --- | --- | --- |
| B15 | 0.75 | 0.70 | 10.12 |
| B31 | 2.38 | 2.31 | 12.99 |
| B63 | 3.89 | 3.90 | 17.63 |
| S3 | 0.96 | 0.89 | 16.39 |
| U | 1.88 | 1.74 | 29.19 |
| P | 1.74 | 1.80 | 13.02 |
| R0 | 7.52 | 7.30 | 37.92 |
| UW | 0.05 | | |

The 2026-11-30 comparison uses two draws per cell on the `smoke` stream, on the same machine,
single-threaded. The default library is 7 to 17 times the ensemble's cost, mostly from its
300-tree forests and CV lasso fitted per arm in every fold. At its cost the run would be 347.6
CPU-h of work (budget 435), the pilot 56.2 (budget 70.3), and it would need five shards. The
plan assumed 10 s for a config-B fit and 0.1 s for a refit. A refit measures about 0.015 s.

## CPU-hour estimate

The declared run alone is 88.4 CPU-h of work: the property phase at `SIZED_REPLICATES` plus the
primary. With the 25% margin that is 110.5, and the declared `BUDGET_CPU_HOURS` is 111. The
pilot is not counted in this figure; its budget is the separate `PILOT_CPU_HOURS` of 17.4.

With `R_CAP` at 60,000 the greedy family step lands on slightly different counts from round 2
(A15 40,400 and A31m 41,600). The pilot's centres will move these counts.

## Placement: cloud, two shards

`--shard i/2` and `--merge` (design review 3, S2) split the property phase by cell
(`SHARD_PLAN`). Each shard's seed stream is its cells' (stream, cell, replicate) labels, so the
streams are disjoint and declared. The merge is byte-identical to an unsharded run, and it fits
only the primary (0.2 CPU-h).

| shard | cells | work (CPU-h) | with margin | wall-clock on 4 vCPU |
| --- | --- | --- | --- | --- |
| 1/2 | A15, A31m, B31, U | 45.4 | 56.7 | about 12.3 h |
| 2/2 | A31, A63, B15, B63, S3, P, R0, UW | 42.8 | 53.5 | about 11.7 h |

Wall-clock is work / 4 plus 1 h of setup. Each shard has about 45 CPU-h of headroom under the
90 CPU-h per-shard ceiling, which the design test checks at the plan now and on the committed
pilot later. Re-estimate from `pilot-timing.csv` before the brief.

**A shard past the ceiling** (`PILOT_ROUTE["shards"]`, design review 4, N3). The family step
cannot push a shard past 90 CPU-h, but the first sizing stage alone can. If the pilot-sized
counts do that, `SHARD_PLAN` is rebalanced by cell before the brief, or `SHARDS` grows by one
when no rebalance fits. Neither moves a count or a seed, and no cell falls back for it.

The declared merge path is tested with stand-in fits (design review 4, N4). The declared shards
join in the driver's resume-key scratch, and the declared run inside `merged_shards` reads every
property key from it without fitting.
