# X39 implementation review and pre-queue study design review

**Verdict: fix then declare.** Counts: **0 blocker, 3 major, 6 minor, 3 nit.**

Reviewer: Opus at medium effort (Eric's rule, replaces the "Opus high" design review), 2026-10-15.
Code: cleverly-tmle `claude/project-thread-qy2g99` at `ef4d7a52`. Plan: `X39-plan.md` rev 4.1.
Scratch scripts and logs: `/tmp/claude-0/.../scratchpad/` (`cmpkey.py`, `check.log`, `p1552.log`,
`f2.py`/`f2.log`, `f2b.log`, `mc.log`, `band.log`, `gate.log`, `ut.log`). Every command ran with
`.venv/bin/python`, `OMP_NUM_THREADS=1`, at most two processes, each under 5 minutes, exit 0.
Nothing in either repository was edited or committed except this file.

No finding makes an estimate wrong. The oracle, the truths, the witnesses and the harness change
are correct as far as this review probed. The three majors are about what the run would gate and
how the pilot readings reach the declaration. Each is cheap to fix and none touches a law, a margin
or a floor.

## What was checked and holds

| item | evidence |
| --- | --- |
| K-node oracle | `tests/discrete_law_longitudinal_horizon.py`: conditionals, history tree, `masses`, `_ratios`, `curve`, `truth_from_masses` read line by line. Outcome node effect is `0.22 e(A_t)(1 + 0.1 (t-1))`, the same as the prototype `_x39/law.py:37` that produced every plan number (the plan text writes `(1 + 0.1 t)`, nit 1). Complex-step EIF test, dropped-node mutation and truth pins pass (`ut.log`: 74 passed across `test_long_horizon_{exact,studies,refusals,pilots}.py` and `test_scenario_sizes.py`) |
| sharp-null law | `null_outcome=True` removes every direct arm term and the `L_K e(A_K)` term, and `coin`/`coinlast` differ only at node K, so the type-I truth is exactly 0 |
| per-scenario n (4a0) | `registry.py` `scenario_n`, `n_of`, `sizes`; `schema.validate_replicates`; `regenerate.declaration_hash` pops an empty map; `run_key`, manifest and `--reuse-subject`/`--skip-reference` carry the map; `claims.thresholds` refuses one bound over two sizes. A single-size record keeps hash, key, manifest and row check (`test_scenario_sizes.py`). Seed owners must share a size (validator) |
| study records | S1/S2/S3 declare `pending_reference`, `pending_reason`, `reference=None`, declared `Reference` with stub runner; seeds 20263901/11/21 disjoint from `PILOT_SEED` 20263931 |
| seed identity | primary `replicate_seed(record, scenario, r)`, property `stream_seed(record, "property_sample", family, fit_set, r)` (entropy `resampling_seed`), pilot `D.stream_seed(ident, r)`: functions of names only, so any machine draws the same sample; `merge` verifies every pilot seed |
| Monte Carlo check (cloud parts, 11 controls x 400) | all 11 pass within 3 MC errors (`mc.log`); largest departures: `odd_nodes_both_wrong_control` bias 2.2 MC errors, Q14 third arm bias 2.2 MC errors (-0.00483 against exact -0.00503) |
| controls can fail | a control passes its verdict when its 99 % standardized-bias interval leaves +-0.25, which needs a realized standardized bias of about 0.31 at R = 2,000. Every control's exact d is at least 3.0; the smallest realized value in the MC check is 2.84 (Q14). So every control fails the failure it targets with probability above 0.999 |
| band estimands | the band now covers means and contrasts (11 estimands each). Every one is inside its tail regime on the band law (`band.log`: largest `ey_regimen[always]` 75,504 at 76,000; `ey_regimen[high]` 63,602 at 64,000) |
| byte identity of old pilot parts at HEAD | part 848 (f2 LTMLE K3) and 688 (mc SDR K5) identical; part 1552 (f2 LTMLE K5 m3, n 48,000) differs in one of 100 replicates by 1.1e-16 (`p1552.log`) |

## Findings

### Major 1. The pilot shares cannot be merged as built, and the byte check fails on ULP noise

`tests/long_horizon_pilots.py:635-670`: the root key hashes the bytes of all of `src/cleverly`, 12
test modules and the Python and package versions; `merge` calls `claim(root)` (`:1037`) and refuses
another key. The 1,589 cloud parts are stamped `c66e0eb60813e687347c` (code at `42e01f1e`). At HEAD
the key is `ad97e492eca43efae82d` (`python -m tests.long_horizon_pilots key`): 60 key files changed,
54 of them in `src/` from the two `origin/main` merges, plus `long_horizon_design.py`,
`long_horizon_common.py`, the three study modules and `replication.py` (`cmpkey.py`). The part list
itself is unchanged (3,288 identical idents). A local share run at HEAD, or on any machine whose
Python is not 3.13.16 with numpy 2.5.4, pandas 3.0.6, scipy 1.18.1 and scikit-learn 1.9.1 (the
brief records the local venv as 3.13.7), gets another key, so `merge` refuses the union. Copying
part files by hand into one root bypasses the key check, which is the provenance gap the key exists
to close. The declared verification path, `check I`, compares bytes (`:811-820`), and part 1552
already reads DIFFERENT on a 1.1e-16 difference.

Remediation, before the local share starts:
1. Pick one code state for every pilot part. Either run the local share at `42e01f1e` with the
   cloud's exact versions, or re-key the cloud root at the declaration head after step 2 shows
   equivalence.
2. Change `check` (or add `check --rtol`) to compare numeric columns with `rtol=1e-9` and
   non-numeric columns exactly. Run it on one part per configuration kind (LTMLE in-sample, SDR,
   five-fold LTMLE, five-fold SDR, trees, MSM, plug-in, complement learner route, one exact scan,
   one law scan) on the machine and head that will merge. Record the log in the plans repo.
3. Let `merge` take a list of accepted source keys whose equivalence step 2 recorded, instead of
   one key. Do not accept a part without that record.

### Major 2. The gated primary rows are not carried into the truth-row pilot or into any gate

Plan 5.3 and 5.4: a primary row is gated only in its gating scenario; plan 5.6: the studies
publish under `reporting` and `test_long_horizon_design.py` "fails if any listed gated cell is
red". Neither is implemented.

- `read_truth` (`tests/long_horizon_pilots.py:950-968`) multiplies the pass probability of every
  (stream, estimand), gated or not. `gate.py` (`gate.log`) finds 15 non-gating rows in S2 and 23
  in S3, of which 5 and 8 run below their own tail regime: for example `taper` mean at 44,000 in
  `sdr_policy_k5` ($n_\kappa$ 246,603), `high` mean at 124,000 in `categorical_k5_static`
  (241,802), `mix` mean at 116,000 in `categorical_k5` and both cross-fitted scenarios (173,126).
  Those rows are expected to under-cover. They push the truth-row R up the ladder or stop the row
  for a reason the design already declared, which wastes up to 95 CPU-h of primary phase (R 3,000
  against 1,200) or blocks the declaration.
- No module lists the gated cells and gated truth rows, and no test fails on a red one. With
  `publication_policy="reporting"`, a red gated truth row or property positive therefore blocks
  nothing (`red_cells.py:1133`).
- The declared red-cell readings (each `long_horizon_*_properties.py` docstring) cover calibration
  positives, controls, reporting cells and failures. They give no reading for a red bias-family or
  `double_robustness` positive, the band, the overfitting positive, a root-n positive rung, type I
  or power, and the primary modules carry no truth-row reading.

Remediation: export `GATED_ROWS` (from `D.gating`) and `GATED_CELLS` (every positive and control
with a verdict) from the design module. Restrict `read_truth` to `GATED_ROWS`. Add the post-run test
of plan 5.6 that reads the committed summaries and fails on any red member of either list. Put the
complete red-cell table of plan 5.6 in each study module's docstring, including the families named
above. All of it must land before the declaration commit.

### Major 3. The band is sized against the wrong rule and has no pilot

Plan 5.3: "true band coverage at least 0.9293 gives a 0.99 pass at R = 2,000". That number is the
one-sided `coverage_floor` 0.90 rule. The shipped band verdict is two-sided:
`simultaneous_coverage_verdicts` passes the band only when its 99 % joint-coverage interval lies
inside `calibration_coverage = (0.92, 0.98)` (`property_verdicts.py:806-824`, `registry.py`
`Margins`). At R = 2,000 the band passes with probability 0.99 only when its true joint coverage
lies in about [0.946, 0.954]; at 0.940 the probability is about 0.92 and at 0.935 about 0.70. The
step-4b band now spans 11 estimands, not 6, and its S1 law puts `ey_regimen[always]` at 75,504
against 76,000. The cloud F2 pilots read per-cell SE ratios of 0.966 to 1.02 (S1 mean 0.989), so a
joint coverage near 0.94 is plausible. No pilot stream exists for either band
(`D.streams()`: mc, f2, bias, truth, overfit), and the design test computes no band pass
probability.

Remediation: add a `band` pilot family (3,200 replicates per band, the two band fit sets of
`long_horizon_properties._band` at their declared law and n). Compute its pass probability under the
two-sided rule, and set the band R from the declared ladder so that it reaches 0.99, as the other
families do. If no R on the ladder reaches it, stop and diagnose per plan 5.3. Correct the 0.9293
sentence in the plan.

### Minor 1. The root-n control rung: keep it, claim nothing from it, pilot the positive rungs

The reading is correct: at R = 1,000 the 99 % Clopper-Pearson interval is at most 0.042 wide, which
is narrower than the 0.05 gap between `coverage_floor` 0.90 and nominal 0.95, so the shipped rule
(`property_verdicts.py:321-324`) passes the 4,000 rung at every true coverage. The rung is a
"resolve" check by the harness's own design, not a failure-detecting control. What to do:

- Keep the rung at R = 1,000. It is the smallest size of the `root_n_rate` slope rows, which are
  the family's failure-detecting evidence (slope equivalent to -0.5 within 0.125 and excluding
  -0.25). Do not lower R to make the rung able to fail; that weakens the slope rows and adds no
  evidence.
- The page and the clause binding say that the 4,000 row carries no claim at R = 1,000. The
  "fixed at size" reason added in `ef4d7a52` should name this, and the page must not list the rung
  as a control.
- The positive rungs have no pilot (progress, session 4: "analytic binomial used instead"). The
  oracle curve predicts coverage 0.952 at the S1 ladder quantity, but the fitted f2 pilot of the
  same quantity at 8,000 reads 0.9375 (`f2.log`, `S1:static_contrast__k4`). Add the 1,000-replicate
  pilots of the 12,000 and 48,000 rungs that plan 5.3 declares, and compute the slope rows' pass
  probability from them.

### Minor 2. F2 ignores the measured coverage

`D.calibration_pass` (`tests/long_horizon_design.py:1162-1181`) sets coverage to
$2\Phi(1.96\rho)-1$. The cloud pilots read coverage up to 0.6 points below that value, for example
`S2:policy_vs_ref__k4` coverage 0.9353 at ratio 0.967 (model 0.9415), and `S2:respond_vs_ref__k3`
0.9363 at 0.979 (`f2.log`). Feed each arm's measured coverage, with its binomial error, into the
F2 product.

### Minor 3. Provisional calibration R and budget

The driver's own reader on the 16 complete S1 arms picks **R = 7,600** (`f2b.log`); F2 is 0.898 at
6,000 and 0.969 at 8,000; REML tau 0.011. S2 with 11 of 17 arms reads about 4,000 to 6,000. No S3
arm has run. The per-replicate SE-ratio scale is 0.032 to 0.038 (median 0.035), which confirms
`SE_RATIO_SCALE = 0.0354`. Update the budget when the local share lands; this is not a defect.

### Minor 4. The S3 cross-fitted scenario carries the wrong comparison label

`canonical_long_horizon_sdr.py:112` declares "matching implementation" for every scenario. The
shipped SDR study overrides its cross-fitted scenario to "different estimator"
(`canonical_longitudinal_sdr.py:256-259`), and so does S2 here. Add
`comparison_overrides={"sdr_categorical_k5_crossfit:*": "different estimator"}` before the
declaration, because the record enters the declaration hash.

### Minor 5. The support-loss and learned-mechanism rows do not record the binding share

Plan 5.2 and 5.6: the `support_loss` page publishes the measured binding share per node beside the
exact one, and `learned_mechanism` records the binding share of its estimated mechanism. The rows of
`long_horizon_properties.fit_key` carry estimate, SE and coverage only (deviation 4 of step 4b).
Add the per-node share (from `diagnostics.support()`) to those rows before the run; it cannot be
added afterwards without refitting.

### Minor 6. The per-node targeting witness never runs on the fallback laws

Plan 4.2 runs the per-node witness "on $L_R$ and on every fallback law". The fast tier runs $L_R$
only, and the progress note says the fallback laws belong to the design driver, but no driver code
runs them (`grep -n witness tests/long_horizon_pilots.py tests/long_horizon_design.py`). Add one
exact part per fallback law, or amend the plan text. The witness is a code property, so $L_R$
carries most of the claim.

### Nits

1. Plan 5.1 writes the outcome arm term as `(1 + 0.1 t)`; code and prototype use `(1 + 0.1 (t-1))`.
2. Plan 5.4 lists `sdr_policy_k5` at 48,000; the 5.4 rule gives 44,000 (code is right).
3. `claims.py:176` publishes `"n": record.n`, which is the smallest scenario n for an X39 record;
   the pages must quote per-scenario n (step 10).

## Deviations in the progress file

| deviation | judgement |
| --- | --- |
| 4a0: `--n` other than the declared n runs every scenario at the override; empty map keeps the hash | acceptable |
| step 2 (a): fast tier on $L_R$ only; D3 rescues node 1 | acceptable for $L_R$; fallback laws: minor 6 |
| step 2 (h): M7 row mutations asserted under the constant mechanism | acceptable: under the known mechanism the estimate is exact for any regression, so the move must be read where the mechanism is wrong |
| step 2 (i): per-node pseudo-outcome shifts asserted at one tenth (smallest 6.66e-5) | acceptable: above the 1e-8 floor |
| step 2 (k): pooled mutations on a 1,500-row draw, M3/leakage/M7a-b closed in session 4 | acceptable |
| step 4a: stub runner with `published_row()` before `stop()` | acceptable |
| step 4a: studies not yet in `registered()` | acceptable until step 10; must land before the PR |
| step 4a: `PRIMARY_N = min(scenario n)` | acceptable (nit 3) |
| step 3: `sdr_policy_k5` 44,000; `POWER_N` 52,000 on $D_\infty$; S3 pattern n from the sampling IF | acceptable: each is the declared rule applied correctly |
| session 4: control-rung pass probability analytic, no rung pilot | acceptable for the control rung; positive rungs need the pilot (minor 1) |
| session 4: items a-d in one commit | acceptable |
| RM42a labels | S1, S2 acceptable; S3 needs the cross-fit override (minor 4) |
| step 4b: necessity families on the row-grouped bias rule | acceptable: positive and control are separate streams at different n, so no displacement exists |
| step 4b: band over means and contrasts | acceptable on tails (`band.log`); its sizing is major 3 |
| step 4b: support-loss arms on the `KnownHorizonMechanism` learner route | acceptable: both arms of a pair use the same route, so the bound is the only difference |
| step 4b: no per-node binding share in rows | fix before declaration (minor 5) |
| step 4b: S3 "untargeted beside transform" pair dropped | acceptable if the S3 page drops the sentence |
| step 4b: type I and power at 52,000 | acceptable |
| step 4b: noise controls on the SE-ratio band without `efficiency_bounds` | acceptable |
| step 4b: parts prefill checkpoints instead of a properties-only run | acceptable; same head and versions required (major 1 applies to property parts too) |

## Design checklist

| question | answer |
| --- | --- |
| law per quantity | section 5.1 rule reproduced by the design test; truths law-free; support floor 1e-6 on every gated path |
| can each control fail at its n | yes: exact d 3.0 to 12.3 against a realized need of about 0.31; MC confirms the 11 sampled controls |
| root-n rung | resolves at any coverage at R = 1,000 by the shipped rule; keep, claim nothing, pilot the positive rungs (minor 1) |
| n ladder, cell sizes | each cell at its own $n_\kappa$; positives at their own stage-A n (M1) |
| replication counts | calibration: S1 needs 7,600; S2 and S3 pending local arms; F2 should read measured coverage (minor 2). Bias, truth-row and overfitting pilots have not run (local share). Band unsized (major 3) |
| every check has something to measure | yes, except the binding share (minor 5) and the 4,000 rung (minor 1) |
| what the local parts must settle | 1,211 f2 parts (5 S2 arms and all 32 S3 arms), 320 bias, 104 truth, 64 overfit parts, about 136 CPU-h, under the key rule of major 1, plus the band pilot of major 3 and the rung pilots of minor 1 |
| budget and split | pilots about 170 CPU-h (34 done), property about 324 at provisional R plus about 4 for S1's R, primary 63 at R 1,200: about 560 CPU-h before the S2/S3 R readings |
