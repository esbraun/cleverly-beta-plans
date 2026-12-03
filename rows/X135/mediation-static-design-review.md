# X135 (4): design review of the `medoutcon` comparator of `mediation-static` (2026-12-03)

Reviewed: `rows/X135/mediation-static-design.md`, plus the code it describes on cleverly-tmle branch
`claude/project-thread-nybilo` @ 3f71c38e. The checkout was read only; nothing in it was edited. Sources:
`medoutcon` @ 307b5767 (`R/medoutcon.R`, `R/estimators.R`, `R/fit_mechanisms.R`, `R/utils.R`).
`sl3` 1.4.5 @ 4bb008e6 came from the r-universe tarball already in the scratchpad (`sl3.tgz`:
`R/Lrnr_base.R`, `R/sl3_Task.R`, `R/variable_type.R`, `R/Lrnr_glm_fast.R`), so the sl3 API was
read first-hand rather than recalled. Plan X5 section 5.5 was also read. Python checks ran in the
cleverly-tmle venv, with scripts in
`/tmp/claude-0/-home-user/24356e68-f669-564c-837a-8f146d7d3304/scratchpad/review135/`. Targeted test:
`tests/unit/test_mediation_static_reference.py`, 14 passed.

## Findings

### B1 (blocker): `medoutcon` swaps `b(a', 1, .)` and `b(a', 0, .)` in about half of the law-S replicates, and the mirror does not model it

**Evidence.** `fit_nuisance_v` (`R/fit_mechanisms.R`) builds the v pseudo-outcome with
`lapply(unique(train_data$Z), function(z_val) ...)` and then assigns the results by position:

```r
b_pred_A_prime_Z_zero <- v_pseudo[[1]]$b_valid
b_pred_A_prime_Z_one  <- v_pseudo[[2]]$b_valid
```

`unique()` returns values in order of first appearance. When the first training row of a fold has
`Z = 1`, the column labelled `Z_zero` therefore holds `b(a', 1, M, W)`, and the reverse holds for
`Z_one`. The sum `v_pseudo` is symmetric, so the EIF and the SE are unaffected. `est_tml` is not.
It reads `cv_eif_est$b_prime_Z_one` and `b_prime_Z_zero` by label in three places: the b tilt
(`c_star_Z_one` and `c_star_Z_zero` go to the wrong curves), the final substitution
`v_pseudo <- b_Z_one * q + b_Z_zero * (1 - q)`, and the v intercept tilt fitted to that
substitution. The TML estimate is then pulled toward
`E[b(a',0) q + b(a',1)(1 - q)]`, which differs from the target by `(b1 - b0)(1 - 2q)`.

origami's `folds_vfold` training sets are `which(folds != v)`, in ascending order. This is from
memory of origami 1.0.7, and the conclusion does not depend on it. So the first training row is
row 1 of the input in nine of the ten folds. The runner sorts by `row`, so row 1 is the draw's
first row. In the 1,200 S draws, 54.2% have `Z = 1` in row 1. S0 is unaffected: there `unique()`
has one value.

The NumPy mirror always uses `b_one = b(a', 1)`. I patched it to swap `b_one` and `b_zero` in any
fold whose first training row has `Z = 1` (`review135/swap.py`) and reran all 1,200 S replicates
with the same seeds as `medsweep.parquet`:

| S row | shift when row 1 has Z = 1 (subject SD) | paired mean diff (SD), mirror -> mirror+swap | coverage, mirror -> mirror+swap |
| --- | --- | --- | --- |
| theta11 | -1.81 | -0.03 -> -0.89 | 0.948 -> 0.713 |
| theta10 | -1.38 | -0.01 -> -0.71 | 0.930 -> 0.779 |
| theta00 | +0.92 | -0.03 -> +0.47 | 0.944 -> 0.887 |
| ide | -1.70 | +0.01 -> -0.82 | 0.943 -> 0.731 |
| iie | +0.38 | -0.01 -> +0.20 | 0.921 -> 0.905 |
| ite | -1.90 | +0.00 -> -0.90 | 0.947 -> 0.706 |

The design table is therefore not a prediction of the R run as designed: every S `medoutcon` truth
row would be red.

The gates do not catch this the way one would hope. I fed the swapped rows through the record's
own `independent_performance_tests` and `comparison.equivalence` (`review135/superior.py`). Every
S paired row fails similarity (margin utilization 1.3 to 6.0), yet every row reads **"superior",
passed = True**. The coverage-superiority route (`coverage_difference_lower > 0`, subject valid,
RMSE and calibration legs held) overrides the similarity failure. The only gates left that catch
the defect are the reference's own truth gates: "reference validity", "independent performance"
and "failure accounting". Under option (a) of open question 1 all three are waived for
`medoutcon`, and the run would publish "cleverly superior to medoutcon" on law S over a comparator
bug.

**Fix.**
1. Work around the defect without changing the estimator. For S, the runner hands `medoutcon` the
   rows with `Z = 0` first: `frame <- frame[order(frame$Z, frame$row), ]`. Every fold's first
   training row then has `Z = 0` and `unique()` yields `c(0, 1)`. Folds are drawn at random over
   positions, so this changes nothing else. Both contrasts of an effect see the same order, so the
   effect EIF differences stay aligned. State the workaround in `REFERENCE_METADATA`
   (`reference_construction`) and in the record docstring as a documented difference, and name the
   upstream line. Alternatively, pin a later `medoutcon` commit that fixes the label rule, if one
   exists; that could not be checked here. Report the issue upstream either way.
2. Give the mirror the same label rule (swap when the first training row has `Z = 1`), so that it
   mirrors `medoutcon`'s actual behaviour. Add a unit test: on Z-sorted input the rule never fires
   and the mirror is unchanged; on unsorted replicate 0 it fires and moves S theta11 by more than
   one SD. That test is the nonzero witness the project rules require for a guard that vanishes
   when it works.
3. Smoke control: one smoke arm runs S unsorted and must show the S theta and effect rows' paired
   mean difference beyond the margin. This shows the workaround is load-bearing in R and not only
   in the mirror.

### B2 (blocker): the image lacks `speedglm`, and every `medoutcon` call constructs `Lrnr_glm_fast`

**Evidence.** In `medoutcon()`, `d_learners` defaults to `sl3::Lrnr_glm_fast$new()`. The runner
does not pass `d_learners`, and `est_tml_args <- list(..., d_learners = d_learners, ...)` forces
that default on every call, both S and S0. On S0, `cv_eif` also builds `Lrnr_glm_fast$new()` for
`q` and `r` explicitly. `Lrnr_base$initialize` calls `private$.load_packages()`, and
`Lrnr_glm_fast` declares `.required_packages = c("speedglm")`. `BBmisc::requirePackages` defaults
to `stop = TRUE`, so the constructor errors when `speedglm` is absent. `speedglm` is in neither
sl3's nor medoutcon's `Imports`, and the Dockerfile's `install2.r` list does not include it.

The harness turns a plain R error into `_fatal`, so the first replicate would stop the run. The
smoke would catch this, but only after the 20-to-40-minute image build.

**Fix.** Add `speedglm` to the `install2.r` line. Check that the rocker 4.5.2 snapshot still
carries it; if CRAN has archived it, install the pinned archive tarball. Optionally pass
`d_learners` explicitly so the dependency is visible in the runner. The S0 `q` and `r` override
still needs `speedglm`.

### M1 (major): the smoke does not verify the R side, and R cannot run anywhere else

**Evidence.** The unit tests check only what the R files transcribe: law coefficients, contrasts
and quadrature, each read back with regexes. Nothing executes `u_feature`, `v_feature`, `law_h1`,
`law_r1`, `matched_design` or the R6 learner. The smoke as designed measures cost and the two
input-side mutations. Neither mutation can detect an R learner error, and a wrong `u` is
second-order in every estimate, so it is invisible to the comparison by construction. B1 shows
what an unverified R path can hide.

**Fix.** Add an R-against-mirror parity arm to the smoke, on all 10 smoke replicates per law, with
shared folds:
- Immediately before each `medoutcon()` call, save `.Random.seed`, compute
  `origami::make_folds(n = n, fold_fun = origami::folds_vfold, V = 10)`, and restore the seed.
  `make_folds` is the first RNG draw inside `est_tml`, so this reproduces medoutcon's own folds.
- When a smoke-only environment variable is set, write the fold ids to a side file.
- Feed them to `contrast_fit`, which already takes `folds`.

Gate the smoke on agreement to about 1e-6 in every estimate and SE, with B1's label rule in the
mirror. This validates the R learners, the task column names, the counterfactual predictions and
the mirror in one step. Until it passes, the mirror's margins are not a prediction of the R run.

### M2 (major): open question 1. Recommend (b) with a pre-written trigger, never unscoped (a)

**The probability, re-estimated.** The R run uses the same 1,200 draws as the mirror. Only the
folds differ, so binomial uncertainty is largely shared, and fold noise is what matters. I reran
the mirror on S with a second fold seed (`review135/altseed.py`). S iie covered 1,105 of 1,200
both times, with 22 discordant replicates; theta10 covered 1,116 and then 1,117. The coverage gate
at n = 1,200 needs at least 1,107 hits (Clopper-Pearson 99% lower bound 0.9005).

With a fold-induced SD of about 3 hits around 1,105, P(S iie red) is about 0.6 to 0.7, not 0.5. It
is reached by coverage only: bias is -0.02 SD and the SE ratio of 0.943 is inside the sanity band.
theta10 sits nine hits above the threshold with a fold SD of about 2, so P(red) is near 0. The
note's "(or theta10)" can go.

All of this assumes B1 is fixed and the M1 parity check holds.

**Why not (a).** `accepted_reference_failure` is all-or-nothing. It removes `medoutcon` from
"independent performance", drops "reference validity", and filters reference rows out of "failure
accounting", on all 12 cells in both laws. B1 showed that those three gates were the only thing
standing between a comparator bug and a published "superior" verdict, and they would be equally
blind to a SE-only defect on S0 (the calibration leg is directional and favours the subject). On
top of that, the declaration raises when every row is valid, which has a probability of about 0.3
to 0.4. A full rerun costs as much under (a) as under (b).

**Recommendation: (b).** Run without the declaration. Write the trigger into the design note now,
before the run, so the later exception is pre-registered rather than post hoc. The exception is
declared only if all of the following hold:
- the refusal lists only `medoutcon` S iie rows;
- those rows appear under all three gates: "independent performance", "reference validity" and
  "failure accounting" (the note currently names only "reference validity");
- the red is coverage only, with bias and SE screen green;
- every paired row passes as "equivalent" or "superior".

Anything else is diagnosed, not declared.

Count the rerun against the stop rule. Two full runs at the upper estimate of 27 CPU-h exceed the
50 CPU-h rule, so restate the rule per run, or as twice the smoke-measured cost.

**Better, if the owner will touch the driver (c).** Make the exception cell-scoped: add a mapping
of `(scenario, estimand)` to reason, and exempt only those cells from the three gates. For an
exception declared before the run, replace the stale-exception raise with a run note: the driver
cannot tell a stale exception from an unrealised permitted one. Then declare S iie now.

### m1 (minor): the paired verdict word will read "superior" on S ide and iie, not "equivalent"

**Evidence.** Pairing the unpatched mirror through `equivalence()` gives `coverage_difference_lower`
of 0.002 (ide) and 0.006 (iie), both above 0. The conclusion is therefore "superior", driven by
`medoutcon`'s coverage shortfall; theta00, theta10, theta11 and ite read "equivalent". These are
margins of a few thousandths, so the word can flip between runs.

**Fix.** Predict both words in the design. Do not hard-code "equivalent" in the evidence-page text.

### m2 (minor): pins (open question 4)

Printing the archive sha256 rather than checking it is acceptable. GitHub archive bytes are
generated on demand and have changed before (the 2023 compression change), so a checked digest
can break a rebuild of identical content. The commit SHA is already a content pin on the git tree.
The Dockerfile bytes and the image content key are gated in the manifest.

Record the two printed digests in `REFERENCE_METADATA` (or the run notes) at registration. Do not
write them into the Dockerfile.

One build-side uncertainty: `R CMD INSTALL` on a GitHub archive whose top-level directory is
`sl3-<sha>`. I expect this to work, since the package name comes from `DESCRIPTION`, but only the
build confirms it.

### m3 (minor): a rare R error stops the whole run instead of being recorded

`logistic_fit` and `least_squares` call `stop()` on non-convergence or rank deficiency. The
harness records only `study_fitting_failure` conditions; any other error writes `_fatal` and stops
the run. A deterministic per-replicate error would then recur on every resume and force a code
change and a rerun.

I emulated R's IRLS stopping rule at `epsilon = 1e-14` (`review135/glmeps.py`): 320 fits of the
g, q, b, h and r designs on 40 replicates per law all converged within 6 iterations. The risk is
low.

**Fix.** Signal a `study_fitting_failure` instead of `stop()`, so that the failure bound governs
the outcome.

### m4 (minor): the run cannot test the `u` and `v` claims, so make none

Both learners are correctly specified for `medoutcon`'s targets:
- u is fitted per (A, Z) cell on the right feature.
- Cells with `A != a'` are fitted on the `a'` feature, which is misspecified there. They are never
  predicted from: in the one-phase path, `u_pred` serves only as the `U_pseudo` placeholder and
  `u_train_pred` is unused.
- v is predicted per arm at `A = a*`.
- On S0, `Z := 1` is handled correctly: the constant column is dropped, the cell falls back to
  `levels[[1]]`, `u_int_diff` is exactly 0, and `assert_that(all(eif_u == 0))` holds.

However, an error in `u` enters only through `eif_u x (Z - q)`, and an error in `v` is corrected
by `eif_v` and the v tilt. Neither moves an estimate at first order, so the comparison cannot see
them. Matching the truth cell is the right reading of "matching implementation": it isolates the
estimator algebra, the targeting and the cross-fitting from the choice of learner. But the record
should claim nothing about `u` or `v` fidelity from this run. M1's parity arm is what covers them.

### n1 (nit): stale mutation list in the runner header

The runner header describes mutation 2 as `dropped_confounder` ("Z handed as 0"). Python declares
2 as `permuted_mediators`.

### n2 (nit): defaults in the matched learner's constructor

`Lrnr_x135_matched$initialize` defaults `contrast = c(1, 0)` and `bound = 0.01`. `bound = 0.01` is
not the run's bound of 0.0147. `matched_learners` always passes both, but a default here can only
produce a silent mismatch. Make both arguments required.

### n3 (nit): plan 5.5's re-centring step

Plan 5.5 asks to compare SEs "with cleverly's IC re-centred the way medoutcon centres its EIF".
Centring does not change `var(eif)`, so the step is a no-op. Say so in the docstring, so that no
reader takes the plan step as skipped.

### Checked and found sound

- **Mirror fidelity (open question 3), apart from B1:**
  - normalized `eif_y`, `eif_u` and `eif_v` weights per validation fold;
  - `round(u_int, 10)`;
  - the natural-path q step: the tilt is forced to 0 and `q := Z`;
  - `bound_precision` followed by `bound_propensity` on g and h, with q and r unbounded;
  - the b tilt weights `(A = a') / g'` and the `|coef| > tiltmod_tol` guard;
  - the one-sided `mean(score) > se / log n` entry and the two-sided stop;
  - the v intercept tilt with weights `(A = a*) / g*`, fitted on all rows;
  - `var(D) / n` from the initial EIF.

  Remaining differences are negligible or by design: glm2's `maxit = 25` and its `converged` flag
  against Newton with 100 steps; S0's `q` and `r` from `Lrnr_glm_fast` coming out at about
  1 - 1e-12 rather than exactly 1; and origami folds against NumPy folds.
- **R against `medoutcon`'s code paths:**
  - Task covariate names match: `W_1..W_3` and `M_1, M_2` from `medoutcon()`; b uses
    `c(m_names, "Z", "A", w_names)`; q and r use `c("A", cov_names)`; u uses
    `c("Z", "A", w_names)`; v uses `c("A", w_names)`.
  - Counterfactual predictions read the intervened `A` and `Z` columns, because every learner
    reads `X$A` and `X$Z` from the prediction task.
  - `set_train` copies the training covariates into `params$covariates`, and the learner never
    reads that field, so there is no conflict.
  - sl3's `variable_type` warning on S0's constant `Z` is suppressed by medoutcon.
- **Laws and learner classes (open question 2):**
  - g, q and b are correctly specified GLM supersets.
  - h and r are true-logit regressions of the marginal-over-Z `P(A | M, W)` and of
    `P(Z | A, M, W)`.
  - The R transcription of `law_*`, `u_feature` and `v_feature` matches the Python line by line,
    including the coefficient order of `y`.
- **Replication:** 1,200 paired replicates per estimand. Similarity has a wide margin: the largest
  99% upper bound is 0.037 SD against 0.15. RMSE upper bounds are at most 1.07 against 1.10.
- **Mutations (open question 5):** both are strong at a prefix of 10 (70 to 150 margins, and 38 to
  56 margins). They are input-side, so they show that the comparison reads R's output. They are
  not a check of R correctness; that is M1.

## Verdict

**Fix first.** B1 would make every law-S `medoutcon` row red. Under option (a) it would publish as
"superior". B2 stops the first replicate. After both are fixed, add M1's parity arm to the smoke
and adopt M2's pre-written trigger. The run can then go ahead on the smoke's evidence, with no
further design review.

## Remediation (cleverly-tmle 17bf99c2)

- **B1 adopted.** `columns()` hands the S rows sorted by Z (stable, Z = 0 first), so with
  `origami`'s ascending training sets no fold's first training row has Z = 1. The mirror applies
  the same rule (`label_swap`, in `_cv_eif`), so it models `medoutcon` on any order. New mutation
  `natural_order` (code 3) hands the rows as drawn: the smoke's control. Metadata states the sort.
  Unit tests: sorted input never swaps over 200 random fold draws; natural order does; the mirror
  on the archive columns stays within 0.25 SE of the subject (the same test on the unsorted draw
  read a 2.2 SE gap on theta11, which is B1 itself). Upstream report: for Eric's decision
  (outward-facing), noted in the brief.
- **B2 adopted.** `speedglm` added to `install2.r`, with the reason in the Dockerfile comment.
- **M1 adopted.** With `CLEVERLY_X135_EXPORT_FOLDS=1` (declared in `REFERENCE_ENVIRONMENT`,
  default `0`) the runner draws the folds `est_tml` will draw from the same RNG state
  (`origami::make_folds(n = n, folds_vfold, V = 10)`, state saved and restored; `make_folds`
  takes `nrow(data)` for a table and `fold_from_foldvec` uses `which()`, read at origami 367d9a75)
  and writes them as `fold_ids` (one letter per row) on each contrast row. `fold_parity(cache)`
  (`python -m tests.studies.mediation_static_reference CACHE`) refits the mirror on those folds
  and compares R's estimate and SE, tolerance 1e-6. A unit test runs the parity reader on a
  synthetic cache. The smoke runs it on the plain arm (must pass) and the natural-order arm (must
  pass with the mirror's swap rule; the R rows must differ from the plain arm's).
- **M2: (b), with the trigger written now** in the record docstring: only `medoutcon`'s S iie rows
  red, on coverage, under independent performance, reference validity and failure accounting,
  with every paired row passing; then `accepted_reference_failure` with the stated reason and a
  rerun to finalize. theta10 removed. Stop rule 60 local CPU-h (two runs at the high estimate).
  (c), a driver change for per-cell exceptions, is not taken now: it is a shared-driver change
  for the owner of `regenerate.py`.
- **m1** noted: the brief reads `passed` and `comparison_conclusion` without expecting
  "equivalent". **m2**: digests recorded from the build log into the registration metadata.
  **m3** accepted as low risk. **m4**: the docstring says the comparison speaks to effects and
  blocks, not to `u` and `v`. Nits fixed (runner comment, no default `bound`).

## Re-review (17bf99c2)

Read: the diff 3f71c38e..17bf99c2 of the runner, the learners, the Dockerfile,
`mediation_static.py`, `mediation_static_reference.py` and the unit tests. The shared driver is
unchanged. The checkout's HEAD is 17bf99c2, and nothing in it was edited.
`tests/unit/test_mediation_static_reference.py`: 17 passed. Scripts are in
`/tmp/claude-0/-home-user/24356e68-f669-564c-837a-8f146d7d3304/scratchpad/review135/`.

### Closed

- **B1, closed.**
  - `columns()` sorts the S rows by Z (stable, Z = 0 first) for every mutation except
    `natural_order`. The driver numbers `row` after that sort (`frame.insert(0, "row",
    range(len(frame)))` in `_reference_input`), so the runner's `order(frame$row)` keeps the sort.
  - `label_swap` (two levels present, first training row has Z = 1) is the condition read off
    `fit_nuisance_v`.
  - It swaps only the validation curves `b1_v` and `b0_v`, after the symmetric `v_pseudo`. That is
    exactly where `est_tml` reads the labels.
  - On replicates 0 to 2 the new mirror's `natural_order` output equals my B1 emulation to 0.0.
  - I reran the 17bf99c2 mirror on the archive (sorted) columns of all 1,200 S replicates
    (`sorted.py`). Paired mean differences are -0.031 to +0.008 SD; the largest 99% upper bound is
    0.035 SD. The S-row conclusions of the first review stand.
- **B2, closed.** `speedglm` is on the `install2.r` line, with the reason recorded.
- **M1, closed. String encoding and alignment check out:**
  - Encoding: `letters[ids]` maps folds 1..10 to "a".."j", and `decode_folds` maps those to
    0..9.
  - `contrast_fit` only groups by fold value, so the labels need not match R's numbering.
  - Positions are rows of the `row`-sorted frame on both sides: the runner sorts by `row`, and
    `fold_parity` does too.
  - `write.csv` quotes the string. Effect rows carry "", which pandas reads as NaN, and
    `fold_parity` reads only contrast rows. "a" to "j" can never spell a NA token.
  - Both scenarios carry the column, so the per-scenario headers agree.
  - The driver keeps only `REPLICATE_COLUMNS` (the `gcomp_estimate` precedent), so the extra
    column reaches no artefact.
  - `FOLDS_ENV` is in `REFERENCE_ENVIRONMENT`, so it reaches the container and the keys, with
    default `0`.
- **M1, the RNG question.** Nothing between `drawn_folds` and `est_tml`'s `make_folds` draws from
  R's RNG, on my reading:
  - `medoutcon()` does argument matching and `match.arg`, builds the constant Z, the
    `data.table`, `scale_to_unit` and the contrast grid, and filters `estimator_args`.
  - The one non-trivial step is the `list(...)` that forces the `d_learners` default. That runs
    `Lrnr_glm_fast$new()`, which loads `speedglm` through `requirePackages` and calls
    `uuid::UUIDgenerate(use.time = TRUE)`.
  - `uuid` draws from its own source, not R's RNG. That is from memory: uuid's source is not
    available here. Neither `speedglm` nor `Matrix` draws in `.onLoad`.
  - In `est_tml`, `assert_that` runs first, then `cv_strat && ...` short-circuits on FALSE, and
    then `make_folds` is the first draw.
  - `make_folds(n = n)` against `make_folds(data)`, and `which()` in `fold_from_foldvec`: I take
    both from the note's reading of origami at 367d9a75. I could not check them here.
  - The parity check also verifies itself: wrong folds move estimates by about 0.1 SE, five
    orders of magnitude above 1e-6.
- **M2, closed.** The docstring trigger is the one asked for: only `medoutcon`'s S iie rows, red
  on coverage, under all three gates, with every paired row passing. Any other refusal is a defect
  suspect. theta10 is gone, and the stop rule is 60 CPU-h.
- **The prediction, on the actual inputs.** The sorted-column sweep gives S iie 1,106 of 1,200
  covered (Clopper-Pearson 99% lower bound 0.8995), one hit short of the 1,107 needed. Across
  three fold draws, 1,105, 1,105 and 1,106, so P(red) is about 0.6. theta10 has 1,115, eight
  above the threshold. The SE ratio is 0.943. Nothing changes the plan.

### New findings (all minor; none blocks)

- **R1. The smoke must pass `--cache DIR`.** `fold_parity` reads `samples__<scenario>.csv.gz` and
  `reference-results__<scenario>.csv` from the scratch, but `cleanup()` deletes a default scratch.
  The mutation arms refuse by design and are cleaned up all the same. Name `--cache` in the smoke
  command of the brief, with one directory per arm.
- **R2. The natural-order arm's "R rows must differ from the plain arm's" reading is vacuous.**
  Reordering the rows alone changes every fit, because the same folds then fall on different rows.
  The real witness is that R matches the mirror at 1e-6 *with* `label_swap` on the natural-order
  arm. That only means something if the swap fired. So report how many replicates and contrasts
  have a fold where `label_swap` fires (add a column to `fold_parity`), and require at least one.
  With 10 replicates, P(none) is about 0.46^10, so it will fire, but the reading should show it.
  Optionally, show that the mirror without the rule fails parity on exactly those replicates.
- **R3. Make the fold export observe the folds rather than re-draw them (optional).** In export
  mode, `trace(origami::make_folds, exit = quote(assign("x135_folds", returnValue(), envir =
  globalenv())), print = FALSE)` captures the folds `est_tml` actually used. Export those, and
  check them against `drawn_folds`. A parity failure would then point at the learners or the
  mirror, never at the folds. This also removes the reliance on the uuid and origami readings
  above. Also confirm that the snapshot's CRAN origami (1.0.7) has the same `make_folds` and
  `folds_vfold` as 367d9a75.
- **R4. Read SE parity before estimate parity.** The SE comes from the initial EIF and involves
  no tilt, so it should agree to about 1e-10. The estimate goes through glm2 tilts, which stop on
  a relative deviance change of 1e-8, plus the `mean(score) > stop` branch. A narrow excess of
  1e-6 on estimates with crisp SE parity is a tolerance question to diagnose, not an R defect.
- **R5 (nit). Check the finalize rerun.** If trigger (b) fires, the finalize rerun should confirm
  that its `medoutcon` rows equal the refused run's. The seeds and inputs are the same, so any
  difference means the second run was not the same run.

## Verdict (17bf99c2)

**Run.** Do the smoke first, with `--cache`, the plain, `natural_order` and two mutation arms,
and `fold_parity` on the plain and natural-order arms; fold in R1 and R2 when writing the smoke
command. The declared run follows once parity passes.

## Remediation of the re-review (cleverly-tmle b5eb2a08)

- R1: the brief passes one `--cache` per smoke arm.
- R2: `fold_parity` reports `swapped_folds` per contrast fit; the CLI's `--expect-swaps` (the
  `natural_order` arm) fails unless parity holds and at least one fold swapped. The "differs from
  the plain arm" reading is dropped. New unit test `test_fold_parity_counts_the_swapped_folds`.
- R3: not taken. Wrong folds move estimates by about 0.1 SE, far above the 1e-6 parity tolerance,
  so parity already checks the re-drawn folds; tracing `make_folds` would add untestable R here.
- R4: the CLI prints SE parity first, and the brief tells the runner to report whether SE parity
  was clean if estimates alone miss.
- R5: recorded as the registration step in `progress.md`.
