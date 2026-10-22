# X21 `adaptive-iptw` pre-queue study design review (Opus)

Reviewed: `claude/project-thread-alognj` at `a2516393` (study commit `4dd212ab`), plan rev 3.8
sections 3.5 and 3.6, `X21-progress.md` D1/D2 entry, `X21-d2-smoke-breakdown.csv`.
Scratch and every probe script/log: `/tmp/claude-0/x21/design-review-scratch/`.

## Verdict

**Fix then queue.** Counts: **1 blocker, 3 majors, 7 minors, 3 nits.** The laws, truths,
controls, calibration sizing and the cost projection are sound. One positive cell group
(`bias/*__rate_reduced`) would pass for the wrong reason, and the role rule in code is not the
plan's declared rule. Both are fixed by routing in code and a plan amendment. No refit or
resizing of any other cell is needed.

## Commands run (every number below comes from one of these)

| id | command | result |
| --- | --- | --- |
| R1 | `.venv/bin/python -m pytest -q -n 0 -p no:cacheprovider tests/unit/test_adaptive_iptw_study_design.py` | 39 passed in 31.1 s (`design_test.log`) |
| R2 | `PYTHONPATH=. .venv/bin/python familywise.py` | 124 verdicts, expected reds 3.43, P(all green, independent) 0.029 (`familywise.log`) |
| R3 | `PYTHONPATH=. .venv/bin/python btable.py` | per-row `b`, R, pass probability; necessity table (`btable.log`) |
| R4 | `PYTHONPATH=. .venv/bin/python mgrowth.py` | `b` against n for M `rate`, P `rate`, VL1 `lsb` (`mgrowth.log`) |
| R5 | `PYTHONPATH=. .venv/bin/python truths.py` | quadrature truths against 1e7-draw Monte Carlo (`truths.log`) |
| R6 | `pilot.py ma_insample,rm,c_l1_insample,c_l3_insample,p_insample 200 500000` | off-stream pilot, 200 draws per scene, 54 s (`pilot1.log`) |
| R7 | `pilot.py p_insample,ma_insample 1200 600000` | off-stream pilot, 1,200 draws, 136 s (`pilot2.log`) |
| R8 | python sum over `X21-d2-smoke-breakdown.csv` | 4.011 CPU-h, 30,600 fit calls |

The pilots use replicate ids from 500,000 and 600,000, disjoint from every declared stream, so
no declared draw was seen. All runs used one process and OMP/OPENBLAS/MKL threads 1.

## Findings

### B1 (blocker). `bias/*__rate_reduced` positives pass for the wrong reason

Law M is not H1 (plan 3.5 laws table). The `rate` learner adds `2 n^(-1/3) (1 + W1)` to the
non-reference logits. That direction moves the level sets of each `g_a`. So the cell carries the
first-order validity term, as VL1 `lsb` does. Its standardized bias therefore grows with n (R4):

| key | n = 1,000 | 2,000 | 8,000 | 32,000 | 128,000 |
| --- | --- | --- | --- | --- | --- |
| `ey[high]` | +0.033 | +0.074 | +0.160 | +0.259 | +0.377 |
| `ey[low]` | -0.151 | -0.198 | -0.287 | -0.375 | -0.468 |
| `ey[medium]` | -0.022 | -0.031 | -0.053 | -0.080 | -0.112 |
| `ate[low vs high]` | -0.133 | -0.196 | -0.321 | -0.455 | -0.607 |
| `ate[medium vs high]` | -0.039 | -0.075 | -0.153 | -0.244 | -0.352 |

Compare law P `rate` (H1), where `b` falls with n: `ate` 0.126, 0.086, 0.066, 0.051, 0.040 at
n = 500, 3,000, 12,000, 48,000, 192,000. VL1 `lsb` grows: -0.697, -0.902, -1.153 at 2,000,
8,000, 32,000.

The study routes `ey[low]` and `ate[low vs high]` and keeps `ey[high]`, `ey[medium]` and
`ate[medium vs high]` as gate positives (P(pass) 0.958, 0.997, 0.955 at R = 600, R3). Those
three pass only because n = 2,000 keeps the growing constant under the margin. A green row
would be cited as `bias_equivalent` under a rate learner on a non-H1 law, which the theory does
not give. The description (`descriptions.py`, "a multinomial mechanism off by a multiple of
n^(-1/3)") does not say that the law is non-H1.

Fix (before declaration, no refit):

1. Route the whole group `bias/rate_reduced` to reporting in `PRE_ROUTED_GROUPS`, with the
   reading "law M is not H1 and the n^(-1/3) error moves the level sets of g_a, so the validity
   term is first order; b grows with n (table)". Keep `m_rate` at R = 400 or 600 as reporting.
   Delete `DESIGN_ROUTED` or fold it into the group.
2. Or, if a gate positive on law M `rate` is wanted, change the perturbation to one that keeps
   the level sets of each `g_a` (a scale of the fitted logits, as PD `rate_scaled` does), and
   rerun item 2. Option 1 is the cheaper fix and keeps the cell's information.
3. Add the trend test of M1 so the design test catches this class of row.

### M1 (major). The role rule in code is not the plan's declared rule

Plan item 2: "`|b| <= 0.05` positive; `|b| >= 0.5` control; otherwise reporting, decided here."
The code (`test_adaptive_iptw_study_design.py` lines 25-30, `routed_cells`, `scene_replicates`)
keeps a middle-band row positive when some R up to 1,600 passes it at 0.90, and raises the
scene's R. The progress log says "all rows follow the item 2 rule ... No role override", which
is not accurate. Rows the plan rule would route but the code gates (R3): `bias/{ey0,ate}__rate`
(-0.082, +0.086), the matching `targeting_necessity/p_{ey0,ate}__targeted`, all three
`root_n_points` rungs (0.126, 0.099, 0.080), and the three M `rate` rows of B1.

The code rule is the better rule for law P: there `b` is second order and falls with n, and
sizing R before the run is not gaming. It is wrong for law M (B1), because it reads one n only.

Fix: amend plan item 2 to the code rule plus a trend condition. A middle-band row stays positive
only when `|b(4n)| < |b(n)|` (second order); a row whose `|b|` grows is reporting, or a control
when `|b| >= 0.5`. Add that check to the design test and correct the progress log.

### M2 (major). Non-calibration chance reds have no objective reading

R2: of 124 verdicts (64 bias positives, 30 calibration, 14 necessity rows, 4 bias controls, 3
ladder rungs, the band, the slope, 7 displacements), the expected number of chance reds is
3.43, and P(all green) is about 0.03 under independence. Positive correlation within shared
draws raises it somewhat, but a red row is the normal outcome. That is expected from a 0.90
floor per row and is not a sizing flaw. About 1.96 expected reds are calibration rows, which the
declared three-condition reading routes. About 1.47 are bias, ladder or necessity rows, for
which plan item 4 says only "defect suspect ... report it only when the diagnosis finds no
defect". That leaves the post-run reading unanchored and open to an ad hoc call.

Fix: declare before the run, in the plan and in the regenerate docstring (the
`categorical_incremental/regenerate.py` pattern): "a red positive bias row is a finite-sample
red only when its 99% standardized-bias interval contains the design-predicted `b`, the scene's
other rows are consistent, and the diagnosis finds no defect; it then goes to reporting with an
owner". State also that a control that does not fail is an instrument defect suspect.

### M3 (major). The run is not in the declared-run form

`tests/canonical/adaptive_iptw/regenerate.py` calls the plain driver `main`. That form has no
guard (clean tree, HEAD equal to its pushed upstream, thread variables 1; AGENT-BRIEF "Run
guard"), writes into the study directory so the manifest records `cleverly_worktree_clean:
false` (`declared_run.py` lines 1-8), and has no documented resume path. A run made that way
would need repeating for clean provenance.

Fix: use `tests.canonical.declared_run.run(...)`, passing `reference=REFERENCE` (required
while pending), and put the red-cell reading of M2 in its docstring. Resume then works by
rerunning with a new empty `--output`; checkpoints sit in `~/.cache/cleverly/runs/adaptive-iptw/<key>`.
A reclaimed container loses `~/.cache`. At 4.0 CPU-h (about 1.1 h wall at 4 jobs) the loss
is one restart, which is acceptable. Do not try to sync the 30,600 checkpoint files to git.

### Minor

- **m1. Calibration sizing assumes a true SE ratio of exactly 1.0.** At R_CAL = 2,000 the 99%
  half-width is 0.041, so a row passes only when the estimated ratio is in about [0.971, 1.029].
  By `calibration_pass_probability`, a true ratio of 0.99 gives P(pass) 0.88 and 0.98 gives
  0.72. No finite-n SE ratio was checked for the 30 known-g rows (CL has only 200 clusters). The
  declared calibration reading covers such a red. Record this sensitivity in the declaration so
  a 1-2% shortfall reads as expected.
- **m2. Description errors** (`descriptions.py`): `wrong_mechanism` says "an intercept-only
  mechanism that omits the confounder". The learner is the main-terms GLM on `(W1, W2)`
  (`RateLogistic(columns=(0, 1))`). `level_set_breaking` says the error "moves along the level
  sets". It moves across them, which is what breaks them.
- **m3. Primary phase at R_CAL.** The primary verdicts read the loose shared rules (coverage
  floor 0.90, SE sanity [0.80, 1.20]). R = 400 passes them with probability near 1. The 2,000
  fits cost 0.20 CPU-h (5%). Accept, or set `PRIMARY_REPLICATES = R_BIAS`.
- **m4. Law M SD is unprojected.** The plan probe puts the Theorem 1 SD up to 1.033 times the
  true SD, so `|b|` is understated by up to 3.3%. R3 at 1.033 inflation: `ey[high]` P600 0.952,
  `ate[medium vs high]` 0.949. This does not change any role. After B1 it does not matter.
- **m5. Duplicate rows.** `targeting_necessity/p_*__targeted` read the same estimates as
  `bias/*__rate`, so the same verdict is counted twice. Harmless, but the evidence page should
  say so.
- **m6. Progress log figures differ from code.** Item 3 budget: the log says 1e-3, the code
  `CLIP_BUDGET` is 0.01. Fit calls: the log says 28,600, the smoke CSV sums to 30,600 including
  the primary phase (R8).
- **m7. Unused exact paired variance.** `Population.paired_variance` exists, but item 1 uses
  the independent bound `1 + ratio^2`. That bound is conservative, so it is acceptable. Report
  the exact value beside it.

### Nits

- n1. `README.md` says the property phase has no smoke option. The declared-run form gives one
  (`--replicates` with a scratch `--output`).
- n2. `_calibration(..., truth_law)` takes an argument and deletes it.
- n3. The routing names are recorded only through `CONFIGURATION["pre_routed"]` in the
  manifest, and no verdict code reads them. That matches plan 3.5 ("a positive row whose red is
  pre-routed"), but say it in the module docstring.

## Checks

| # | check | result |
| --- | --- | --- |
| 1 | laws and truths | **No finding.** P, PD, VL1, VL0 match the plan formulas (`adaptive_iptw_laws.py`). The truths agree with 1e7-draw Monte Carlo (R5): P `ey1` 0.538026 against 0.53814 (MC SE 7.7e-5); PD `d` 0.601005 against 0.60114, `s` 0.562007 against 0.56214; VL1 0.471776 against 0.47157; VL0 0.520613 against 0.52066. P matches `canonical_drtmle.truth()` exactly. M (Sobol truth of the registered module), C, CN, RM and MA (exact tables: CN 0.494/0.380/0.114/0.230769, RM 0.390/0.428/0.038, MA 0.4375/0.5625/0.125/0.3125), WT, CL and ST come from shared modules. Learner directions checked: `rate` shifts on `W2` (design column 1); `rate_scaled` scales the logit; `wrong` is main terms; `lsb` shifts on `W2`; ShiftedMultinomial shifts on `W1` for every class but `high` (class 0), as in `build_m`; the ST and CL "correct" GLMs are correctly specified. |
| 2 | controls | **No finding for the controls** (B1 concerns positives). P `wrong`: `b` -8.7, +8.5, +12.9, P(fail) 1.000. VL1 `lsb`: `b` -0.697 at R = 1,200, P(fail) 1.000. The contrast with VL0 `lsb` (`b` +0.045) and the growth of `b` with n (R4) show the failure comes from the validity term and not from the perturbation alone. Untargeted arms (R3): untargeted `b` 3.18, 2.37, 3.58, 1.41, 1.74, 2.46 and 0.90 (`rm_d`); every P(fail) is at least 0.999. The pilot `rm_d__untargeted` read -1.20 at R = 200 (R6), on the predicted side. Displacement P(at least 1.0): `rm_d` 0.961, all others 1.000. |
| 3 | positives | Bias positives at their R: lowest `root_n_points/n_500` 0.912, `ate__rate` 0.923, `ey0__rate` 0.937, VL0 0.935; oracle/limit-equal rows 0.984 (R2, R3). Calibration rows 0.935 each at R_CAL = 2,000 (1,800 gives 0.894); band 1.000 on the coverage rule; slope 1.000 at R_LADDER 1,000. Reproduced by R1-R3. Off-stream pilots found no gross bias where `b = 0` is assumed (R7, R = 1,200, SE 0.029): `p_insample` -0.039, 0.017, -0.037; `ma_insample` -0.049, 0.045, -0.022, 0.014; SE/SD 0.97 to 1.01; coverage 0.938 to 0.952. See m1 for the calibration sensitivity. |
| 4 | family-wise | M2. Expected reds 3.43 of 124; P(all green) about 0.03. Expected, not a sizing flaw; fix the reading. |
| 5 | pre-routed rows | `bias/flexible` and `spread` are justified (plan 3.5, settled). The `DESIGN_ROUTED` M rows are justified by the design test (P600 0.095 and 0.105), but the group is incomplete (B1). All routing is in code before the run and enters the manifest through `CONFIGURATION`. |
| 6 | something to measure | **No finding.** RM and CN have population `b` near 1e-14, because the saturated `Qr` on an H1 finite law makes the C3 remainder exactly 0. Their rows test the targeting step against the untargeted control (necessity), not the C3 remainder, and no text presents them as C3 calibration. `spread` is a declared diagnostic with `passed=True`. |
| 7 | deviations | See the table below. |
| 8 | cost and resume | The 4.0 CPU-h figure is plausible: the per-row means reproduce the projection to 2.6% (R8). The worst max/mean ratio is 2.7 (`wt_known`). That is 1.0-1.3 h wall at 3-4 jobs. Resume works through checkpoints within one container only (M3). |
| 9 | Reference while pending | Acceptable. The driver needs a `Reference` for a pending study (`regenerate.py:1294-1300`) and records it only as `comparator.declared_sources_sha256`, which no test gates (`manifest.py:206`). `run_drtmle.R` is not the runner the pairing study will run. Add one clause to `pending_reason` or the README: the declared source is a placeholder until `adaptive-iptw-pairing` lands. Plan 3.6 says the follow-up clears `pending_reference`. It must also clear `comparison`, which `registry.py:302-307` requires only with a reference. |

## Deviation verdicts

| deviation | verdict |
| --- | --- |
| primary phase (`known_arms` on PD at R_CAL) outside the plan budget | **accept.** The framework needs a primary scenario. Optional: R = 400 (m3). |
| about 14,000 known-g fits; one-step cells need their own fits | **accept.** `AdaptiveIPTWFit.one_step` holds only per-owner estimates and SEs, not the joint curve that `ate`, `rr` and `or` need. Cost +0.44 CPU-h. |
| simultaneous band over 5 names | **accept.** `joint_coverage_rows` requires the band set to equal the fit's keys, and Q29 put `rr` and `or` on that fit. Update the plan text. |
| per-scene R instead of one R_BIAS | **accept.** Computed before the run (`scene_replicates`), recorded in `R_RAISED`. |
| law M and finite laws use the unprojected SD | **accept.** Finite H1 laws: the projection is 0. Law M: at most 3.3%, no role change (m4). |
| necessity variance bound assumes independent arms | **accept.** Conservative (m7). |
| `flexible` has no computable `b` | **accept.** Pre-routed by the plan. |
| law M `ey[low]`, `ate[low vs high]` routed | **fix.** Route the whole `rate_reduced` group (B1). |
| item 3 read as expected clipped rows per run below 0.01 | **accept.** Correct the progress log figure (m6). |
| Reference points at the existing drtmle image and runner | **accept** with the placeholder clause (check 9). |
| low all-green probability over about 100 rows | **expected.** Fix the reading (M2). |
| (undeclared) role rule differs from plan item 2 | **fix** (M1). |

## Run command (after B1 and M1-M3 are fixed and the declaration commit is pushed)

With the declared-run form (M3), on the runner thread, with nothing else heavy on the machine:

```bash
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
.venv/bin/python tests/canonical/adaptive_iptw/regenerate.py --output /tmp/adaptive-iptw-run-1 --jobs 4 > /tmp/adaptive-iptw-run-1.log 2>&1; echo "exit $?"
```

Resume after a crash in the same container: rerun with `--output /tmp/adaptive-iptw-run-2`.
The comparator is pending, so no flag skips R: the driver starts no reference process and prints
`comparator drtmle is pending ...`. With the current plain driver (M3 not fixed), the same
command without the declared guard is `.venv/bin/python tests/canonical/adaptive_iptw/regenerate.py --jobs 4 --output <scratch dir>`.
Then run `.venv/bin/python -m tests.studies.evidence.document --slug adaptive-iptw`.
