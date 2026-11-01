# X21 follow-up: the `adaptive-iptw-pairing` study (rev 1, 2026-11-01)

Owner: cloud thread u07id6 (cleverly-tmle branch `claude/project-thread-u07id6`). Source plan:
`X21-plan.md` rev 3.9 + rev 4.0, sections 3.5 "Cross-fit pairing", "Pairing rule", "Recode
pairing" and 3.6 (recovered from plans history at `d3480fb^`). TRACKER row 14 lists the study as
"pending (non-blocking, X81 follow-ups)". This plan replaces 3.6's study design where the two
differ, and says why.

## 0. What changed since rev 3.9, and what it forces

1. **Nothing of the pairing study was written.** `draw_folds.R`, `run_study.R` and
   `print_fixtures.R` do not exist on main (`tests/canonical/adaptive_iptw/` holds only the gate
   study's artifacts and `regenerate.py`). No W9 pending fixture exists in
   `tests/canonical/option_fixtures/registry.py`. The study is written from scratch.
2. **Rev 4.0 (fold-wise reduced regression) changed the cross-fitted estimator.** With an
   estimated mechanism, fold `k`'s reduced regression `Qr_k` trains at a row of fold `m` on
   `g^(-k,-m)(W)`. `drtmle::adaptive_iptw` with a supplied out-of-fold `gn` trains `Qr_k` on
   `g^(-m)(W)`, a model that saw fold `k`: exactly the leak rev 4.0 removed
   (`X21-red-cell-diagnosis.md`, about 0.4 SD on law WT). **A cross-fitted fit with an estimated
   mechanism is therefore a different estimator from drtmle's, and it is not paired.** This is a
   new declared difference, D9 (section 5). Every cross-fitted estimated-mechanism row of the 3.5
   pairing table (PD `rate_scaled`, CN, MA cross-fitted, P `correct`/`rate`, M, C cross-fitted)
   moves to its in-sample counterpart, where both implementations run the same algorithm.
3. **Known mechanism, cross-fitted.** The initial `Qr_k` and the one-step form are identical
   (every slab entry is the known `g`). The targeted form differs after the first step:
   cleverly moves fold `k`'s slab along fold `k`'s own covariate `Qr_k / g`, drtmle moves every
   row along its own fold's `Qr_m / g`. The gap is a product of the step `epsilon` (order
   `n^-1/2`) and `Qr_k - Qr_m` (order `n^-1/2`), so order `1/n`. Planning probe
   `_x21p_d9_probe.py` (numpy emulation of `adaptive_iptw`'s loop, law PD known, n = 2,000,
   20 draws, the study's fold construction): cross-fitted targeted `|cleverly - drtmle|` at most
   0.0072 SE (mean -0.0006 SE); one-step 1e-14; untargeted 0. In sample: at most 1e-6 SE (the
   stop rules D3 differ). So known-mechanism cross-fitted keys pair under the 0.15 SD similarity
   margin, and D9 records the order-`1/n` targeted gap.

## 1. Folds: shadow `sample`, no R phase 0

`adaptive_iptw` draws its folds inline (`R/adaptive_iptw.R:129` at 538a3a2):
`validRows <- split(sample(seq_len(n)), rep(1:cvFolds, length = n))`. It calls `sample` nowhere
else (whole file read). Rev 3.6 drew the folds in an R phase 0 that runs before Python. That
needs a three-phase driver (R, Python, R) that the shipped `tests/canonical/regenerate.py` does
not have.

This plan drops phase 0. Python draws, for each R call unit, a uniform permutation `perm` of
`1..n` from the replicate's stream and assigns row `perm[i]` to fold `(i - 1) mod K` (0-based in
Python). That is exactly the partition `split(perm, rep(1:K, length = n))` produces, so the fold
law is drtmle's own (a uniform permutation, dealt round-robin). Python fits through a
study-only `FixedFoldAdaptiveIPTW` (the `FixedFoldDRTMLE` seam, `canonical_drtmle.py:219`) and
writes `perm` into the samples file. The R runner calls a copy of `drtmle::adaptive_iptw` whose
enclosing environment is a child of the drtmle namespace holding one binding, a `sample` stub:

- the stub asserts its only argument is `seq_len(n)` and that it runs once per call, and returns
  `perm`; any other use stops the run (`study_fatal_error`);
- the runner asserts `identical(body(copy), body(drtmle::adaptive_iptw))` and
  `identical(formals(copy), formals(drtmle::adaptive_iptw))` at start: only the lookup of
  `sample` changes, as the DR-TMLE runner's `make_validRows` patch changes only fold
  construction;
- independent check on every cross-fitted call: the runner rebuilds the initial `Qr` by hand
  (one `glm` per fold on the training rows with the call's `glm_Qr`) and compares it with
  `fit$iptw_os_nuisance$Qrn` to 1e-10. A mismatch is fatal: it means the folds did not reach
  drtmle.

For ST (per-stratum R calls) Python draws one permutation per stratum and deals each stratum
round-robin, so the global assignment is a valid K-fold split and each stratum's rows reproduce
that stratum's R call. Rejected: reimplementing R's `sample` in Python (fragile; rev 3.8);
editing the function body (changes the comparator).

## 2. Scenarios

One record, `scenario_n` per scenario, one replication count `R` for all. Every Python fit uses
the gate's construction (`_estimator`: `DesignBasisGLM(degree)`, `g_bounds=(0.01, 0.99)`,
`tol=1e-8`, `max_iter=100`) and the gate's learners, so the paired estimator is the shipped one.
"cf" = cross-fitted at `K = 10` with the section-1 folds; "in" = `cross_fit=False`, `cvFolds = 1`.

| scenario | law, mechanism, n | fit | keys | R calls per draw (`family`) | pairs |
| --- | --- | --- | --- | --- | --- |
| `pd_known_arms` | PD known (H2), 2,000, cf | arms, targeted | `ey0`, `ey1`, `ate`, `rr`, `or` | `a_0 = c(0, 1)`, `gn = list(1 - g, g)` (binomial) | point, SE |
| `pd_known_arms_one_step` | same draws | arms, one-step | same | reads `iptw_os` of the same call | point, SE |
| `pd_known_regimes` | PD known, same draws | regimes, targeted | `ey_regime[never, d, s]`, `ate_regime[d vs never]`, `ate_regime[s vs never]` | `never`: `A`, `a_0 = 0`, `gn = 1 - g`; `d`: `A' = 1{A = d(W)}`, `a_0 = 1`, `gn = g_d`; `s`: one call per arm `a`, `Y' = s(a \| W) Y`, `a_0 = a`, `gn = g(a \| W)` (gaussian) | point, SE |
| `pd_known_regimes_one_step` | same draws | regimes, one-step | same | same calls, `iptw_os` | point, SE |
| `st_known` | ST known, 3,000, cf (per-stratum perms) | arms | `ate`, `ate[V=0..2]` | per stratum, `a_0 = c(0, 1)` (binomial) | point, SE |
| `p_insample` | P correct GLM, 3,000, in | arms | `ey0`, `ey1`, `ate` | one call | point |
| `m_insample` | M correct multinomial, 2,000, in | arms (3) | `ey[...]`, `ate[... vs high]` | `a_0` = the three levels | point |
| `c_l1_insample`, `c_l3_insample` | C oracle (declared estimated), 2,000, in | arms | gate's C keys | standard composite call: `A`, `Y` with `NA`, `gn` = Python's composite | point |
| `pd_regimes_insample` | PD `rate_scaled`, 2,000, in | regimes | as `pd_known_regimes` | as `pd_known_regimes`, Python's `gn` | point |
| `cn_insample` | CN (gate learners), 2,000, in | natural course | `ey_obs`, `ey0`, `par`, `paf` | `ey_obs`: `A' = Delta`, `W' = (A, W)`, `a_0 = 1`, `gn = pi`; `ey0`: composite call | point |
| `rm` | RM (gate learners), 3,000, in | regimes | `ey_regime[d]`, `ey_regime[s]`, `ate_regime[s vs d]` | `d` recode with `Y` `NA`; `s` per arm (gaussian) | point |
| `ma_arms`, `ma_regime` | MA oracle factors, 2,000, in (same draws) | arms; regime `d` | `ey0`, `ey1`, `ate`; `ey_regime[d]` | composite call with `A` `NA` where `DeltaA = 0`; `d` recode | point |

Every R call passes `glm_Qr` equal to the scenario's `DesignBasisGLM` basis: `"qlogis(gn) +
I(qlogis(gn)^2) + ..."` to the gate's degree (standardization is an affine reparametrization, so
the unpenalized fits agree; a saturated design gets aliased coefficients in R and the degree cap
in Python, with equal predictions). `tolIC = 1e-8`, `maxIter = 100`, `tolg = 0.01` (equal to
the lower `g_bounds`; supplied `gn` is already clipped, D2), `family` explicit on every call
(drtmle's default flips to gaussian when `Y` holds `NA`).

Recodes are built in R from the raw columns (`A`, `Y`, `Delta`, `DeltaA`, `W`), the rule
`d(W)` and the density `s(a | W)` written from the law's formula in R. Python supplies only
`perm` and the mechanism at each key (`gn`), the one nuisance R does not refit. So the recode of
every regime, composite and natural-course key is built twice, independently.

Contrasts, ratios, `par` and `paf` are runner computations from drtmle's arm estimates. Their
SEs come from curves the runner rebuilds from `iptw_tmle_nuisance` (`gn` star, `QrnStar`) and
`iptw_os_nuisance`; the runner asserts that each rebuilt single-key variance equals drtmle's
`cov` to 1e-10 before using it. The study page says which values are drtmle output and which are
runner computations. Ratios report on the scale cleverly's rows use (read from the row's
`inference_scale`).

Not paired, and why (one line each on the page): cross-fitted estimated mechanisms (D9); WT and
CL (drtmle's `adaptive_iptw` takes no weights or clusters); VL0/VL1 (condition cells, no
implementation question); `bias/flexible` (the booster is cross-fitted).

## 3. Gates on every replicate

1. **Nuisance gate (the 1e-8 rule of 3.5).** Python writes its initial `Qr` for every key (a
   study subclass captures `_Solved.regression_initial` and `mechanism_initial`; no package
   change). The R runner computes `max |Qr_python - iptw_os_nuisance$Qrn|` over the key's rows.
   Above 1e-8, the runner raises inside `study_stage("nuisance_gate", ...)`, so the replicate is
   a recorded reference failure: excluded from pairing, counted against `failure_bound` 0.01, and
   filled at the adverse bound. More than 1% of a cell lost turns it red. Declared before the
   run.
2. **Fold check** (section 1), fatal.
3. **Curve check** (section 2), fatal.
4. **Targeting witness** (CLAUDE.md nonzero witness): per scenario and implementation, the mean
   `|estimate - initial_estimate|` (targeted or one-step against the untargeted Horvitz-Thompson
   mean) clears `TARGETING_WITNESS_FLOOR`, set from the smoke run before declaration, so the
   pairing compares two corrections that moved. The in-sample probe on CN with an unperturbed
   saturated learner moved nothing; the gate's perturbed learners are used for that reason.

## 4. Verdicts and size

Policy `reporting`; `comparison = "matching implementation"`; `reference = "drtmle"`;
`failure_bound = {"adaptive_iptw": 0.01, "drtmle": 0.01}`; implementation names
`adaptive_iptw` and `drtmle`.

- Paired rows: the shipped similarity rule (99% interval of the paired mean difference inside
  0.15 pooled SD) and the shipped non-inferiority legs, on every key. SEs enter the paired
  calibration leg on the H2 scenarios. On the estimated scenarios both sides' `std_error` is the
  Theorem 1 curve (cleverly's withheld plug-in diagnostic, drtmle's `cov.t`), so agreement there
  is implementation agreement only; the page says no interval is published for those keys.
- Truth rows (`performance-tests.csv`), both implementations, every key. Declared reading,
  before the run: on an estimated-mechanism scenario a red truth row whose bias leg passes and
  whose only failed legs are coverage or SE ratio is a property of the withheld Theorem 1
  diagnostic (conservative on non-H1 laws M and PD), reported with owner `X21-pairing`, not a
  defect suspect. Any other red row (a paired row, a bias leg, an H2 row) is a defect suspect:
  diagnose, fix, re-declare.
- Design test `tests/unit/test_adaptive_iptw_pairing_design.py` (no R): (a) the fold
  construction equals `split(perm, rep(1:K, length = n))` (Python transcription of R's
  `rep`/`split` on small n, including n not divisible by K); (b) the numpy emulation of
  `adaptive_iptw` (the probe, moved into tests) agrees with `AdaptiveIPTW` in sample to 1e-6
  SE on every scenario's call kind and cross-fitted known to 0.02 SE, with a deliberate-mutation
  control (emulation with the production-covariate tilt for the slab, or a shuffled fold vector,
  must exceed the bound); (c) the R basis string equals the Python basis for each degree;
  (d) family-wise pass probability: with every predicted `|b| <= 0.01` (gate design-test values
  for the counterparts), the smallest multiple of 200 for `R` with P(all subject bias legs pass)
  >= 0.95 and P(each H2 calibration leg passes) >= 0.90. Planning: per-row bias pass at
  R = 400 is 0.984, so about 0.4 family-wise over about 55 rows; at R = 800 above 0.999. H2
  truth rows at R = 800: coverage floor (CP lower >= 0.90) and SE sanity [0.8, 1.2], both near 1.
  Planning value **R = 1,000** (the primary-size floor in project memory), raised if (d) asks.

Budget (planning; the smoke measures it): per draw 14 Python fits (5 cheap known-mechanism
cross-fits, 9 in-sample) and 24 R calls, at 0.3 to 1.5 s and 0.3 to 1 s, so 10 to 40 s per draw;
R = 1,000: about 3 to 11 CPU-hours. Cores: `--jobs 12 --reference-jobs 6` (the R calls are
light; memory under 300 MB per worker).

## 5. Declared differences added to `docs/technical-reference/adaptive-iptw.md`

| id | drtmle 1.1.2 | AdaptiveIPTW |
| --- | --- | --- |
| D9 | cross-fitted `Qr_k` trains on the supplied out-of-fold `gn`, which saw fold `k` when estimated; the targeted step moves every row along its own fold's `Qr / g` | fold `k` trains on leave-two-folds-out designs (rev 4.0) and moves its slab along its own `Qr_k / g`. Equal with a known mechanism up to an order-`1/n` gap in the targeted form; a different estimator with an estimated one, so the pairing study pairs estimated mechanisms in sample only |

## 6. Files

cleverly-tmle (branch `claude/project-thread-u07id6`):
`tests/studies/canonical_adaptive_iptw_pairing.py` (record, scenarios, fits, rows, samples),
`tests/studies/adaptive_iptw_pairing_properties.py` (no property cells; the module the driver
needs), `tests/canonical/adaptive_iptw_pairing/{regenerate.py, run_study.R, README.md}`,
`tests/unit/test_adaptive_iptw_pairing_design.py`, descriptions in
`tests/studies/evidence/descriptions.py`, the record in the registry, the gate record's
`pending_reference`/`pending_reason` cleared at registration (result-neutral, declared in
`tests/canonical/provenance-revisions.md` if the manifest records it), docs (study page,
validation grid row, technical page D9 and Validation, red-cell ledger if any red).

## 7. Sequence

1. Plan review (Opus medium), fix findings.
2. Implement; cloud: design test, Python phase smoke with `--skip-r` on 5 draws, targeted
   tests, ruff, mypy.
3. Local queue item A (smoke, disposable): `regenerate --replicates 20` with R. Reads: the three
   fatal checks hold, zero nuisance-gate failures, the targeting witness values, the measured
   cost. A gate failure on any call kind is investigated before declaration.
4. Fix, set `TARGETING_WITNESS_FLOOR` and `R`, declaration commit, Opus medium design review of
   the declared study (project rule), push.
5. Local queue item B: the declared run. Results back to this thread; register; PR; merge.
