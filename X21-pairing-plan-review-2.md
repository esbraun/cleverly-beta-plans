# Review 2: `adaptive-iptw-pairing` before declaration (plan rev 2 + branch code)

Reviewer: Opus design review, 2026-11-01. Read: `X21-pairing-plan.md` rev 2, review 1, the
study module, runner, regenerate/README, properties module, design test, the gate modules,
drtmle 538a3a2 `adaptive_iptw.R`, `estimate.R`, `fluctuate.R`; `regenerate.py`/`declared_run.py`
hooks; `test_study_provenance.py`. Ran: the design test (14 passed, 5.5 s); `agreement()` on the
30-replicate pilot; probes `_x21p_review2_probe.py` (+ `_x21p_r2/probe_r.R`, `probe_degree.R`),
log `_x21p_review2_probe.log`.

**Verdict: ready after fixes.** The fold injection, composition, nuisance gate and in-sample /
one-step pairing are sound and pass the pilot with 50x to 1e6x margin. Four things must change
before the declaration commit. Section 9's account of the composite cross-fit gap is wrong, and
DESCRIPTIVE drops a verdict the study can keep. The agreement verdict is neither written by the
declared run nor tolerant of the failures the plan budgets. Neither loop's convergence is
checked. The manifest module list fails the provenance test. M3 must also be answered first
(section "M3 and the declaration").

## Major

**M1. The composite cross-fit gap is D9, exactly. It is not "two solutions of the same score",
and it can carry a verdict.**
Section 9 says the numpy transcription "differs from both by about 1 SE on the worst
replicates". It does not. On the pilot's worst `c_l3_crossfit` replicates (rt30 blocks, pilot
permutation), the design test's own `_drtmle` reproduces R to every printed digit, and a 25-line
numpy *slab* loop (fold `k`'s design moved along fold `k`'s own `Qr_k/g`, pooled `eps` solved at
the production arrays) reproduces the package to every printed digit:

| rep, key | R − numpy-drtmle | package − slab emulation | package − R |
| --- | --- | --- | --- |
| 16 `ey[low]` | 0.000 SE | 0.000 SE | **−0.240 SE** |
| 13 `ey[low]` | 0.000 SE | 0.000 SE | −0.176 SE |
| 16 `ey[high]`, 16 `ey[mid]`, 0 `ey[low]` | 0.000 | 0.000 | 0.004, 0.000, −0.012 |

So both sides run their own algorithm faithfully, and the whole gap is the declared tilt
difference. Two conditions amplify it beyond the order-`1/n` claim, and both are visible in the
probe log:
(a) **Close mechanism levels.** On law C l3 arm `low` the composite takes 0.1375, 0.15 and 0.17,
which are 0.10 and 0.15 apart on the logit scale. drtmle tilts each row along its own fold's
covariate, so fold `k`'s training design holds 27 values in three clusters. The clusters nearly
merge after tilting (rep 16: −1.905..−1.898 against −1.891..−1.876). The degree-2 `glm` then
smooths across levels instead of returning cell means. R needs **31 rounds** on that key (4 on
the others), and the package needs 4. The two loops do not solve one score: their `Qr`, and so
their scores, differ.
(b) **A slow-rate step.** `cn_crossfit` moves the response table by `2 n^-1/3`. Its first
natural-course step is `eps = −0.20`, against −0.05 on PD and −0.01/−0.02 on C l1. The gap is
`eps × (Qr_k − Qr_m)`, so it is about `n^-1/3` SE, and the pilot's 0.10 to 0.13 fits that.
The D9 text "targeted form differs at order `1/n`" therefore needs its conditions: the step is
`O(n^-1/2)`, and `Qr` is smooth in `logit g` on the scale of one tilt.
Is DESCRIPTIVE defensible? It does not hide a defect, and the probe shows none on either side.
But it leaves the package's composite slab tilt (`_tilt_fold_slab` with composite bounds)
without any paired verdict. It was also chosen after the pilot had shown those cells failing a
bound declared before the pilot. That move is conservative (it removes a claim and loosens
nothing), but the page must say so. It also drops `c_l1_crossfit`, which passed the declared
0.05 (pilot max 0.0165) and whose levels are well separated (0.12/0.2/0.36 and 0.15/0.2/0.675).
*Fix (preferred).* In the runner, for every cross-fitted targeted key, also run the slab loop
built from drtmle's own primitives: `drtmle:::estimateQrn` per fold on fold-specific designs,
and `drtmle:::fluctuateG` at the production arrays for `eps`, then each slab entry moved by that
`eps` along its own covariate. Label it a runner computation. Pair the package against it at
`AGREEMENT_EXACT`, which the numpy version predicts at about 1e-6. drtmle's own targeted
estimate stays reported with its D9 gap: under 0.05 with a verdict on PD/ST, and descriptive on
the composites. Every cross-fitted targeted cell then carries a 1e-4 verdict, and D9 is
measured rather than tolerated. Cost is about one extra loop per cross-fitted key.
*Fix (minimum).* Correct section 9, the `DESCRIPTIVE` comment (module :197-203) and D9's
wording. Keep `c_l1_crossfit` under the 0.05 verdict. State on the page that the reclassification
followed the pilot. Add a fast-tier witness to the design test: on one `c_l3_crossfit` draw, the
slab emulation matches the package to 1e-6 SE, and the drtmle transcription differs from it.
That pins the gap on D9 in CI.

**M2. The pairing verdict is not produced by the declared run, and it fails on budgeted
failures.**
(i) The module defines `agreement()` but no `extra_artifacts`, `scientific_failures` or
`account_failures`, and `STUDY.extra_artifacts` is empty (module :287-330). `_regenerate`
(`regenerate.py:1459, 1597`) therefore writes no agreement table, hashes none in the manifest,
and prints no agreement failure under the reporting policy. Only similarity, NI and the truth
legs reach the run log, and section 4 says those cannot see a targeting defect. (ii)
`agreement()` sets `complete` to false when any package replicate lacks a drtmle row
(:1030, :1047). A nuisance-gate miss is a recorded failure of the whole (scenario, replicate)
R group, which section 3 item 1 budgets at 1%. One such miss therefore turns every key of that
scenario red on agreement.
*Fix.* Add `extra_artifacts(rows) -> {"agreement.csv": agreement(rows)}`,
`extra_artifacts=("agreement.csv",)`, and `scientific_failures` (the verdict rows with
`passed == False`). Add `account_failures` that excludes replicates with a recorded failure of
either side from the quantile and counts them against `failure_bound`. Redefine "complete" as
"every replicate without a recorded failure is paired". Extend design test (d) with a recorded
failure.

**M3. Neither side's convergence is checked.**
`fluctuateG` silently sets `eps = 0` when its `glm` does not converge or `|eps| > 1e3`
(`fluctuate.R:103-121`). The loop then spins to `maxIter` with no flag, and `adaptive_iptw`
returns no convergence status. The runner never checks drtmle's final `|mean(DngoStar)|`. The
Python side checks `bound_active` but not `stop`/`converged` (module :946-952). The pilot already
has a key at 31 of 100 rounds. An unconverged pair would read as a "defect suspect" in a verdict
cell, or vanish into a descriptive one.
*Fix.* In `run_call`, compute `mean(correction_tmle)` (the score at `QrnStar`, `gnStar`; the
inputs are already there) and `stop()` inside a `study_stage` when it exceeds `TOL_IC`, so it is
a recorded failure. In `_replicate`, raise (recorded) when
`result.extra["adaptive_iptw"].stop != "tolerance"`. Declare both in the README's reading.

**M4. The manifest module list fails the provenance test.**
`test_study_provenance._required(STUDY)` lists `tests/discrete_law_mar.py` and
`tests/discrete_law_multi.py`, which are imported transitively, but `STUDY.modules` omits them.
After the run, registration would fail
`test_the_manifest_names_every_study_specific_module` and force a rerun or a ledger entry. The
gate also records `src/cleverly/estimators/{iptw,reduced}.py` and
`src/cleverly/fluctuation/{mechanism,_score}.py`. The pairing should too, since they decide its
results. *Fix:* add all six before the declaration commit.

## M3 and the declaration (question 6)

The run should not be declared before Eric answers. The replicate rows do not depend on the
answer: `std_error` comes from the plug-in curve either way, and `agreement` reads only the
paired estimates and SEs. The *reading* does depend on it, and the README promises a reading
fixed before any run. The preferred option edits `performance.py` and `comparison.py`, which
this manifest hashes. Made after the run, that edit is a verdict-moving change to a hashed
module, which the provenance ledger cannot call result-neutral. The fallback needs the
expected-red estimated cells named before the run. Either way, the answer goes in the
declaration commit. Smoke item A (`--replicates 20`) can run before then.

## Minor

- m1. Stale text. The module docstring (:14-36) still says "Estimated mechanism, cross-fitted:
  not paired" and "supplies only the folds and … `gn` and `Qr`". `REFERENCE_METADATA
  ["not_paired"]` (:356-360) says "cross-fitted estimated mechanisms" and should say "whose
  learner reads the training data" and copy section 2's list (WT/CL, VL0/VL1,
  `bias/flexible`). The README's Agreement paragraph omits DESCRIPTIVE. The runner header
  (:193-195) says "about 1e-6".
- m2. The range check misses drtmle's floor. `fluctuateG` sets `pred[pred < tolg] <- tolg`, so a
  floored row equals `tolg` and passes `final < lower` (runner :182). Use `<=`. Also check the
  *initial* `gn` lies in `[tolg, 1 − tolg]`, because `trimLogit` trims the offset there. For the
  natural course the package's ceiling is `nextafter(1, 0)` but drtmle trims at 0.99. The pilot
  is unaffected, but the check costs nothing.
- m3. Pilot overlap. `replicate_seed` keys on the scenario's index (`seeds.py:33-36`), and
  b9932fd5 inserted scenarios after the pilot. Scenarios up to `c_l1_crossfit` keep their
  seeds, so pilot replicates 0-29 *are* declared-run replicates for them. The rest of the pilot
  cannot be reproduced from the current module (checked: `c_l3_crossfit` rep 16 differs). Say
  this on the page next to the DESCRIPTIVE note.
- m4. "Built twice, independently" (plan section 2) overstates the composition. `g_lo`, `g_hi`,
  `floor`, `simplex`, every key's `lb`/`ub`, and the natural-course rule that "a missing arm
  reads 0" are Python inputs or copied conventions. The check verifies the arithmetic, not the
  truncation rules. Say so.
- m5. Mutation power is shown on replicate 0 against a q99 verdict. That is adequate for
  systematic defects, and the test should say so. No control covers the runner's own algebra
  (ratio and `paf` curves, ST pooling). A dropped between-stratum term in `pooled()` may sit
  under the 0.05 `se_gap` on ST. Add that mutation or note the limit.
- m6. The gate's `CLIP_BUDGET` analysis covers the gate's cross-fitted cells, not the new
  in-sample ones (`p_rate_insample`, `m_rate_insample`, `pd_regimes_insample`,
  `cn_insample`), where a binding bound is now a recorded failure against 0.01. Extend it, or
  cite the bias pilot's clip counts.
- m7. Review-1 m5/n4 are still open: the Python bias pilot has not been cited yet.

## Nits

- The body/formals identity check (runner :97-100) is still vacuous. `count_calls` counts call
  heads only, and `all.names(...) == "sample"` would also catch `sample` passed as a value.
- The stub scope holds `calls` as well as `sample` (:83, :94). The plan says "only the stub".
- Optional: Python could write each key's effective degree and the runner could assert its
  own. The nuisance gate does catch a declared-degree runner: `probe_degree.R` gives 5e-2 to
  9e-2 against 1e-8, because R's rank-deficient cubic `glm` breaks down numerically. But that
  catch is a recorded failure on every call rather than a fatal error that names the cause.

## Verified as stated

- **M1 (rev 1):** the fold check runs at default control against `iptw_os_nuisance$Qrn`, 1e-10,
  fatal (:188-191). The gate runs at `epsilon = 1e-15`, 1e-8, recorded (:196-204).
- **M5:** the mutations move the pair: flipped tilt and one round in sample, shuffled folds and
  in-sample `Qr` one-step, flipped tilt cross-fitted (test :223-263). The in-sample bound is
  1e-4.
- **M6:** R composes from raw factors (:237-285) and compares at 1e-12, fatal (:358-364). The
  `d` rule and the `s` density are written in R, and a wrong density would fail the gate and the
  1e-10 initial agreement.
- **M4 a, b:** the effective degree is computed in R (:131-135, :159). The cells were added.
  MA's treatment observation factor comes from `LawResponse`, so `ma_crossfit` is data-free.
- **m1:** ST is pooled by `n_s/n` with stacked curves centred at the overall mean
  (:305-315, :437-452), so the between-stratum term is included. **m2:** the permutation check,
  argument check, once-per-call check (:78-92, :177) and parsed-body count (:117) are in place.
  **m3:** one permutation per draw and replicate is shared by targeted and one-step
  (`fold_plan`, `SEED_OWNERS`). **m4:** the Python precondition is in place (:946-952).
  **m7, n3:** done.
- **Pilot recomputed with `agreement()`:** every verdict cell passes. In sample, the q99 is at
  most 1.9e-6. One-step is at most 1.6e-8. PD/ST cross-fitted is 0.0015 to 0.0126 against 0.05.
  All initial gaps are at most 7e-16. The one unwitnessed key is `pd_known_regimes`
  `ey_regime[s]` (0.48 against 0.5), labelled only. The numpy drtmle transcription in the
  design test is faithful to R, which the plan had not established.
