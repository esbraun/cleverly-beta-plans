# X7 study S3 (`txshift` 0.4.0 comparator of `two-phase-tmle`): design review, 2026-12-02

Subject: `rows/X7/S3-txshift-design.md`, against cleverly-tmle `claude/project-thread-id4q1z-x7` @ 65b25435,
and the CRAN 0.4.0 source at `/tmp/claude-0/txs4/txshift/R/`. Read-only review. R is not available in this
container (no R and no Docker daemon), so every R behaviour below is read from the source. The NumPy mirror
was run (`.venv`, 11/11 unit tests pass), and I added probe variants of it in a scratch script.

**Verdict: fix, then run.** One blocker: as written, the runner errors on every augmented fit. The fix is
small and needs no internals. It also returns the package-default reading at no extra cost. One major: the
verdict that registers the comparator has to include the per-draw agreement, not only report it, because
the `Margins()` verdict cannot see the errors this comparator is meant to catch. The rest is minor wording
and one extra witness.

---

## Blocker

### B1. `max_iter = 0` makes `txshift` error on every augmented fit

`tmle_txshift.R:96` allocates the convergence table with `max_iter` rows:

```r
conv_res <- matrix(replicate(3, rep(NA_real_, max_iter)), nrow = max_iter)
```

With `max_iter = 0`, `replicate(3, numeric(0))` is a list of three empty vectors, because
`simplify2array` does not simplify when the common length is 0. `matrix(<list of length 3>, nrow = 0)`
then errors in `do_matrix`, either as "data is too long" or as "nrow = 0 for non-null data", depending on
which check is reached first. Even if it returned a 0×3 matrix, the first pass writes
`conv_res[n_steps, ] <- ...` with `n_steps = 1` (`:147`), which is "subscript out of bounds". The `while`
condition (`:103`) does admit one pass at `max_iter = 0`, as the design says, but the pass cannot record
its result.

`sources-txshift.md:182-183` already records this off-by-one: `n_steps <= max_iter` admits pass
`max_iter + 1` into a `max_iter`-row matrix. So no public setting gives exactly one pass:

- `max_iter = 1` errors on every draw that wants a second pass. In the mirror that is 4 of the first 150
  declared-route draws, so about 30 of 1,200.
- `max_iter = 0` errors always.

Both the `augmented_declared` and the `augmented_parametric` route take this branch
(`!all(C_samp == 1) && ipcw_efficiency`). Only the two mutations survive, because they take the `else`
branch, where `max_iter` is unused. The NumPy mirror (`test_two_phase_txshift_reference.py:113-136`)
copies the loop condition but not the table allocation, so it runs one pass cleanly where R fails. The
mirror's agreement numbers therefore describe a run that R cannot produce through this call.

The runner also checks nothing that would catch this before the run: `study_stage` records it as a
comparator failure, and `failure_bound = 0.01` then fails the run.

**Fix (public API, no internals).** Call `txshift()` at the default `max_iter = 10`, or larger for
headroom: the mirror never needs more than 2 passes. Read the first pass from the returned table, which
the loop fills before any rescale can act:

```r
fit <- txshift(..., max_iter = 10)          # augmented routes
first <- fit$.iter_res[1, ]                 # psi, var, eif_mean of pass 1 (tmle_txshift.R:147, 155-165)
psi <- first$psi; v <- first$var            # the one-pass reading the design pairs
# fit$psi / fit$var / fit$n_iter: the package-default reading, for the run log
```

Pass 1 of the default call is the same arithmetic as the "one pass" of the design. The rescale defect
(`:125-135`) feeds only pass 2. For the mutations, keep `fit$psi`/`fit$var`, since `.iter_res` is `NULL`
on the `else` branch.

This also answers open question 2 better than either option in the note. The paired number is
`txshift`'s first pass, and the package's own default output (`fit$psi`, `n_iter`) comes out of the same
call. Log the count of draws with `n_iter > 1` and their `|fit$psi - first$psi| / SE`, so the defect's
size on this law is measured in R rather than claimed from the mirror.

Changes that go with the fix:

- `run_txshift.R`: the header comment and the call. Its digest is gated in `manifest.json:170`, so add a
  `provenance-revisions.md` entry.
- `REFERENCE_METADATA["reference_construction"]` (`two_phase_tmle.py:536`) and the manifest's metadata
  text.
- The doc row "stops after one pass of its loop" (`two-phase-tmle.md:71`): say "reads the first pass of
  its loop".
- The mirror: run it at `max_iter=10` and return pass 1, which is also what `test_a_second_loop_pass...`
  should assert against.
- Add a test that fails if the runner passes `max_iter = 0` or `1`. A source grep in the fast tier is
  enough, because the mirror cannot see the allocation.

## Major

### M1. The `Margins()` verdict is blind to almost every way `txshift` could differ; the per-draw agreement must be part of the verdict

Every `Margins()` leg except paired similarity is one-sided in the subject's favour
(`comparison.py:218-224`):

- RMSE non-inferiority, coverage non-inferiority and calibration non-inferiority all pass when the
  reference is worse.
- Paired similarity is an equivalence test on the mean difference. Per-draw disagreements that are
  symmetric in sign leave it untouched.

The outcome model is correctly specified (`Y ~ Bern(expit(s - A))`, linear logit in A, W1, W2, W3). As a
result, errors in the targeting or augmentation scatter `psi` around the shared plug-in without biasing
it. I probed three such errors with the mirror on 150 draws per arm (scratch `probe.py`):

| `txshift` variant (one pass) | signed mean diff / SE (decl, param) | max \|diff\|/SE | share of draws > 0.5 SE | SE ratio |
| --- | --- | --- | --- | --- |
| as declared | -0.002, 0.003 | 0.17, 0.10 | 0, 0 | 0.98–1.02 |
| no fluctuation (plug-in only) | -0.096, -0.018 | 3.36, 1.13 | 0.53, 0.17 | 1.00 |
| clever covariate reversed, `g(A)/g(A-d)` | -0.033, 0.013 | 1.72, 1.18 | 0.31, 0.10 | 1.42 (all draws outside [0.9, 1.1]) |
| no sampling tilt (augmentation dropped from targeting and curve) | -0.115, -0.010 | 4.34, 1.43 | 0.65, 0.19 | 1.66 (all outside) |

All three keep their signed means within about 0.1 SE, against a margin of 0.15 pooled SD. So
`Margins()` would pass, or at worst come out borderline, for a `txshift` that skipped targeting, reversed
the density ratio or dropped the augmentation. The declared `AGREEMENT_BOUND = 0.5` and
`SE_RATIO_BAND = [0.9, 1.1]` catch every one of them on most draws, and catch the last two on all draws.

Open question 4 ("enough?"): yes, as instruments, but not while they are "reported".

**Fix.** State in the design and on the page that the comparator's claim is the per-draw agreement. Make
it a failing check at registration: the fast-tier test the note promises, named as the verdict of this
pairing, with `Margins()` carried beside it. Then in `two_phase_txshift_reference.py:45-46` and in
`two_phase_tmle.py:118-119`, change "the margins carry the verdict; the per-draw agreement is reported"
to say that the margins are recorded and the agreement decides.

### M2. Add a witness that the per-draw bound reads the clever covariate

The two declared mutations show:

- that the estimand is right (`complete_case`, which fails the paired mean);
- that the SE band sees the augmentation, and only together with a `txshift` variance defect
  (`no_augmentation`, see m2).

Nothing shows that the point-estimate agreement depends on the density ratio, which is the component a
correctly specified Q nearly masks (CLAUDE.md: "add a nonzero witness ... when a component can
disappear").

**Fix.** Add a third input mutation, `reversed_ratio`: pass `g__up` as `downshift` and `g__down` as
`upshift` (or equivalently the reciprocal ratios). This needs no change to `txshift`. Reading on the
smoke: the SE ratio is ≥ 1.3 on every draw, and at least one draw in the prefix is > 0.5 SE. The mirror
gives ratios of 1.42 on average, with all draws outside the band.

## Minor

**m1. The mirror's 1,200-draw numbers are trustworthy for pass 1, but only 4 draws are checked in code,
and R is never checked against the mirror.**

I traced the arithmetic of the mirror against the 0.4.0 source and it matches on every path. That
covers:

- `est_Q`'s weighted binomial glm with intercept, with the positional rename of W to `W1..Wk` (the first
  three columns stay W1–W3, so the formula is right);
- `bound_precision`;
- `est_Hn`, with the floor `max(1/n_2, 0.01)` applied to `noshift` before both ratios;
- `fit_fluctuation` (standard: offset logit Q, covariate `Hn$noshift`, predicted at `Hn$shift`);
- `eif` (Hájek `psi` with normalised weights);
- the unweighted gaussian glm of the curve on V among phase-two rows, with an intercept;
- the logistic `pi` tilt with offset and no weights;
- the component `(C - pi*)/pi* * E[D|V]`;
- the refluctuation at `C/pi*`;
- `var(D)/n`, with `length(samp_weights) = n` in the loop;
- the non-augmented `var(eif)/n_2`.

The mirror does not model `glm`'s fallback branches (`|eps| > 50` or non-convergence; the largest
fluctuation `|eps|` in the probe is 0.07, so they are not reached) or R's deviance tolerance, which
contributes about 1e-7 relative.

**Fix.** Make the smoke compare R against the mirror per draw to about 1e-6 SE, on top of comparing R
against the subject. That one reading validates the runner and the mirror together, and makes the
1,200-draw sweep in the note something the full run inherits rather than something asserted. Keep the
sweep script with the plan files so the table in the note can be reproduced.

**m2. The `no_augmentation` reading (SE ratio ≥ 1.3) is met by `txshift`'s variance defect alone.**
`var(eif)/n_2` inflates the SE by `sqrt(n/n_2) ≈ 1.83` with no efficiency loss at all. The expected ratio
is about 1.663 × 1.83 ≈ 3.0, and the mirror gives 2.9–3.2. The reading cannot show that the augmentation
is what moved.

**Fix.** Read the corrected ratio, `sqrt(var × n_2/n)` over the subject's SE, against
`EFFICIENCY_RATIO["shift"] = 1.663`, for example a band of [1.4, 1.95]. On the declared route, the
corrected `txshift` SE can also be compared with the committed `reweighted_declared` SE.

**m3. Stale or wrong statements in the docs.**

- `docs/roadmap.md:819` and `docs/technical-reference/point-treatment-tmle.md:778` still say "`txshift`
  0.3.8" and describe "its comparator study" as a separate pairing study. Update both to 0.4.0 and to the
  reference-only pairing on the gated draws.
- `docs/development/method-benchmarking.md:325` says `txshift` 0.3.8 is "Not used. It estimates the
  exposure density through a second density path, which requires a separate study". That is now
  contradicted, because `gn_exp_fit_ext` takes any density and the study uses it. Change it to 0.4.0,
  used by `two-phase-tmle` through its external nuisance routes.
- `docs/technical-reference/method-evidence/mtp-density-tails.md:14` says "`txshift` fits a parametric
  density". In fact it fits HAL (`haldensify`), `sl3`, or takes an external one (`fit_mechanisms.R`,
  `est_g_exp`). Say it has no binned density route (its density is HAL, `sl3` or supplied), so it does
  not read the representation tested.
- `two-phase-tmle.md:71` "the same outcome model": the subject refits Q at `C/pi*` in its second pass,
  while `txshift` keeps its first-pass Q and only refluctuates. Write "the same outcome model class
  (`Y ~ A + W` logistic at `C/pi`)". Also apply the B1 wording change.

**m4. The second-order argument in the module docstring cites a stopping residual that a forced first
pass does not have.** `two_phase_txshift_reference.py:42-44` says the difference is O_P(1/n) "plus the
two stopping residuals, each a tenth of a standard error or less". When `txshift` is read at pass 1, its
`|P_n D|` is not bounded by its rule. The draws that wanted a second pass are exactly those where it
exceeded SE/10.

**Fix.** Say that `txshift`'s first-pass residual is unbounded by construction, and that the 0.5 SE bound
covers it. `.iter_res$eif_mean[1]` can be logged to show its size.

## Nits

- The runner's `A = ifelse(phase_two, frame$A, 0)` is needed, because `A` is NA off phase two
  (`_two_phase_tmle_law.py:265`). A one-line comment would stop someone from "simplifying" it.
- The complete-case mutation fits the same thing twice, once per route. That is harmless, but the smoke
  output could say so.
- Design note, "6 of the first 200 declared-route draws": my rerun found 4 of the first 150, which is
  consistent. Quote the R count from the full run once B1's logging exists.

---

## Answers to the four open questions

1. **Pairing on the gated record: sound.** The plan's objection was that the S1 records use the known
   dose density, and that does not bind: `txshift` reads the density only through `est_Hn`'s ratios
   (`txshift.R:353`, the only consumer of `gn_exp_estim`), and `gn_exp_fit_ext` takes any density. The
   claim compared is the estimator: targeting, the sampling tilt and the augmented curve, given the
   nuisances. Shared nuisances isolate exactly that.

   I checked that the reference sample reproduces the subject's inputs:
   - the same draw: `replicate_seed(STUDY, …)` depends only on `seed` and `scenarios`, which are
     untouched by `compared_record`'s promotion, so this is the seed stream of `_sample`;
   - the same bounded `pi_n`: `pi_rmse` and the ratio range equal the harness to 1e-9 on 4 draws
     (`test_the_parametric_sampling_fit_is_the_subjects_pi_n`), and it is in-sample like the subject's
     `cross_fit=False` fit;
   - the same span of `G`: rank 12 with intercept, equal to `PolynomialFeatures(2)` least squares to
     1e-9;
   - the outcome weights `C/pi` with the clipped `pi`;
   - V names that resolve in `txshift`'s phase-two table (`V__*` ride in W; the `glm` formula and
     `predict(newdata = V)` both find them; the names are syntactic).

   The cost is that neither side's density or sampling learner is exercised, which the page's limits
   already state. The doc framing holds once m3 is applied.

2. **`max_iter = 0`: not runnable (B1).** Use the default and read `.iter_res[1, ]`. Comparing against
   the first pass is right: the rescale defect is a bug outside the estimator's definition. Report the
   default output from the same call.

3. **Density scaling: legitimate.** `est_Hn` (`fit_mechanisms.R:595-612`) uses only `downshift/noshift`,
   `noshift/upshift` and zero checks, with the floor applied to `noshift` first, so a common positive
   factor changes nothing except whether the floor binds. Without scaling, the 0.01 floor would bind
   where `phi(z) < 0.01`, that is `|z| > 2.79`, about 0.5% of phase-two rows or roughly 6 per draw.
   Setting `gps_bound = 0` would not fully remove it, because `bound_propensity` still floors at
   `1/n_2`. So scaling is the clean route. Optional nonzero witness: a unit check that on some draw the
   unscaled columns would hit the floor, so the scaling is shown to matter.

4. **The margins' blindness: not covered while the agreement is only reported (M1).** The bounds are the
   right instrument. Make them the verdict and add `reversed_ratio` (M2).

## Pass probability

Once B1 is fixed, the paired number is the mirror's pass 1 up to R's glm tolerance. On the same 1,200
draws the mirror gives a largest `|diff|/SE` of 0.21 and 0.20, against a bound of 0.5, and SE ratios of
0.957–1.040, against a band of [0.9, 1.1]. The draws are fixed and the inputs reproduce to 1e-9, so this
is a deterministic check that R equals the mirror, not a sampling event: the pass probability is
effectively 1.

The `Margins()` legs also pass essentially surely: the mean difference is about 0.001 SE with an sd of
0.04, the RMSE ratio is about 1, and the coverage is nearly identical.

The bounds were set after seeing the mirror on these draws. That is acceptable for an implementation
check, and the note should say it plainly. The remaining risk is drift in the sklearn and lbfgs fit
between the committed run and the re-draw, which the 1e-9 `pi_n` test pins on 4 draws. Extend that test
to the smoke prefix.

Each mutation can show its target failure:

| mutation | how it fails | what is missing |
| --- | --- | --- |
| `complete_case` | 13–18 SE per draw, against a reading of ≥ 5 | nothing |
| `no_augmentation` | fails the SE band | a reading that isolates the efficiency loss (m2) |
| `reversed_ratio` (proposed) | fails the SE band on every draw | nothing |

---

# Re-review (cleverly-tmle @ 4c0b6c65, diff 65b25435..4c0b6c65), 2026-12-02

**Verdict: run.** Every finding from review 1 is fixed correctly. There is nothing new at blocker or
major level.

What I checked:

- I traced the runner's new `.iter_res` access, the `reversed_ratio` swap through `est_Hn`, and the
  `mirror_check` join against the 0.4.0 source and the harness.
- The fast tests pass: 14/14 in `tests/unit/test_two_phase_txshift_reference.py`.
- I probed the `reversed_ratio` mutation with the new `mirror()` on 40 draws.

Two minors remain. Both are worth doing before the smoke, and neither blocks the run.

## Review 1 findings, one by one

**B1 (fixed).** `max_iter = 10` on the augmented call (`run_txshift.R:112`). The two mutation paths
take the `else` branch, so `max_iter` is unused there and the default is harmless.

- `fit$.iter_res` is the `conv_res` data.table. `tmle_txshift.R:155-157` renames its columns to `psi`,
  `var` and `eif_mean`, and drops only the all-NA rows. So `$psi[[1]]` and `$var[[1]]` are pass 1,
  written at `:147` before the rescale at `:125-135` can affect anything.
- On the non-augmented paths, `.iter_res = NULL` inside `list(...)` is dropped by
  `unlist(recursive = FALSE)`, and `fit$.iter_res` returns `NULL`. `$` cannot partially match another
  element, because no name starts with `.iter_res`. So the `is.null` fallback to `fit$psi`/`fit$var`
  is correct.
- The finiteness check now applies to the value actually reported.
- A draw that wants an 11th pass would still error, and `study_stage` would record it. The mirror's
  maximum is 2 passes over 2,400 fits (and 2 in my 40-draw probe), so this does not happen.
- The new source-grep test (`test_the_runner_reads_the_first_pass_at_a_runnable_max_iter`) guards the
  call.
- The header comment, `REFERENCE_METADATA`, the manifest text and digest, and the doc row are all
  updated.

**M1 (fixed).** `test_every_paired_draw_meets_the_declared_agreement` is the failing verdict once the
`txshift` rows exist. Until then it asserts that the record is still pending. The verdict wording in
the docstrings, the study module and the page now matches.

**M2 (fixed, wording nit).** The swap works as intended.

- `columns()` renames `g__down` and `g__up`. The runner hands the swapped columns to
  `downshift`/`upshift`, so in `est_Hn`:
  - `Hn$noshift = g(A+d)/g(A)` (correct: `g(A-d)/g(A)`);
  - `Hn$shift = g(A)/g(A-d)` (correct: `g(A)/g(A+d)`).
- `upupshift` is read only for the zero check and the `noshift` floor is unchanged, so nothing else
  moves.
- `mirror()` reads the same columns, so the mirror and R see the same mutation.
- `test_the_reversed_ratio_mutation_swaps_the_shifted_densities` pins the swap.

The wording nit is in `run_txshift.R:28` and in the module docstring: "every clever-covariate ratio is
inverted" is not accurate.

- `g(A+d)/g(A) = exp(-dz - d²/2)` is the *mirror image* of the correct `exp(dz - d²/2)`. It is not the
  reciprocal `exp(-dz + d²/2)`.
- So `E[H²]` is unchanged, and the SE moves only through the correlation of `H` with the residual.
- Suggested wording: "each ratio reflected about A (the density ratio of the opposite shift), as a sign
  slip in the shift would make it".

The witness still works. Over the mirror's first 40 draws:

| route | largest \|diff\|/SE | draws > 0.5 SE | SE ratio range | draws outside [0.9, 1.1] |
| --- | --- | --- | --- | --- |
| declared | 0.96 | 7.5% | 1.008–1.336 | 47.5% |
| parametric | 1.06 | 10% | 1.013–1.306 | 50% |

The "any draw outside the agreement" reading therefore passes on a 20-draw prefix except with
probability about 0.5^20. See r1 for the prefix size this needs.

**m1 (fixed).** `mirror()` and `mirror_check()` now live in the study module.

- The join is correct:
  - the R rows are matched by (replicate, estimand);
  - the subject's SE is the denominator;
  - `n` comes from the R row, which is the cohort `nrow(frame)` even on the complete-case path, so
    `sample()` re-draws the right cohort;
  - the mutation comes from `design__mutation` in the re-drawn frame, so the mirror is the same variant
    R ran.
- `MIRROR_BOUND = 1e-3` SE is loose enough for `glm`'s convergence rule and tight enough to expose any
  difference in the arithmetic.

**m2 (fixed).** The corrected ratio, `SE · sqrt(n_2/n)`, is read as `corrected_ratio_min >= 1.3`.
`EFFICIENCY_RATIO` is 1.663, so the reading does isolate the efficiency loss.

**m3 and m4 (fixed).** `method-benchmarking.md`, `roadmap.md`, `point-treatment-tmle.md`,
`mtp-density-tails.md` and `two-phase-tmle.md` are corrected (version, framing, the density routes, the
outcome-model refit, the verdict row). The docstring's residual argument is restated for a first-pass
reading.

## Remaining findings

**r1 (minor). The smoke prefix has to be long enough for the `reversed_ratio` reading.** Each draw
leaves the band with probability about 0.5, so a prefix of N draws misses with probability about
0.5^N per arm, which is 3% at N = 5. The prefix is declared in the brief, not in code.

Fix: declare at least 20 draws for the mutation smokes, which is what the unit test uses.

**r2 (minor). The verdict test has no room for a recorded `txshift` failure.**
`table["paired"] == PRIMARY_REPLICATES` fails if any of the 1,200 fits is recorded as a failure, while
the record allows `failure_bound = 0.01` for `txshift`. This is probably the right strictness: the
inputs are fixed, and a recorded failure would be a runner problem worth seeing. Even so, either state
in the test docstring that a recorded failure fails the verdict on purpose, or compare `paired` with
the non-failed count.

**r3 (nit). `mirror()` runs a pass that R would error on.** It loops `passes <= 10`, the same condition
R uses, but it would quietly run pass 11 where R errors. Add `assert passes <= 10` (or raise) after the
loop, so the mirror reports what R would do.

**r4 (nit). sklearn drift is covered only in aggregate.** `mirror_check` re-draws in the same
environment as the run, so drift in the parametric `pi_n` fit between the committed subject run and the
re-draw shows up only in the agreement against the subject, not in the mirror gap. The 1e-9 `pi_n` test
covers 4 draws. That is acceptable; it is noted here only so the smoke reader knows which number would
move.
