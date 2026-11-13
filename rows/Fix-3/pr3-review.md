# Fix-3 PR 3 review: study design re-review and implementation review

Reviewed: cleverly-tmle local branch `fix3-pr3`, `ee572d43` (library and unit witnesses) and
`070cb14d` (study modules, `regenerate.py`, design test), on `11e9227` (PR 2 head). Against plan
rev 6 sections 9.2 to 9.9, `plan-review-5.md`, `pr3-notes.md` and `sources-2.md`. I read the code
in a detached worktree (removed afterwards).

**Hard rule kept.** No estimator was fitted on D1, D2, C1, C2 or C3. I checked their truths and
withheld shares analytically (finite sums and `scipy.integrate.quad`, independent of the module).
I also confirmed by grep that no test or fast-tier path calls `heldout.fit`, `fit_group`,
`generate_property_*` or `draw_and_fit` on them. The only fits I ran were L1 and H1 (diagnosis
laws) and the student and identity-MSM groups, to read attributes.

**Checks run** (4 workers, BLAS threads 1, `PYTHONPATH=<worktree>/src:.`):

- `test_asymmetric_intervals.py` and `test_asymmetric_wald_design.py`: 123 passed (8 s).
- `test_study_provenance`, `test_documentation_api`, `test_serialization`, `test_inference`,
  `test_small_sample_scale`, `test_small_sample_wald_design`, `test_declared_run`,
  `test_property_failures`, `test_registry`, `test_canonical_line_endings`: 2,234 passed.
- `test_small_sample_reference`, `test_structural_model_check`,
  `test_inference_status_registry`: 146 passed.
- The doctests of `delta.py` and `influence.py`: 14 passed.
- `ruff check` and `ruff format --check`: clean.
- numpydoc `validate` on the six new objects: no finding in the enabled checks (`conf.py:86`).
- `STUDY.modules` against `_required_from(...)`: the two sets are identical.
- The set of cells `_cells_of` writes over all groups equals the declared set minus the
  witnesses (65 cells).

The design numbers recompute as declared:

| quantity | value |
| --- | --- |
| largest passing tail count | 193 of 4,000; 103 of 2,000 |
| family pass at perfect calibration | 0.97203 |
| designed chance of no red row | 0.90320, so the red chance is 0.0968 |
| `ho_hurdle_ey1` split pass | 0.92322 |
| tail fire at one-sided rates 0.040, 0.045, 0.050, 0.055 | 0.004, 0.152, 0.678, 0.969 |
| width-clause midpoints | 1.0785 and 1.0788 |

Not run, because the permission classifier refused it (twice, as it did for the implementer):
the driver smoke, and a rule-parity read on gaussian diagnosis fits. See M1.

**Totals: 0 blocker, 1 major, 6 minor, 5 nit.**

## 1. Study design re-review (plan 7 item 7)

### Held-out laws as specified

Every constant in `asymmetric_wald_laws.py:315-385` and `sample` (`:392-426`) matches plan 9.5:
`P(V)`, `W | V` (`l1.P_W_GIVEN_V`, `C2_PW`), every linear predictor, the gamma shape and scales
1.6/1.0, the Laplace scales 1.2/0.8, Beta `phi = 5`, and n of 3,000, 2,000, 2,500, 2,000 and 2,500.
The fits (`:580-623`) are the declared ones and are identical to the diagnosis fits
(`small_sample_laws.diagnosis_fit`, `h1_fit`):

- correct models: logistic, or linear in numeric `(A, W, V)`;
- in sample, with `g_bounds = (0.01, 0.99)` on the stratified laws and the default on D2.

`numpy.random.Generator.laplace(0, scale)` takes `b` as its scale, which matches
`laplace_central`. `rng.gamma(2, 1) - 2` is the centred gamma error. `_discrete_w` inverts the
cumulative row correctly.

C2's outcome resolves to `"gaussian"` (`data/validate.py:462-471`: binomial only for a 0/1
outcome), so its estimates carry no bounds (`parameter_bounds`, `influence.py:165`). The family
check in `rule_columns` (`asymmetric_wald.py:457`) therefore holds and cannot turn every C2 fit
into a failure.

### Truths exact

Independent recomputation agrees with the module and the plan to 6 decimals. Truths:

| law | estimand | truth |
| --- | --- | --- |
| D1 | `ey[1][V=2]` | 0.107487 |
| D1 | `ey[0][V=2]` | 0.303670 |
| D1 | `ate[V=2]` | -0.196184 |
| D1 | `ate[V=0]` | -0.217196 |
| D2 | `ey[1]` | 0.638121 |
| D2 | `ey[0]` | 0.923855 |
| D2 | `ate` | -0.285734 |

D1 and C2 are finite sums. D2 uses 80-node Gauss-Hermite quadrature, which equals adaptive
quadrature at machine precision. C1 and C3 are closed form (`E[W] = 0`), and C2 is closed form
with `E[W | V = 2] = 2`.

The design counts also agree:

| quantity | value |
| --- | --- |
| D1 stratum-2 treated rows | 60.46 |
| D1 stratum-2 treated events | 6.79 |
| D1 constant-cell probability | 1.116e-3 |
| D2 untreated rows | 109.8 |
| D2 untreated non-events | 9.69 |
| D2 constant-cell probability | 6.07e-5 |
| D2 default-bound tail | 9.69e-5 |

### Cells, families, clauses, margins and budgets

The cells, families, clauses, margins and budgets are implemented as declared:

- **Gated cells.** The 12 gated cells are plan 9.5's: nine in `heldout_coverage` and three in
  `owner_coverage`. There are 16 reported cells, 37 control rows and 2 witnesses
  (`asymmetric_wald.py:292-327, 510-522`).
- **R and the legs.** `REPLICATES = 4,000` and `LEG_REPLICATES = 2,000` (`:82-83`). The legs read
  `replicate < 2,000` by index. The lower leg counts withheld and lost fits as misses, and the
  upper leg reads shown fits only. Both are 99% Clopper-Pearson against `(0.92, 0.98)`
  (`asymmetric_wald_properties.py:524-537`).
- **Tail clause.** It reads all fits, shown only, 99% CP lower end at most 0.040 per side
  (`:538-545`, `:460-466`).
- **Width clause.** `WIDTH_THRESHOLD = 1.08` on `c3_ey1` and `c3_ate`. The bootstrap follows the
  R6-1 spec exactly (`:469-493`, `:576-583`):
  - the statistic is a ratio of sums over shown fits;
  - the resample is paired, with replacement;
  - B is `Margins.bootstrap_replicates` (10,000);
  - the seed is `stream_seed(STUDY, "width_ratio", cell)`;
  - the bound is the 0.995 percentile.
- **Paired gains.** The bound is the exact conditional 99.5% lower bound, at least `b >= 8` when
  `c = 0` (`:450-452`, `:695-696`).
- **Family numbers.** The family pass of at least 0.972 and the designed red chance of at most
  0.097 recompute as stated (`asymmetric_wald.py:863-880`). Each number of the three planning
  outputs is pinned by the design test.

### Failure accounting

The failure accounting matches the notes and is sound:

- **Lower leg.** A lost fit among the first 2,000 may be a cover or a miss, and the worst case is
  all misses (`properties.py:838-862`).
- **Upper leg.** A lost fit is absent by declaration.
- **Tail clause.** Each lost fit is a one-sided miss on the side read, added to both the count and
  the shown total (`:883-900`).
- **Gain.** Lost fits are added to `c` (`:903-924`).
- **Failure bound.** `FAILURE_BOUND = 0.01` equals `STUDY.failure_bound`.
- **H2.** `expected_failed` is read against `h2_empty_cell`. The design test runs a full
  `property_accounting` over the declared clauses with a lost fit among the first 2,000.

### Seeds

The seeds are distinct named streams:

- The primary uses `replicate_seed` with entropy `SEED = 2026111301`.
- The property draws, `width_ratio` and `se_ratio` use `stream_seed` with the label hashed and
  entropy `RESAMPLING_SEED = 2026111302`. Labels are distinct per group (`boundary_2000` and
  `boundary_1000` differ) and per cell.
- The design test asserts disjointness from study 1's seeds.
- The sampler checks' seeds 1 and 2 are not stream outputs, and they draw 200,000 rows, never a run
  size.

### Controls and witnesses

The controls and witnesses are meaningful:

- **Differences** take identity normal, range-logit (`atanh`), logit-t and the two-sided
  Cornish-Fisher shift at `z`. Each is a construction the plan rejected, or today's interval, so
  a gated pass beside a failing control shows discrimination.
- **Continuous targets** take identity normal, the capped t and the Cornish-Fisher shift. The
  capped t is the nested comparator of the paired gain.
- **Witnesses.** `sign_flip_witness` (`-a` on H2) and `mover_swap_witness` (mirrored arm sides on
  H1) are read through the tail clause, the only instrument that sees them. Their powers are
  0.996 and 1.0.
- **Rows.** The witness and control rows are DIAGNOSTIC and never re-declared.

### Primary

**The primary is acceptable, and I recommend keeping it.** The plan names none; the primary is
`boundary_v2` `ate[V=2]` under MOVER at n = 2,000 and R = 1,000, with the shipped identity
interval in `primary-shipped.csv`. Four reasons:

1. It continues study 1's primary: the same law and estimand, a different seed, and today's
   interval published beside it.
2. The study is `reporting`, so the primary gates nothing.
3. The plan's evidence is the property families.
4. Most usefully, the primary uses no held-out law. The shared driver runs the primary phase
   before the property phase (`tests/canonical/regenerate.py:2443-2546`), and a smoke
   (`--replicates` other than 1,000) skips the property phase (`:1086-1097`). So with this
   primary, the driver smoke cannot fit a held-out law. A held-out primary (`d1_ate`, say) would
   break that and should not be chosen.

### Falsifiers are read by code

`falsifiers.csv` is written by the property hook (`properties.py:396-437, 750-823`):

| falsifier | cells | reading |
| --- | --- | --- |
| `mover` | `d1_ate`, `d2_ate` | lower leg or tail clause |
| `skew` | `c1_ey1`, `c1_ate`, `c2_ey1` | lower leg or tail clause |
| `means` | `d1_ey1`, `d2_ey0` | any leg or tail clause |
| MOVER against identity | `d1_ate` and `d2_ate` pooled | lower bound of `c/(b+c)` above 1/2 |
| width | `c3_ey1`, `c3_ate` | bootstrap upper bound above 1.08 |

Each row has a `fired` column, and the declared red-cell reading in `regenerate.py` names the
consequence. One detail is in m4.

## 2. Implementation review

**Correctness against the sources.** Each new function matches its source:

- **`curve_acceleration`** (`influence.py:886-932`) is DiCiccio-Efron (6.6),
  `(1/6) sum u^3 / (sum u^2)^{3/2}` (sources-2 Verdict 3). It equals `gamma_hat / (6 sqrt m)`
  exactly, as T26 pins. It returns 0.0 for a zero or empty curve and is centred over `rows`.
- **The sign convention is right.** The studentized-mean Edgeworth term is
  `+m^{-1/2} gamma (2x^2+1) phi(x)/6`, so `T_{0.975} = z - aK` and `T_{0.025} = -z - aK`. The
  corrected interval is therefore `[psi - se(z - aK), psi + se(z + aK)]`, and the hull widens the
  upper side when `a > 0`, which is what `skew_widened_ci` does (`delta.py:391-461`). `K` is taken
  at `z` while the quantile is `t`, as plan 9.3 says.
- **`mover_ci`** (`delta.py:497-583`) at `r = 0` is Tang (2021) display (1) (sources-2 section 8).
  The correlation term follows the plan's derivation. `max(., 0)` only absorbs rounding, because
  for `|r| <= 1` the argument is at least `(h_1 - h_0)^2`.
- **`implied_correlation`** (`delta.py:464-494`) relies on the identity that the difference's
  curve is the difference of the arm curves, which holds exactly here. On an H1 plain-TMLE fit (D2's
  path) I found `max|IC_ate - (IC_1 - IC_0)| = 0.0`, and the implied `r` equals
  `corrcoef(IC_1, IC_0)` to 1e-15. The design test covers L1 stratified fits (D1's path).

**Edge cases.**

- **Clipping.** `r` is clipped to [-1, 1]. Non-positive or non-finite arm variances give `nan`,
  and `mover_ci` then returns `nan` before its range check.
- **SE.** An SE of 0 gives a zero-width interval, as in `wald_ci`. A negative or non-finite SE, or a
  non-finite `a`, gives `nan`.
- **Containment.** An arm interval that does not contain its estimate raises.
- **`acceleration` is `None`** when the estimate is clustered or its variance is not positive and
  finite. It reads the same carrying rows and centring as `small_sample_df` (`_carrying_curve`,
  `influence.py:1176-1205`).
- **The field.** It is `init=False, compare=False, repr=False`, so `dataclasses.replace`
  recomputes it. It enters `_cache_token`, which is a cache key and allowed. Pickling restores it.
- **Range-logit arms.** The study's `_range_logit` equals `estimate.ci` to 1e-12 (design test).

**No shipped default change.** `ci`, `_wald_interval` and `effective_df` are untouched.
`test_the_acceleration_does_not_move_the_shipped_interval` and the difference check in
`test_the_shipped_arm_intervals_make_mover_asymmetric` pin that.

**Nonzero witnesses and mutation controls.** These are present for:

- the centring;
- the estimate's row mask;
- the sign, the two-sided shift and the absence of widening;
- the correlation term (with an explicit nonzero witness: each limit moves by more than 0.02 or
  0.005);
- the swap of arm sides;
- the sign of `r`.

One branch has no witness (m2).

**numpydoc.** The `name : type` form is used throughout. The field sits under `Attributes` like
`small_sample_df`, and the examples are deterministic and fast.

## Findings

### Blocker

None.

### Major

**M1. The driver path has not run for this study. Run it, on non-held-out groups only, before
declaring.**

- **Where:** `tests/canonical/regenerate.py:2443-2600` and `declared_run.py:202-227`.
- **Why it matters:** the implementer's smoke covered `draw_and_fit`, `extra_artifacts`,
  `generate_property_artifacts(groups=SMOKE_GROUPS)` and the falsifier hook. Not covered:
  - the driver's primary phase: `validate_replicates` on the extra columns, the summary and
    performance tests on MOVER rows, `write_manifest`, the `extra_artifacts` and
    `property_artifacts` sets;
  - the property phase after the fits: `stamp`, `set_aside`, `reconcile`, `property_accounting`
    with real failure records, and `correct_properties`.
- **The risk:** the property phase runs after the primary. A crash in the second group above would
  come after the held-out fits exist (checkpointed under `--keep-cache`), which makes any fix a
  post-look commit.
- **Fix, two commands, both held-out-safe by construction:**
  1. `python tests/canonical/asymmetric_wald/regenerate.py --replicates 3 --output <scratch>
     --jobs 4`. With `--replicates != 1000` the driver sets `skip_properties`
     (`regenerate.py:1086-1097`) and writes empty, schema-bearing property files (`:2202-2219`).
     So it fits only the primary scenario, `boundary_v2`, a diagnosis law. **The implementer's
     worry that this command fits the held-out laws is unfounded**, and no `--groups` filter is
     needed for it. It exercises everything up to the manifest.
  2. A scratch (uncommitted) script that drives the real post-fit path on the smoke groups, with
     a budget large enough to make H2 failures likely, or with one replicate patched to raise:

     ```python
     import argparse, functools, types
     from pathlib import Path
     from tests.canonical import regenerate as g
     from tests.studies import asymmetric_wald as s, asymmetric_wald_properties as p
     shim = types.SimpleNamespace(**{k: getattr(p, k) for k in dir(p) if not k.startswith("__")})
     shim.generate_property_artifacts = functools.partial(
         p.generate_property_artifacts, budget=400, groups=s.SMOKE_GROUPS)
     out = Path("<scratch>"); out.mkdir(parents=True, exist_ok=True)
     paths = {n: out / n for n in ("property-replicates.parquet", "properties.csv", "falsifiers.csv")}
     g._property_artifacts(shim, argparse.Namespace(skip_properties=False, jobs=4),
                           s.STUDY.artifacts, paths, s.STUDY)
     ```

     `groups is not None` skips the declared-cell completeness check. I verified that check
     statically: the cells written over all groups equal the declaration minus the witnesses.
- **Needed before the declaration?** Yes, item 1 at least: it costs seconds and needs no held-out
  law. Item 2 is strongly recommended (about 400 x 9 x 0.03 s, about 2 minutes on 4 cores). If
  the permission classifier keeps refusing these commands, Eric (or a runner) should run them
  locally and record the output paths in `progress.md`. A committed `--smoke-groups` flag is not
  needed: item 1 already excludes the held-out laws, and item 2 is a disposable script.

### Minor

**m1. `publish_run` does not copy the property failure files** (`declared_run.py:127-135`).

- **Is a fix needed before the run?** No. Study 1 copied them by hand, and its manifest hashes
  matched (`impl-review-registration.md`).
- **What the runner brief must say:** with H2's expected 6 failures at R = 4,000 (`P(0)` is about
  0.0025), the brief must tell the runner to copy `property-failures.csv`,
  `property-failure-accounting.csv` and `property-failure-witnesses.parquet` from `$OUT`, and to
  check every manifest hash against the committed files.
- **Optional fix** (4 lines, harness only, result-neutral): in `publish_run`, treat
  `PROPERTY_FAILURE_FILES` like `OPTIONAL_ARTIFACT_NAMES`, copying each one that exists and
  unlinking stale ones in `here`. If it is made, make it before the declaration commit, so the run
  comes from one commit.

**m2. `ParameterEstimate.acceleration`'s covariance-rule branch has no witness**
(`influence.py:1199-1205`).

- **The gap:** the mutation `centered=self.covariance_rule == "centered"` to `centered=True`
  survives every test.
- **Correct behaviour:** under `covariance_rule="second_moment"`, `_acceleration` must equal
  `curve_acceleration(curve, rows=curve != 0, centered=False)`. I checked that it does (0.023776
  against 0.021383 centred, on a curve off zero).
- **Fix:** add that assertion, with a mutation control, to `test_asymmetric_intervals.py`.

**m3. The vector-rule parity covers the binary constructions only**
(`test_asymmetric_wald_design.py:320-327`).

- **The gap:** `test_the_vector_rule_is_the_library_rule` uses L1 rows (`mover`, `range_logit`).
  The `skew_t` dispatch of `candidate_interval(..., "rule")` is checked only on synthetic rows
  against `skew_widened_ci`, never against `rule_columns` on a fit. The pieces it would check:
  the `capped_df` treatment of a `None` or infinite `nu`, `plugin_std_error`, and the estimate's
  own `small_sample_df` and `acceleration`.
- **Fix:** add a fixture of three fits each of a gaussian diagnosis group (`student`, and
  `identity_msm` for the coefficient path), and assert `candidate_interval(rows, "rule")` equals
  `rule_lower` and `rule_upper` to 1e-12.
- **Note:** I could not run this read (the classifier refused it). The implementer's smoke wrote
  these rows, but did not compare them.

**m4. The falsifier rows read the tail clause as complete case** (`properties.py:721-723, 776-787`).

- **The gap:** `falsifier_table` summarizes the stamped rows, but `cell_readings` counts tails over
  the fits present only. A lost held-out fit is therefore never a one-sided miss in `falsifiers.csv`,
  while the lower leg counts it as a miss and the gated rows' accounting counts it on both sides.
- **Expected impact:** held-out failures are expected to be about 0, so this will almost surely
  not matter.
- **Fix, either of:**
  - in `tails_fail`, add `failed_replicates` to the count and the shown total on each side, which
    is the accounting's worst case;
  - or state in `regenerate.py`'s red-cell reading that the falsifiers' tail clause is complete
    case and their lower leg counts lost fits as misses.

  Decide before the declaration either way.

**m5. Two facts in `pr3-notes.md` are wrong** (they must not be copied into the declaration text):

- There are **37** control rows, not 40: 3 differences x 4, plus 2 means x 2, plus 7 continuous x 3.
- The `width_ratio` stream's entropy is `RESAMPLING_SEED = 2026111302` (`stream_seed` reads
  `record.resampling_seed`, `seeds.py:78`), not 2026111301. The code and `regenerate.py`'s
  docstring are right.

**m6. The sampler moment checks are acceptable, but thin** (`test_asymmetric_wald_design.py:663-723`).

- **Why they are acceptable:** they read observed variables only:
  - `P(V = 2)`;
  - `P(A = 1 | V = 2)`;
  - the unadjusted arm means in stratum 2;
  - the residual variance and skewness of `Y - Q(A, W, V)` per arm.

  They compute no estimator, no SE and no interval, use seeds outside the run's streams, and draw
  200,000 rows, never a run size. They carry no information about any gated reading, and they
  belong in the fast tier as sampler checks. This answers the open question: **yes, acceptable.**
- **What is missing:** a check of the covariate laws: `W | V` for D1 and C2, and `P(V)` for
  `V = 0, 1`. Also missing: C1 and C3's `W ~ Uniform(-1, 1)`, and D2's `W ~ N(0, 1)`. A wrong `W`
  sampler would shift the truth undetected.
- **Fix:** add the frequencies of `W | V`, or the first two moments of `W`, at the same tolerances.
  This is optional, but cheap.

### Nit

- **n1.** `skew_widened_ci`'s math block calls the margin `r` (`delta.py:405-408`), while
  `mover_ci` uses `r` for the correlation. Use `m`.
- **n2.** In `curve_acceleration`'s docstring, "changes sign with it" (`influence.py:893-894`)
  should read "changes sign under a negative rescaling".
- **n3.** `cornish_fisher_factor` is in `delta.__all__` but not in `cleverly.inference.__all__`,
  while its three siblings are in both. Export it or keep it module-level, consistently.
- **n4.** `implied_correlation` clips silently. The identity is exact for every fit this study
  makes, so nothing clips in practice. The audit (plan 9.8) could still record the unclipped value
  once per study, to show that.
- **n5.** The T27 mutation harness accepts a mutant when it fails any one of the two witnesses
  (`failures >= 1`). That is adequate, but naming the witness each mutant must fail would make the
  control sharper.

## Answers to the implementer's open questions

1. **The primary choice:** acceptable; keep it. See section 1: it continues study 1, the study is
   reporting, and a diagnosis-law primary keeps the driver smoke held-out-safe.
2. **`publish_run` and the property failure files:** no fix is needed before the run. Copy the
   files by hand and verify the manifest hashes (m1). The 4-line fix is optional; if it is made,
   make it before the declaration commit.
3. **The sampler moment checks on 200,000-row draws of the held-out laws:** acceptable. They read
   no estimate or interval (m6), and adding covariate checks is suggested.
4. **The driver smoke:** `regenerate.py --replicates 3 --output <scratch>` fits no held-out law
   (`regenerate.py:1086-1097`) and should run. A disposable post-fit script on `SMOKE_GROUPS` is
   recommended (M1). Neither needs a committed filter.

## Declare: GO after fixes

GO once M1 is done: the driver smoke runs clean, and preferably also the post-fit smoke on the
smoke groups. m4 must be decided (fix it, or state the reading) and m5 corrected in the
declaration text. m1 to m3 and m6 can land in the declaration commit or stay as recorded
follow-ups. None of them touches a held-out law or moves a declared number.
