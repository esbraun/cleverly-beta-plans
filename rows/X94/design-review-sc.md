# X94 S-c `deep-ltmle-crossfit`: design review

Reviewer: design review (pre-queue, guide/step-prompts.md section 7). Subject: branch `x94-c` at
113f87565 (on f5289190d), declaration note `/tmp/claude-0/x94-pathb/sc-design.md`, plan 5.1 / 5.2,
guide/studies.md. Read-only; probes under the session scratchpad (`sc/`), no pilot or study run.

## Verdict

**Fix, then run the pilot.** The law, the truths, the positivity budget and the arm set are sound.
Most of the cost increase comes from one modelling choice. The sizing code uses the *predictive*
per-arm rule (`mtp_study_tools.per_arm_replicates`). When the pilot cannot size the family,
guide/studies.md "Sizing" says to size each arm *at target* instead, and S-b in this row, X99
and X5 all do that. Under the guide's rule, all twelve gated rows run at R = 3,600, and a
400-draw pilot extended to 1,600 is enough.

**Blocking: 3** (B1 sizing rule, B2 no `--shard`, B3 the pilot's extension reads the wrong parts).
Should-fix: 5. Nits: 6.

**Recommended option (B below): about 355 CPU-h.** That is the pilot (400, then extended to 1,600)
at 89 CPU-h, the property phase (R = 3,600) at 200 CPU-h and the primary (1,200) at 66 CPU-h. The
declaration note's smallest feasible total is 511 to 533 CPU-h, and the plan's figure is 110.
Option B keeps every claim the row needs. Under the project's 1.5x smoke-cost convention (P1; it
is not in guide/studies.md) the declared budget is about 530 CPU-h.

## Gated cells at the recommended R = 3,600

| cells | pass probability when correct | control power | smallest per-fit cell |
| --- | --- | --- | --- |
| J × 6 targets (`joint_default`) | 0.997 per cell on the SE leg (`cell_pass`, C_FIT), 0.9992 with the coverage leg (`repeated_sizing.calibration_pass`) | n/a | about 28–30% followers per regimen, about 420–480 effective units of 2,000; about 6% events per node among the observed |
| K × 6 targets (`joint_declared`) | the same | n/a | the same |
| 12-row family | 0.966 (C_FIT model) / 0.991 (shipped `calibration_pass`); chance of at least one false red 0.034 / 0.009 | | |
| X cells the pilot selects (upper 99% coverage bound < 0.92) | coverage selection at < 0.75 in the pilot gives a run pass probability of about 1 | shift power ≥ 0.99 by construction of the selection | as M |

At a true SE ratio of 1.03, one row passes with probability 0.725 at R = 3,600 (0.662 at 3,200).
The guide's "Red cells" reading handles that case: it is a finite-sample red, which goes to an
owner row. R is not sized against it.

## Findings

### Blocking

**B1. Sizing implements a predictive per-arm rule, not the guide's at-target fallback, so a
400-draw pilot "cannot size" the study and the pilot inflates to 2,000–2,400 draws.**
*Changes the declaration.*

- `deep_ltmle_crossfit_pilot.py:190-231`: `sizing()` falls back to
  `tools.per_arm_replicates` (`mtp_study_tools.py:195`). That function integrates each cell's pass
  probability over the pilot ratio's own normal error (`per_arm_pass`, `:180`). With twelve cells
  and P = 400 it returns `None` up to R = 40,000 (probe: `None` for P ≤ 1,200, then 20,000 / 12,000
  / 9,200 at P = 1,600 / 2,000 / 2,400). This reproduces the declaration note's table.
- guide/studies.md "Sizing" names the fallback for exactly this situation ("pilots of a few
  hundred draws leave that SD near half the band"). It reads: "size each arm **at target** (pass
  probability at SE ratio 1 and nominal coverage, family product at least 0.95), extend the pilot
  of any arm whose plug-in pass probability is below 0.90, and diagnose a confirmed departure
  before the declaration".
  - S-b in this row applied it that way: at-target R = 2,800 for 6 rows (design-review-sb.md B1).
  - X99 plan 5.x applied it that way (R = 4,400 at target, unconditional extension).
  - X5 static-1 route applied it that way ("the fallback at-target rule gives 4,000").
- At target, the smallest R for a 12-row family product ≥ 0.95 is **3,600** under the guide's own
  anchor (C_FIT, 0.95 at 2,400; family 0.966). It is 3,200 under the shipped `calibration_pass`
  with its coverage leg (0.970), which is S-b's model. Probe: `sc/sizing.py`.
- The plug-in screen (≥ 0.90 at R = 3,600) accepts pilot ratios in [0.979, 1.021]. At P = 400 a
  calibrated row lands there with probability 0.43, so across J's and K's rows an extension is
  close to certain. That matches X99's finding. Extend J and K (one network serves both) to
  1,600 draws, as S-a did. Its 99% SE-ratio half-width is 0.049, which resolves a 0.05 departure
  before the declaration.
- **Fix:**
  - Replace the `per_arm` branch of `sizing()` with at-target sizing: `cell_pass(1, R)` or
    `calibration_pass(margins, R, 1)` over the 12 rows, times the gated X coverage passes.
  - Add the plug-in screen and its extension as a declared step.
  - Keep the arm-pooled branch as written.
  - Update `test_the_sizing_gives_a_count_and_the_gates`. It currently builds a 2,000-draw
    synthetic pilot for the same reason.
  - The same fix brings the coverage leg into the per-arm sizing, which the current `per_arm`
    branch omits (`sizing()` reads the SE leg only).

**B2. The declared driver has no `--shard`, and the run cannot be placed within the guide's
24-hour-per-runner limit.** *No declaration change; it changes the run form.*

- `tests/canonical/deep_ltmle_crossfit/regenerate.py` calls `declared_run.run`, which takes
  `--output`, `--jobs` and `--fresh` only (`declared_run.py:175-181`).
- Plan 5.2 places S-c "sharded over three runners". Even at option B the properties and primary
  come to about 266 CPU-h. On one 4-core runner that is about 67 h. guide/studies.md "Where a
  study runs" says to shard a runner whose share exceeds 24 h, or to go local, and torch is not
  on the local queue machine (plan 5.2).
- **Fix:** add `--shard i/k` and `--merge`, as `adaptive_iptw_repeats/regenerate.py` does. That
  driver's split of property keys and the primary carries over directly, and every key's seeds
  are already a function of the key.
- At B with 4 shards: about 67 CPU-h per shard, about 17 h on 4 cores, plus 1 h.

**B3. The pilot's documented extension path silently reuses the wrong rows.** *No declaration
change; it changes the pilot code that produces the declaration.*

- `run_in_parts` names parts by chunk index *within this call* (`mtp_study_tools.py:415-421`).
  The pilot passes keys `range(start, start + draws)` (`deep_ltmle_crossfit_pilot.py:115`).
- `--start 400 --draws 1600` into the same `--parts` therefore finds `part-00000` through
  `part-00007` and reads draws 0–399 in place of 400–799.
- The probe `sc/parts.py` confirms it: the extension returned 1,600 rows that included draws 0–399
  and missed 400–799. `declare()` then reads that mix.
- The part path also omits `n`. An `--n 300` smoke into the same directory is silently reused by
  the n = 2,000 pilot (probe: all 100 smoke rows came back).
- The extension is needed by B1, and splitting the pilot across runners needs `--start`, so this
  path is the next thing the row runs.
- **Fix:** name each part by its first replicate and n (for example
  `pilot/n2000/part-r000400.csv.gz`), or refuse `--start ≠ 0`. Make `declare()` refuse rows
  with duplicate or missing replicates, or with more than one `n`.

### Should-fix

**S1. Deviation 1 (paired shift used for selection only): reject as written.** *Changes the
declaration.*

- Plan 5.1 makes the paired shift the first gate, on every target where it is powered. It makes
  coverage a second gate, only where the pilot's X coverage is below 0.75.
- The implementation gates only coverage. A target with a powered shift and a coverage at or above
  0.75 becomes a diagnostic cell with no verdict (`select_gates`, `pilot.py:171`).
- This matters most for X2:
  - On followers, node t + 1's regimen-pass head is a martingale increment of node t's:
    `E[Q_{t+1} | H_t, A_t = d_t, C_t = 1] = Q_t`.
  - So X2's error has conditional mean zero except on the deviators' post-wrong-arm `L_{t+1}` and
    on the rows with an event at t, whose node-t + 1 tokens are masked.
  - The n = 300 smoke moved the risks by only 0.001–0.007.
  - X2 is therefore likely to be shift-powered (the paired SD is small) but not coverage-gated, so
    under the current code the off-by-one bug would have no gated witness at all.
- The shift also guards the coverage gate against passing for the wrong reason. X sits on M, a
  wrong-g arm whose own coverage is reported and may fall below 0.92, so X can under-cover without
  any help from the mutation. The plan's two gates exist so that the mutation is the cause.
- **Fix, without the framework change:** a fast-tier check in the design test reads the committed
  `property-replicates.parquet` and fails registration when a target that is shift-powered in the
  pilot (X1 or X2) does not show `|mean(X − M)| > 2.576 · sd/√R` in the pilot's sign at the
  declared R. Keep the coverage gate where the pilot selects it. Declared gates read by code, as
  guide "Design rules" asks.

**S2. Add K-hosted mutation controls (XK1, XK2) as zero-cost rows.**

- Plan 2.2 and 5.1 claim that K's gated calibration "also witnesses the bugs X1′ and X2′ plant".
  No cell tests that claim: the X arms run on M.
- Two more wrappers on K's re-targeting cost about 0.3 s per replicate (the arm timings: about
  0.14 s each).
- They show directly that the gated instrument (K's band) turns red under the observed-arm and
  next-node reads. With K's exact mechanism, X1 on K carries the point-treatment plug-in bias
  that no score corrects.
- Report them, or gate them under the same pilot selection.

**S3. The adaptive arm's nuisance error is not recorded.**

- guide/studies.md "Nuisances in estimator studies" (2026-11-30) asks the adaptive arm to "report
  its nuisance error there, so a learner miss can be told apart from an estimator defect".
- The declared red-cell reading's third step ("the network's L2 error on the same draws",
  `regenerate.py` docstring) has no code.
- The law's `g` and retention are already carried per row (`_g*`, `_c*`), and the memo cache
  holds every fold's held-out `treatment` and `censoring` heads. The heads' L2 error per
  replicate is therefore free.
- The L2 error of the `Q^{r,k}_t` heads needs a Monte Carlo of the future (hazard products, as
  in the probe `sc/truth.py`), which is cheap per row. Record it at least in the pilot.

**S4. The pilot has no provenance or committed home, and the design test does not yet recompute
from it.**

- The pilot runs outside the declared-run guard and records no commit, torch version, machine or
  thread settings.
- Plan 5.1 requires the pilot's per-draw X − M values, X's estimates and interval endpoints to be
  committed, and the design test to recompute the selection and the power from them. Today the
  design test uses synthetic rows only.
- **Fix, before the pilot runs:**
  - Fix where the pilot writes (for example `tests/canonical/deep_ltmle_crossfit/pilot/`).
  - Write a provenance JSON beside the parts.
  - Apply the thread-variable guard.
  - Add the test that re-derives `X_GATED`, the shift powers and `DECLARED_REPLICATES` from the
    committed rows.

**S5. Deviation 6 (a 2,000-draw pilot): reject.** It follows from B1. The plan's 400 draws stand,
plus the guide's extension (to 1,600, B1).

### Deviations 2–5, 7

- **2. Coverage control at the band floor 0.92 instead of 0.85: accept.**
  - The control passes when its *upper* 99% bound is below 0.92. That is the same rule that would
    fail a positive with confidence, so it is the right instrument.
  - Selection at 0.75 keeps its run pass probability at about 1.
- **3. Memo on `fit_networks`: accept.**
  - The key (`deep_ltmle_crossfit.py:405-429`) covers tokens, visibility, followers, arms,
    horizons, weights, the fold assignment, `get_params()` and the seed.
  - `joint_fold_fits` resolves `fit_networks` as a module global at call time (`joint.py:429`),
    so the patch takes effect.
  - The bitwise test (`test_the_shared_networks_equal_fresh_ones`) covers it.
- **4. X wrappers on `fit_networks`' output: accept.**
  - `q_regimen` and `q_observed` are `(R, K, n, T)` (`transformer.py:411-417`).
  - `shifted_read` writes `[:, h, :, t-1] ← [:, h, :, t]` for t < k, which is correct.
  - Both the initials and the regression targets are built from it (`joint.py:440-452`,
    `_stitch_cell`), the mechanism is untouched (M declares it), and the cached object is never
    mutated (`replace` / copy).
- **5. No n = 50,000 stub witness: accept.** The plan says it selects no gate. The harness
  wrappers are exercised by `test_each_arm_fits_a_small_draw` (each X moves the estimate) and by
  the shape tests. The pilot's shift selection, and S1's run check, witness the path at n = 2,000.
- **7. Cost:** see the options below.

### Validity checks that passed

- **Truths.** Recomputed independently with hazard products on 16 × 10^6 units per regimen
  (`sc/truth.py`), compared with the committed values:

  | estimand | recomputed | committed | difference |
  | --- | --- | --- | --- |
  | always, k = 5 | 0.225759 (SE 4.4e-5) | 0.2258944 | 1.0 combined SE |
  | never, k = 5 | 0.299752 | 0.2997135 | 0.2 SE |
  | difference, k = 5 | −0.073992 | −0.0738191 | 0.8 SE |
  | always, k = 3 | 0.146300 | 0.1463104 | within the SE |
  | never, k = 3 | 0.185050 | 0.1850785 | within the SE |

- **Positivity, arms and seeds.** The positivity budget, the arm declarations (`_declared`) and the
  seed streams are as described. K0 is a valid shipped reference: with the true mechanism its
  remainder is zero.

### Nits

- **N1.** `run_in_parts(chunk=50)` with `--jobs 4` leaves the last wave of every chunk with 2
  draws on 4 cores (about 4% idle). Use a chunk that is a multiple of the job count.
- **N2.** `test_the_streams_are_disjoint` checks the property and pilot *sample* streams only. Add
  the primary's `replicate_seed` stream and the three fit-seed streams.
- **N3.** `intervened_risks` draws events. A hazard product (`1 − Π(1 − h_t)`) gives about three
  times smaller Monte Carlo SE for the same units (probe), which would bring the truth error
  further below the bias MCSE at k = 5 (about 0.0006 at R = 3,600).
- **N4.** `fit_arm` suppresses every warning. Count the bound and positivity warnings per arm in
  the rows, so that a red-cell diagnosis can see them.
- **N5.** Sharded torch fits are not bitwise reproducible across CPU instruction sets. Record the
  machine per shard (as `shard.json` does in `adaptive-iptw-repeats`). Don't carry over that
  driver's sentence "the split changes no row" without qualifying it.
- **N6.** The declaration note says gating only k = 5 "doesn't help" (6 rows give R = 9,200).
  That holds under the predictive rule only. At target, 6 rows give R = 3,200.

## Cost options

Measured: about 200 s per property or pilot replicate (J's five fold networks; every other arm
re-targets them in under 1 s) and 199 s per primary replicate. So 400 draws cost 22.2 CPU-h.
Primary 1,200 = 66 CPU-h.

| option | pilot CPU-h | run CPU-h (properties + primary) | total | claim lost |
| --- | --- | --- | --- | --- |
| A. As declared: predictive per-arm rule, 12 rows | 111–133 (2,000–2,400) | 311–356 + 66 | 511–533 | none |
| **B. Guide's at-target fallback, 12 rows, R = 3,600; pilot 400, extended to 1,600 (J/K plug-in screen)** | **89** | **200 + 66 = 266** | **355** | **none** |
| B′. B with R = 3,200 (shipped `calibration_pass`, S-b's model) | 89 | 178 + 66 | 333 | none; family 0.970 under that model, 0.911 under C_FIT |
| B″. B with primary 1,000 (guide minimum) | 89 | 200 + 55 | 344 | none |
| C. B, but the extension's draws are the run's first 1,600 property draws, read at a futility-only interim (stop and diagnose on a confirmed departure; never stop to pass) | 22 | 266 | 288 | none statistically (a futility-only look cannot raise the false-pass rate); new procedure, needs the owner's sign-off and a two-stage driver |
| D. At target, gate k = 5 only (6 rows), k = 3 reporting; R = 3,200 | 89 | 178 + 66 | 333 | gated evidence for the per-horizon heads and seeds at k < T, which the key does not read: a multi-horizon fit would read the row unmeasured |
| E. Primary from the property phase's first 1,200 J fits | as B | 200 + 0 | 289 | none in substance; framework change (primary and property streams are separate) |
| F. `n_folds` 5 → 2 (about 4× fewer network row-fits; needs a timing smoke) | about 22 | about 67 | about 90 | evidence at the plan's 5 folds; the row's limits would name 2 folds; networks train on half the data |
| G. n = 2,000 → 1,000 | about 45 | about 133 | about 178 | the row's n; effective units fall to about 210–240, so more risk to J's rate regime |

**Recommendation: B, at 355 CPU-h** (pilot 89, run 266).

- **Why B.** It is the guide's own rule and this row's S-b precedent, and every gated row and
  claim stays.
- **Optional additions.** B″ saves 11 CPU-h for free. C (288) and E are the next cuts, but each
  needs an owner decision on procedure or framework.
- **Rejected cuts.** D gives up a claim for 22 CPU-h. F and G weaken the evidence to save
  compute, which guide/step-prompts.md section 1 rules out ("Study cost and rerun time never
  justify a weaker option").
- **Where it runs.** After B2, 4 cloud shards of about 67 CPU-h each, about 17 h on 4 cores. The
  pilot extension of 1,200 draws (67 CPU-h) runs on 2 runners after B3, about 9 h each.
