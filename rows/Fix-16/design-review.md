Verdict: **fix then run** (queue after fixes). No blocker. Three majors change the declaration (new
cells, a new LW pilot block, a recomputed R), so the declaration commit, the design test and the
runner brief's RUN_COMMIT all move.

Severity counts: blocker 0, major 3, minor 7, nit 4.

# Fix-16 pre-queue design review: `known-mechanism-sample-weights`

Reviewed at cleverly-tmle `3e18049a` (`claude/project-thread-jl10mo`), against
`rows/Fix-16/study-declaration.md`, `runner-brief.md`, `plan.md` rev 2.1 (section 7, section 12
items 1, 2, 13), `plan-review.md` (B1, B2, M5) and `plan-review-2.md` (B1, B2, M5), the four study
modules, `tests/canonical/known_sample_weights/`, the design test and the six clause-binding
rows. The design test passes (42 tests, 21 s). Probes are in
`/tmp/claude-0/-home-user/651577b5-31c1-5d21-81c4-dc89927b52f1/scratchpad/drev/` (`truth.py`,
`pp.py`, `probe1.py` to `probe4.py`). They use fresh seeds and at most 2,000 draws per cell.

## Per gated cell

Pass probability at R = 4,000: the declared plug-in / predictive value, then my recompute with the
interval half-width scaled by the estimated ratio on the log scale (finding m2). Bias positives
and controls use the normal approximation of the 99% standardized-bias interval.

| gated cell | pass (declared) | pass (recomputed) | control power | smallest cell |
| --- | --- | --- | --- | --- |
| `interval_calibration/sw_n1000__correctly_specified` | 0.993 / 0.975 | 0.989 / 0.970 | derived controls > 0.9999 | n = 1,000, Kish 654, training fold 800, about 500 per arm |
| `interval_calibration/sw_n4000__correctly_specified` | 0.999 / 0.996 | 0.9996 / 0.9965 | > 0.9999 | n = 4,000 |
| `interval_calibration/sw_n16000__correctly_specified` | 0.999 / 0.994 | 0.9994 / 0.9953 | > 0.9999 | n = 16,000 |
| `interval_calibration/lw_n4000__correctly_specified` | 1.000 / 0.996 | 0.9995 / 0.9957 | > 0.9999 | about 1,100 followers per regimen, Kish 0.63 |
| `sample_bias/*` (4) | 1.0 | 1.000000 (bias/SD at most 0.012) | n/a | as above |
| `target_reading_control/sw_n{1000,4000,16000}` | 1.0 | 1.000000 (-1.00 / -1.98 / -3.99 SD against the 0.25 margin) | n/a | as above |
| family of 19 | 0.991 / 0.962 | 0.988 / 0.958 | | |

Truths, recomputed independently (`truth.py`: scipy `quad`, not the law module's Gauss-Hermite
grid): SW tilted ATE 0.330353 and unweighted 0.234120, both exact to six places; Kish ratio
0.6540; a 4 x 10^6-draw weighted IPW with the true g_w gives 0.3303. LW E_w[L0] = 0.53996 and
contrast 1.769979, exact. Positivity: g_w lies in about [0.08, 0.96] for |W1| <= 4, and g2 in
about [0.07, 0.90]. The pilot's control bias (-0.0329 to -0.0331) matches the exact limit
-0.033047. The linear-remainder check does not apply: the `"sample"` remainder is the usual
product (g_w - ĝ_w)(Q - Q̂).

## Findings

### M1 (major). The gated cells barely measure the fix: the direct witness of the tilt is ungated

Evidence. Every gated positive uses the correct outcome regression (`known_sample_weights_law.py:401-407`,
`known_sample_weights_properties.py:180-193`). With the outcome regression correct, the bias term
of the mechanism vanishes at the truth, which is the case CLAUDE.md "Scientific changes" flags.
The one cell whose *bias* depends on ĝ_w being right is `sample_misspecified`, and it is
reported (`DIAGNOSTIC_ROLE`). The gated cells catch a reversion to the old reading only
incidentally, through the SE ratio. `probe1.py`: a `"target"` fit with the correct outcome
regression reads bias/SD -0.030, SE ratio 0.918 and coverage 0.927 at n = 1,000 (2,000 draws).
At n = 4,000 it reads -0.053, 0.942 and 0.933 (1,200 draws). At n = 4,000 a 99% interval at
R = 4,000 around 0.942 is about [0.917, 0.968], so that red is not certain. A partial defect, such
as a tilt classifier fitted with weights w instead of w / g0 (which composes g0 twice), moves the
SE less than a full reversion does. Its bias appears only when the outcome regression is wrong.
The declared failure readings do not say which gate detects a reverted or broken tilt.

Gating that cell's bias is well posed here. Plan review B1 demoted the misspecified-outcome cell
because a data-adaptive weight learner leaves a first-order remainder √n·r_n. In this study the
tilt classifier is parametric and correct, so the remainder is linear in ĝ_w - g_w, mean zero to
first order, and adds variance but no bias. The pilot confirms it: standardized bias 0.004, 0.014
and -0.008, pass probability 1.000000 at R = 4,000. Its SE ratio (1.024, 1.013, 1.012) is
conservative, as expected when D* omits the term for estimating ĝ, so calibration stays
ungated.

Remediation (changes the declaration). Make `sample_misspecified/sw_n*` a gated bias positive
(99% standardized-bias interval inside ±0.25) and keep its calibration reported. Add its clause
binding (`bias equivalent`, as for `sample_bias`). Its red-cell reading: defect suspect in the
tilt route. In the declaration, state that this family is the study's direct witness of the
tilt, and that the paired difference is its explanation.

### M2 (major). The longitudinal cell has no control and no misspecified-regression cell

Evidence. `lw_n4000` has only the gated correct-regression cells (`_cells`,
`known_sample_weights_properties.py:180-193`), so the LTMLE tilt at node 1 is measured only
through the SE ratio. That is the site of plan-review-2 B2, the known-policy and `_known_factors`
regressions, and the smoke gate checks only a config flag on two draws. `probe2.py` (n = 4,000,
1,000 draws, in sample): with the correct regressions, a `"target"` fit reads bias/SD -0.009, SE
ratio 0.911 and coverage 0.924, so again only the SE ratio sees it. With an intercept-only
pseudo (node-one) regression, a `"target"` fit reads **+6.96 SD** and coverage 0.000, while the
`"sample"` fit reads **-0.003 SD** (SE ratio 1.25, coverage 0.984). This is a strong, cheap,
well-posed witness: the node-one tilt is a correct main-terms logistic.

Remediation (changes the declaration). Add `target_reading_control/lw_n4000` (`"target"` with
`DeclaredOnly`, intercept-only pseudo learner; failure reading: bias interval beyond 0.25 SD)
and a gated `sample_misspecified/lw_n4000` bias positive (`"sample"` with the same pseudo
learner, calibration reported). Compute the exact or large-MC control limit in the design test,
as `control_limit` does for SW.

### M3 (major). LW in sample: cross-fitting with declared `q_bounds` is better on the merits

Evidence. The declaration (item 2 of "Where the plan proved wrong") fits LW with `n_folds=1`
because `_refuse_unbounded_cross_fitted_scale` (`longitudinal/estimator.py:7328-7353`) refuses a
cross-fitted continuous outcome without `q_bounds`. In-sample fitting with parametric learners
is valid theory, but it leaves three gaps:

- LTMLE's default is `n_folds=10` (`estimator.py:4853`), so the gated cell does not cover the
  configuration users get.
- The fold-restricted tilt fits under `"sample"` (training rows only, v normalized to mean one in
  each training fold, plan 12.11) run only when cross-fitting. This is plan review M6's third
  defect ("ignoring `fit_rows` in a fold-restricted longitudinal call"). Only the unit spy
  `test_w10_each_tilt_classifier_trains_on_weights_of_mean_one` covers it, and no study does.
- "A normal outcome has no known support" is true, but a declared bound that no draw reaches does
  not change the estimand. `OutcomeScaler.from_outcome` (`utils/bounds.py:247-257`) refuses a run
  only if an outcome falls outside the bounds. Y has mean 0.72 and SD 1.80 (2 x 10^6 draws), so
  (-25, 25) sits 13 SD out. Across `probe3.py`'s 2.4 x 10^6 rows the largest |Y| was 10.6.

`probe3.py` (n = 4,000, 600 draws, 5 folds, `q_bounds=(-25, 25)`): bias/SD 0.014, SE ratio 1.030,
coverage 0.953, 0.057 s per fit. On the same draws in sample: 0.016, 1.019, 0.953 at 0.047 s.

Remediation (changes the declaration). Fit the gated LW cells (and the M2 cells) with
`n_folds=5` and `q_bounds=(-25.0, 25.0)`. Write the bound into the law module with a design-test
guard: P(|Y| > 25) is below 1e-30 by the law's moments. Rerun the `lw_4000` pilot block (8,000
draws, about 2 minutes at 4 jobs) and recompute R. If the in-sample cell is kept, publish it as
reported. The alternative is to keep `n_folds=1` and scope the support row and docs to in-sample
LTMLE. That leaves the default route unvalidated by any study.

### m1 (minor). The "either nuisance" consistency claim has no tilt-wrong cell. Add one, with a both-wrong cell as its control

Evidence. `docs/user-guide/data-design.md:164` says that under `"sample"` "the estimate is
still consistent when either the outcome model or the treatment learner is right". The study
covers only the outcome-wrong half, in the reported cell. `probe4.py` (n = 4,000, 800 draws; tilt
classifier on W2 only, which misses r's W1 slope):

| outcome | tilt | bias | bias/SD | SE ratio | coverage |
| --- | --- | --- | --- | --- | --- |
| correct | wrong | 0.00033 | 0.020 | 0.944 | 0.929 |
| main terms | wrong | -0.0336 | -2.03 | 0.948 | 0.429 |
| main terms | correct | 0.0013 | 0.071 | 1.035 | 0.968 |

The double-robust product is in scope and cheap to show. A tilt-wrong, outcome-right cell
supports the "either" half, and its SE ratio of 0.944 illustrates the doc's "interval only when
both are right". A both-wrong cell makes the tilt-wrong positive non-vacuous, because it shows the
misspecified tilt sits on a term that matters (template check 2). The claim does not depend on
these cells, since standard double-robustness theory carries it. But the redeclaration is needed
anyway, and each fit costs about 0.03 s.

Remediation (changes the declaration). Add, at n = 4,000 or on the whole ladder,
`sample_bias`-style gated positives "tilt misspecified, outcome correct" (bias only) and a gated
control "both misspecified" (bias beyond the margin). Use a tilt learner that drops W1, as
`probe4.py` does. Report their calibration. If this is declared out of scope, the declaration
should say that the "either" half rests on theory and cite it.

### m2 (minor). The SE half of the pass probability is slightly optimistic

Evidence. `known_sample_weights_pilot.py:175-191` (`se_half_pass`) uses the *true* ratio for
the interval's half-width. The percentile interval scales with the estimated ratio, and the
spread is a log-scale quantity. `pp.py` reproduces the declared 0.9907 / 0.9618 exactly. With the
estimate-scaled half-width it gives 0.9896 / 0.9603, and on the log scale 0.9880 / 0.9580. The
binding n = 1,000 cell gives 0.970 to 0.973 predictive, against the declared 0.975. R = 4,000
still meets 0.95 under every variant.

Remediation (no declaration change unless cells are added). Use the estimate-scaled or log form
in `se_half_pass` when R is recomputed for M1 to M3. Adding bias cells at pass probability 1.0
does not move the family, but the new LW pilot will.

### m3 (minor). LW witnesses only a node-one tilt

Evidence. w reads (L0, A1), so r2 = 1/2 (`known_sample_weights_law.py:45-51`). An error in how
the node-two factor is composed shows in the study only through the SE ratio. The unit W10
tests cover node two (progress, 2026-11-14).

Remediation. Optional: state this scope in the declaration and the support row. Alternatively, a
weight term in A2 (for example `+ 0.3 A2`) tilts node two, which keeps the causal reading and a
closed-form truth (P_w then tilts A2 | history only).

### m4 (minor). Shared draws per label vs the guide's "distinct seeds" rule

Evidence. Every cell of a label reads `stream_seed(STUDY, "property_sample", label, r)`
(`known_sample_weights_properties.py:236-238, 328`), and the design test asserts it
(`test_each_size_has_its_own_stream_and_its_cells_share_it`). `guide/studies.md` "Design rules"
says "check and control cases get their own cells with distinct seeds".
`docs/development/method-benchmarking.md:409-411` says the opposite for paired controls: "fixed
shared seeds so methods see identical draws and paired controls merge by replication index".
The paired difference (review m5) needs shared draws. No grid code checks seeds.

Remediation. Keep the shared streams. Record in the declaration that the shared draws are the
paired design of method-benchmarking 409-411, and raise the conflicting guide line with its
owner.

### m5 (minor). Brief: the keepalive example uses a bare foreground `sleep`

Evidence. `runner-brief.md` "Keep alive": `sleep 240; tail -5 ...; ps -p ...`. In the Claude Code
harness, foreground `sleep` is blocked (Bash tool rules: "use Monitor with an until-loop"), so a
literal runner may stall at its first poll.

Remediation. Give a form that works there: `timeout 240 tail -n 5 -f /tmp/ksw-run.log; ps -p $(cat /tmp/ksw-run.pid)`,
or a Monitor until-loop on `! ps -p <pid>`. Keep "never end the turn".

### m6 (minor). Brief: the run's exit status is lost

Evidence. Step 6's `wait $(cat /tmp/ksw-run.pid)` works only in the shell that started the job.
Each Bash call is a new shell, and `nohup ... &` keeps no status. The fallback asks the runner to
infer the status from the log.

Remediation. Launch as `nohup sh -c 'python tests/canonical/known_sample_weights/regenerate.py --output /tmp/ksw-run --jobs '"$JOBS"'; echo "EXIT=$?"' > /tmp/ksw-run.log 2>&1 &`.
The runner then reports the `EXIT=` line.

### m7 (minor). Brief: name the checkpoint location and the case where it is gone

Evidence. Checkpoints live in `~/.cache/cleverly/runs/known-mechanism-sample-weights/<key>/`
(`tests/canonical/regenerate.py:473-477, 2321`), while the brief's log and pid are in `/tmp`.
After a machine restart, the brief does not say what to do if that directory or `/tmp` did not
survive.

Remediation. Name the path. Put the log under `~/ksw-logs/`. Say that with no checkpoints, a
relaunch with a new empty `--output` simply fits from the start (about 30 minutes), still without
`--fresh`.

### n1 (nit). Brief trailer

The brief hardcodes the row thread's `Claude-Session` URL. The runner should use the attribution
lines of its own session.

### n2 (nit). Brief report filter

`d[d.passed != True]` also prints reported rows, whose `passed` is not a verdict. Filter to
gated rows, or ask for the reported rows separately.

### n3 (nit). Relaunch trap wording

The declared form writes into the scratch `--output` and copies into the tree only after the
driver ends (`declared_run.py:90-150`). Untracked study files therefore appear only after a
completed run. The step does no harm, so keep it.

### n4 (nit). `LW_G_BOUNDS = (0.01, 1.0)`

The upper bound of 1.0 never binds and is harmless. A symmetric (0.01, 0.99) would match the
point cells. No change is needed.

## Runner brief, other mechanics (checked, fine)

- Commit pin with "stop if the tip moved", the clean-tree and upstream guard, and the thread
  variables (all five, which `declared_run.thread_refusals` enforces) are all present.
  `JOBS=$(nproc --all)` and the "PRIORITY: fix study" header are there.
- The smoke and primary-smoke commands are accepted by `declared_run.run`: `--replicates 4` is not
  the declared 2,000, and the output is outside the repo. The declared run passes only `--output`
  and `--jobs`. The `--fresh`, `--replicates`, `--cache` and `--reference-jobs` bans are right.
- Results: the copy into `tests/canonical/known_sample_weights/`, one commit, rebase and push,
  the `push_files` fallback, and "a failed verdict is still published" all match the guide.
- Budget: the pilot timings give about 0.43 CPU-h of fits. With the M1 to M3 and m1 cells the
  run grows by about 0.3 CPU-h, still well under an hour of wall time.
- The RUN_COMMIT must be replaced by the new declaration commit after these fixes.

## What is accepted as declared

The laws and truths (exact, recomputed). The ESS after plan-review-2 B1. The SW control's power
(1.0 at every rung). The derived calibration controls. R = 4,000, which meets the rule (re-derive
after M3). The primary at 2,000. The red-cell reading in the guide's terms. The `gated` policy.
No comparator. Distinct record, pilot and curve-SD seeds.
