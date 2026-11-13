# Fix-8 Part A design review: `option-stopping-point` and `option-stopping-ltmle`

Reviewed 2026-11-13 at cleverly-tmle `4c313cd` (snapshot of `claude/project-thread-vd8dst`), against
plan rev 2.1 sections 2.1, 5.0, 5.1, 5.2, `guide/studies.md` (Sizing, Red cells, Design rules) and
`guide/science.md` (linear-remainder check). Every number below was computed in this review from the
committed pilot (`tests/studies/option_stopping_pilot.csv`, 2,000 draws per cell) or from my own
code; none is copied from the progress note. Scripts (session scratch, not kept):
`/tmp/claude-0/-home-user/f5a27965-e398-57a7-88c5-482835cafd1d/scratchpad/{sizing,sizing2,table,truths,truths2,truths3,e2e}.py`.

## Verdict

**Queue after fixes.** No blocker. No gate passes for the wrong reason, every gate has power
near 1, and the declared numbers reproduce. Three should-fix items, none of which changes a
declared number (law, learner, cell, R, margin or seed):

1. make the declared red-cell reading machine-read (one design-test function each);
2. state, before the run, that the two L3 K cells measure the default walk (the rule never binds
   on the per-node Newton walk);
3. settle the sequencing with Fix-3 PR 2 (the E1 range-logit default moves 10 of the 19 gated
   interval rows).

Both design tests pass on the snapshot (65 passed). An end-to-end run of the full driver path
(primary, property phase, summary, verdicts, accounting, manifest) at 12 and 6 replications with
the property R patched down wrote all 6 artefacts and the manifest for both studies, exit 0.

## Laws and truths

| law | estimand(s) | truth check (this review, independent code) | positivity / rows |
| --- | --- | --- | --- |
| L1 binary | ATE | own 3-D Gauss-Hermite (40/80/120 nodes, converged): 0.1862242249; declared 0.1862244865. Off by 2.6e-7 = 1.2e-5 empirical SD (the inherited `canonical-tmle` 64^3 equal-weight rule). Immaterial | g = expit(0.4W1 - 0.3W2 + 0.2W3), bounds 0.01 |
| L1 continuous | ATE | own 2-D GH: 0.1680574869 vs 0.1680574812 | g = expit(0.6W1 - 0.3W2) |
| LN | EY1 = 0.1 | exact by construction (E V = 0); MC 0.1006 at 4e6. Initial OLS limit: W-only MC of the population normal equations (2e7, two seeds) 0.41800, 0.41771 vs quadrature 0.41805 | g clip [0.03, 0.97]: 0% at the lower clip, 1.2% at the upper; ~1,060 treated rows |
| L2 | EY1 = ATE = 0.1 | exact by construction | reported only |
| L3 | `ate_regimen[always vs never]` | own 3-D GH (70 nodes): 0.36156973364883 vs 0.36156973364883 | registered `canonical-ltmle` law; ~580 always-arm and ~370 never-arm uncensored rows at node 2 |
| L4 | `risk_regimen[arm1 @ t=5]`, contrast at t = 5 | own finite sum over (W1, W2): 0.41667526935394 and -0.14052589186481, equal to 1e-15 | P(A=1 given W) in [0.30, 0.675]; ~440 at risk per arm at node 5 |

The N laws put the misspecification on a term that matters. LN's outcome regression omits
V = W1^2 - 1, which also drives treatment: initial bias 0.318 (2.5+ SE at n = 2,000), so the K = 8
walk starts outside the scaled threshold and stops near it (pilot mean residual -0.984 SE,
one-signed, cap 1.053). L4 `mechanism_correct` uses an intercept-only hazard: pilot mean residual
-0.854 SE at K = 8, 0.073 at K = 1. Linear-remainder check: not applicable (no fit on an estimated
index; plan 2.1 is right).

## Gated cells

Pass probabilities at the declared R. "plug-in" takes the pilot SE ratio and widened coverage as
true; "perfect" takes ratio 1 and coverage 0.95; "predictive" prices the pilot's own noise
(SE-ratio noise SD 1/sqrt(2 x 1,999) = 0.0158) per law, cells of one law counted once (their
estimates correlate at 0.9986 or more). Derived controls are read at 0.7 x ratio and ratio/sqrt(2).

### `option-stopping-point` (property R = 16,400; primary R = 3,200)

| cell | pilot | pass: plug-in / perfect / predictive | control power | smallest cell |
| --- | --- | --- | --- | --- |
| K `binary_sv_newton__widened` | ratio 0.9843, cov 0.9475 | 1.000 / 1.000 / 0.993 | shrunken 1.000, noise 1.000 | 16,400 draws, ~1,000 per arm |
| K `binary_sv_one_step__widened` | 0.9877, 0.9535 | 1.000 / 1.000 / 0.996 | 1.000, 1.000 | same |
| K `binary_ss_newton__widened` | 0.9843, 0.9475 | 1.000 / 1.000 / 0.993 | 1.000, 1.000 | same |
| K `binary_ss_one_step__widened` | 0.9851, 0.9485 | 1.000 / 1.000 / 0.994 | 1.000, 1.000 | same |
| K `continuous_*` (4 cells) | 1.0092-1.0104, 0.9485-0.9540 | 1.000 / 1.000 / 0.996-0.997 | 1.000, 1.000 | same |
| W `binary_sv_one_step__witness` | share 0.856 | 1.000 (0.90 power down to a true share of 0.515) | n/a | 16,400 |
| W `continuous_sv_one_step__witness` | share 0.9995 | 1.000 | n/a | 16,400 |
| N control `ln_ey1__plain` (upper < 0.92) | plain 0.849 | 1.000 (0.90 power up to a true 0.912) | it is the control | 16,400; ~1,060 treated |
| N positive `ln_ey1__widened` (lower >= 0.90) | widened 0.9795 | 1.000 (0.90 power down to a true 0.9085) | n/a | same |
| primary binary/continuous x ATE/EY1 (4 rows: bias 0.25 SD, coverage floor 0.90, SE band [0.8, 1.2]) | bias -0.016 to 0.089 SD, cov 0.953-0.959 | 1.000 each | n/a | 3,200 |

Family-wise chance of at least one false red (union bound): 3e-11 plug-in; 1.1% predictive; 5.0%
under the declared pooled model by construction (0.9502 at 16,400).

### `option-stopping-ltmle` (property R = 6,800; primary R = 2,800)

| cell | pilot | pass: plug-in / perfect / predictive | control power | smallest cell |
| --- | --- | --- | --- | --- |
| K `l3_sv_newton__widened` | ratio 0.9858, cov 0.9445 | 0.99997 / 1.000 / 0.973 | 1.000, 1.000 | 6,800; ~370 never-arm rows at node 2 |
| K `l3_ss_newton__widened` | identical to the above (and to the relative fit) | same | same | same |
| K `l4_sv_one_step__widened` | 1.0004, 0.9530 | 1.000 / 1.000 / 0.992 | 1.000, 1.000 | 6,800; ~440 at risk per arm at t = 5 |
| K `l4_ss_one_step__widened` | 0.9991, 0.9495 | 1.000 / 1.000 / 0.992 | 1.000, 1.000 | same |
| W `l4_sv_one_step__witness` | share 0.8165 | 1.000 (0.90 power down to 0.523) | n/a | 6,800 |
| N control `l4_mc_risk__plain` | plain 0.8795 | 1.000 (0.90 power up to a true 0.907) | it is the control | 6,800 |
| N positive `l4_mc_risk__widened` | widened 0.972 | 1.000 (0.90 power down to 0.9135) | n/a | same |
| primary L3 contrast, L4 contrast, L4 risk | bias 0.013, -0.025, -0.003 SD | 1.000 each | n/a | 2,800 |

Family-wise false red: 6e-5 plug-in; 3.5% predictive (the L3 law dominates); 4.9% under the declared
pooled model (0.9508 at 6,800).

### The raised property R

Reproduced: `calibration_replicates` on the pilot with the designs' correlation (1 within a law,
0 across) gives 16,400 and 6,800 (tau = 0.0164 and 0.0120). The rule is the one `guide/studies.md`
prescribes, but its model fits shared draws poorly. All gated cells sit in one arm (`widened`), and
the heterogeneity bound treats each of the 8 (4) cells as an independent excursion around one arm
mean. The cells of one law are near-duplicates (the Newton cells are the relative fit to 1e-10), so
the real spread is between 2 laws, not 8 cells. The model under-prices the between-law spread (it
sees four copies of it) and then over-prices the excursions (eight independent ones). The net error
is in the safe direction. A per-law predictive rule (each law's true ratio ~ N(pilot, 0.0158^2),
one pass per law) needs about 7,200 (point) and 6,000 (LTMLE) for 0.95. So 16,400 is about twice
what the point study needs and 6,800 is about right. More replications make no gate harder (the K
band and the coverage band are equivalence-shaped; W and N gain power), so this costs about 2 CPU-h
and nothing else. Keep it (finding N1).

## Findings

### Blockers

None.

### Should-fix

**S1. The declared red-cell reading is prose only.** The reading sits in each `regenerate.py`
docstring, declared before the run, but no code applies it to the committed tables. The library
already has the mechanical form: `tests/studies/mtp_study_tools.py::gating_findings` (calibration
positive may be a finite-sample red only if the SE-ratio 99% interval holds 1, the coverage interval
holds 0.95, and `red_cells.OWNERS` names an owner; any red control or other gated row is a defect
suspect). The MTP and targeting-curves design tests use it. Smallest fix: one test per design test
that calls `gating_findings(study.STUDY, <gated cells>, truth_implementations=("cleverly",))` and
asserts it is empty. The gated cells are the K positives and their derived controls, the W positive,
and the N pair. It returns nothing until artefacts exist, so it passes now and bites at registration.
Declaration unchanged (unit test only; no study module or hash moves). Check that the docstring
reading matches its semantics. A red W or N positive cannot take an owner row, which is what both
docstrings already say.

**S2. The L3 K cells measure the default estimator.** In the pilot, `L3 sv_newton` and `ss_newton`
read coverage 0.9445 and SE ratio 0.98577 exactly as `rel_newton` does. Their residual is 7.6e-11 SE
and their witness share is 0. In the end-to-end run their mean absolute residual (5.54e-12) is
bit-equal to the relative fit's. The rule never binds on the per-node Newton walk, so the two L3
cells (like the four point Newton cells, which the plan already labels) carry the relative fit's
evidence. Plan 3.2's limit text covers the `T52` Newton rows only. The LTMLE docstring and README
present L3 as measuring "the stopping rules of LTMLE". Smallest fix, before the run: one sentence in
`canonical_option_stopping_ltmle.py`'s docstring and the README saying that on L3 the Newton walk
lands at the default fit, so its cells show no rule effect and license only that walk. At
registration, give `G55.<rule>.end_of_study` the same limit sentence as `T52`, and make sure its key
does not cover a one-step end-of-study walk under a rule. Declaration unchanged: wording only, and
the module hash changes before the run.

**S3. Sequencing with Fix-3 PR 2.** Decision E1 (2026-11-12) makes the range-logit interval the
default for every unclustered binary-outcome mean and difference. It moves these studies'
binary-outcome rows: the 4 binary point K cells, all 4 LTMLE K cells, the L4 N pair, and the binary
and L3/L4 primary rows. Under Fix-3 the widened half-width becomes |r_n| f'(psi) on the logit scale.
A run now records the identity-scale widened interval, which stops being the shipped interval once
PR 2 merges. That does not force a rerun. Fix-3's PR 2 audit recomputes bounded rows exactly, and the
inputs exist: property rows carry the signed `residual` in SE units, and for primary rows
|r_n| = (ci_upper - ci_lower)/2 - z se. But the audit must know about the widening. Smallest fix, a
coordinator decision: either queue these runs after Fix-3 PR 2 merges (`guide/studies.md`: run a
long regeneration once, after every row that could move its inputs has landed), or queue now and
send Fix-3 a note that its PR 2 audit list must include both studies and recompute their bounded
rows with the rule widening. With every pass probability near 1, a flip under the audit is unlikely.
Declaration unchanged.

### Nits

- **N1.** Property R is over-sized for the point study (about 2x; see above). Keep it. Optionally add
  one sentence to the `REPLICATES` comment saying the pooled rule is conservative here because
  near-duplicate cells are treated as independent excursions.
- **N2.** The LTMLE budget line ("6.4 CPU-hours of fits, about 13 with the harness") leaves out the
  primary phase: 2,800 x (L3 + L4 fit, about 1.2 s), about 0.9 CPU-h of fits, so about 14.6 with the
  harness on the plan's rule. The end-to-end probe ran faster than 3.4 s per replication, so the
  real figure is probably lower. Wording only.
- **N3.** The LTMLE design test has no rule-met check (the point test has
  `test_the_rule_cells_meet_their_rule`). It also checks the L3 truth only for independence from the
  draw, and has no predicted plain coverage at the pilot b for the L4 N cell (the point test has one
  for LN). The pilot reads rule-met 1.0 everywhere, and my recomputations agree with every truth, so
  nothing is wrong; the test is thinner.
- **N4.** The point `property-replicates.parquet` will be about 31 MB (918k rows; extrapolated from
  the end-to-end file), and LTMLE's about 8 MB. That is inside precedent (largest committed: 37 MB,
  `sdr_repeated`). Expect it in the artefact commit.
- **Note, not a finding.** The N positive's floor (0.90) sits far below its reading (0.98). It
  catches a missing widening (it would read the plain 0.849) but not an over-widening; the fast-tier
  identity tests of `_wald_interval` cover that, as planned. The W floor of 0.01 SE binds: the share
  needs only 0.515 for 0.90 power, against 0.82-1.0 read.

### Checked and fine

- Truths exact to 1e-15 (L3, L4, LN, L2), 6e-9 (L1 continuous), 2.6e-7 (L1 binary; inherited, 1e-5 SD).
- Pre-read: every gated K cell reads coverage >= 0.9445 (floor 0.937). SE ratios 0.984-1.010. W
  shares >= 0.8165 (floor 0.7). Every rule cell met its rule on every pilot draw.
- Controls: derived controls leave the band with probability 1.000 at both R. N controls sit 7 and 4
  coverage points below their ceiling, and the ceiling has 0.90 power up to a true 0.912 / 0.907.
- The threshold patch reaches both walks (design tests: LN b8 within (0.5, 1.05) x K c_n; L4
  b8 > 2 b1). Fits run in worker processes, so the module-global patch cannot race, and it is restored
  in `finally`.
- Seeds: own `SEED`/`RESAMPLING_SEED`, distinct from registered studies, the sibling and the pilot.
  Property draws (`stream_seed(..., "property_sample", stream, r)` on the resampling seed) and
  primary draws (`replicate_seed` on `SEED`) are disjoint. Noise controls have their own
  `efficiency_noise` stream.
- Publication policy `reporting`, read by `StudyRecord`. K, W and N gates are read by
  `calibration_verdicts` and `coverage_limit_verdicts`; reported families state no verdict; failure
  bound 0.01 declared before any run.
- The relative baselines are calibrated (coverage 0.9445-0.9485, ratios 0.984-1.010), and the
  sample_size cells gate only interval calibration, never a near-zero residual (their W cells are
  reported).

## Runner commands

Preconditions (checked by `tests/canonical/declared_run.py` and `rm18_shared.refusals`; the run
refuses to start otherwise):

- The Part A commit is pushed. `HEAD` must equal its upstream, and the tree must be clean. The
  progress note puts Part A on a local, unpushed `fix8-part-a`; the snapshot reviewed here is
  `4c313cd` on `claude/project-thread-vd8dst`.
- `cleverly` is imported from the checkout's `src` (editable install or `PYTHONPATH=src`).
- `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS` and
  `NUMEXPR_NUM_THREADS` are all `1`.
- `--output` is a new, empty directory outside the repository. A declared run takes only
  `--output`, `--jobs` and `--fresh`, and refuses `--cache`, `--replicates` and everything else.
- No comparator, so no container or Docker.

Commands, run one after the other from the repository root:

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python tests/canonical/option_stopping_point/regenerate.py --output /scratch/option-stopping-point-run1 --jobs 16
# commit (and push) the 8 files it copied into tests/canonical/option_stopping_point/, or stash them,
# so the tree is clean and HEAD equals upstream again; then:
python tests/canonical/option_stopping_ltmle/regenerate.py --output /scratch/option-stopping-ltmle-run1 --jobs 16
```

Do not run the two at once. The first to finish copies its files into the repository, so the
other's manifest would record a dirty tree. A declared run refuses to start on a dirty tree, so the
second command needs the commit or stash in between (`guide/studies.md`: commit or stash between two
studies' runs).

Budget and wall time: point about 4 CPU-h (16,400 x 0.39 s of property fits, x2 harness; primary
negligible), about 15-20 minutes at `--jobs 16`. LTMLE about 13-15 CPU-h (6,800 x 3.4 s plus a
primary of about 0.9 CPU-h, x2), about 1 hour.

What each run writes. Into `--output`, then copied into `tests/canonical/option_stopping_<point|ltmle>/`:
`replicates.parquet`, `summary.csv`, `equivalence.csv` (empty; no comparator),
`performance-tests.csv`, `property-replicates.parquet`, `properties.csv`, `manifest.json` and
`run.log`. Only if some fit raised: `property-failures.csv`, `property-failure-accounting.csv` and
`property-failure-witnesses.parquet` (property phase), or `failures.csv` and
`failure-accounting.csv` (primary). Under `reporting` a red verdict does not stop the copy. The
driver prints the scratch path. The scratch is
`~/.cache/cleverly/runs/<slug>/<first 12 hex of the resume key>/` (`%LOCALAPPDATA%` on Windows),
holding `_key.json`, the Python-phase cache and `checkpoints/` (one gzip pickle per finished primary
replicate and per property key, that is per stream and replicate). A declared run passes
`--keep-cache`, so the scratch and checkpoints are kept for audit. Record both paths in
`rows/Fix-8/progress.md`.

Resume. If a run crashes, nothing is copied and the tree stays clean. Rerun the same command with
a new empty `--output`. It reuses every checkpointed replicate if the resume key is unchanged, and
`run.log` records what it reused. The key covers the declaration hash, git `HEAD` and tree state,
`n`, and the Python and library versions. So resume from the same commit and environment: any commit,
edit or version change in between starts a fresh scratch and refits everything. `--fresh` discards
the scratch on purpose. A crash that needs a code fix therefore costs the whole run. The end-to-end
probe in this review exercised the full post-fit path at small R for both studies, which lowers
that risk.

After the runs (not part of the queue item): registration (support rows `T52` and `G55`, evidence
pages, validation grid, red-cell ledger) per plan 3.2, including S1's test going live and S2's
limit text.
