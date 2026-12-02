# X7 source read: R `txshift` 0.3.8, the S3 comparator pin

Local research session on Eric's machine, 2026-12-02. **[derivation]** marks this session's own
reasoning from the code. **No R was run**, so every [derivation] about runtime behavior is unexecuted.
Every other statement is read from the file and line named. Paths are relative to the package root;
`R/` files unless said otherwise.

## What was read

| item | detail |
| --- | --- |
| tarball | `txshift_0.3.8.tar.gz` from `cran.r-project.org/src/contrib/Archive/txshift/`, 71,883 bytes, sha256 `e9c4e14359743524454dcb133c829abd38ccd3f2f9070d2bd68ac948cfe2d152` |
| version | `DESCRIPTION:4` Version 0.3.8; `DESCRIPTION:63` Date/Publication 2022-02-09. Imports (`DESCRIPTION:42-44`) include `data.table`, `hal9001 (>= 0.4.1)`, `haldensify (>= 0.2.1)`; `Enhances: sl3 (>= 1.4.3)` (`:47`) |
| read in full | `R/txshift.R`, `R/fit_mechanisms.R`, `R/tmle_txshift.R`, `R/eifs.R`, `R/onestep_txshift.R`, `R/bound.R`, `R/shift_funs.R`, `R/confint.R`, `R/utils.R` (print methods) |
| read in part | `tests/testthat/` (`test-censoring_mech.R`, `test-tmle_comparison.R`, `test-matches_tmle_ID.R`, `test-estim_tmle_os.R` in full; others searched), the external-fit chunk of `vignettes/intro_txshift.Rmd`, the head of `NEWS.md` |
| not read | `R/msm.R`, `R/plots.R`; the `haldensify`, `hal9001` and `sl3` code |
| newer release | CRAN's current version is **0.4.0** (2026-10-20, sha256 `b7d06e0dafcc0aecfececf70a794421d76968290d061453b43f25f737d15bc90`). Its `R/` was diffed against 0.3.8 (section 8) |

## Short answer for the S3 runner

- The external routes exist for all four nuisances. `samp_fit_ext` is a length-`n` probability vector.
  `gn_exp_fit_ext` has four density columns on the phase-two rows. `Qn_fit_ext` has columns
  `noshift`, `upshift`, **in that order**, on the unit scale, on the phase-two rows.
  `gn_cens_fit_ext` is a probability vector on the phase-two rows.
- Each used external fit needs both the object **and** `fit_type = "external"` in the matching
  `*_fit_args`.
- The two-phase TMLE returns `var` already divided by `n`, and no convergence flag.
- Four things in the code matter for a comparison (sections 4 and 7): from the second pass the loop
  rescales `Q*` by its own range; the two-phase TMLE drops the loss-to-follow-up censoring weights
  from what it returns; failing to converge within `max_iter` would raise an error; and the one-step
  uses its internal unit-scale `Q` against the raw outcome.

## 1. `txshift()` signature and defaults (`R/txshift.R:192-226`)

| argument | default | line |
| --- | --- | --- |
| `W` | required | 192 |
| `A` | required | 193 |
| `C_cens` | `rep(1, length(A))` | 194 |
| `Y` | required | 195 |
| `C_samp` | `rep(1, length(Y))` | 196 |
| `V` | `NULL` | 197 |
| `delta` | `0` | 198 |
| `estimator` | `c("tmle", "onestep")` | 199 |
| `fluctuation` | `c("standard", "weighted")` | 200 |
| `max_iter` | `10` | 201 |
| `samp_fit_args` | `list(fit_type = c("glm", "sl", "external"), sl_learners = NULL)` | 202-205 |
| `g_exp_fit_args` | `list(fit_type = c("hal", "sl", "external"), lambda_seq = exp(seq(-1, -13, length = 300)), sl_learners_density = NULL)` | 206-210 |
| `g_cens_fit_args` | `list(fit_type = c("glm", "sl", "external"), glm_formula = "C_cens ~ .^2", sl_learners = NULL)` | 211-215 |
| `Q_fit_args` | `list(fit_type = c("glm", "sl", "external"), glm_formula = "Y ~ .^2", sl_learners = NULL)` | 216-220 |
| `eif_reg_type` | `c("hal", "glm")` | 221 |
| `ipcw_efficiency` | `TRUE` | 222 |
| `samp_fit_ext`, `gn_exp_fit_ext`, `gn_cens_fit_ext`, `Qn_fit_ext` | `NULL` | 223-226 |

- `estimator`, `fluctuation` and `eif_reg_type` go through `match.arg` (`:229-231`), so their defaults
  are `"tmle"`, `"standard"`, `"hal"`.
- `fit_type` is split out of each `*_fit_args` list (`:234-250`); the rest is passed on.
- An external object is used only when it is non-`NULL` and `fit_type == "external"`: sampling
  `:283-287`, exposure `:304-305`, censoring `:333-334`, outcome `:356-357`. With any other
  `fit_type` the object is ignored and the nuisance is refitted.
- **[derivation]** The three-element `fit_type` defaults are not usable as they stand: `est_samp` and
  `est_Q` call `match.arg` on the whole vector against two choices (`fit_mechanisms.R:502, 357`), and
  `if (g_exp_fit_type == "hal")` (`txshift.R:314`) is an error for a length-3 condition in R 4.2 and
  later. Pass `fit_type` explicitly. The package's examples and tests do.
- A user-supplied list replaces the whole default list. For `hal`, everything left in
  `g_exp_fit_args` is handed to `haldensify` (`:314-319`, `fit_mechanisms.R:116-124`).
- The two-phase branch needs both `!all(C_samp == 1)` and `!is.null(V)` (`:261`). A character `V`
  is gathered with `mget` from `W`, `A`, `Y` and so on, over all `n` rows (`:262-264`); its column
  names must be columns of the phase-two data, because the EIF regression looks them up there
  (`eifs.R:157, 212-215`). **[derivation]** With zeros in `C_samp` and `V = NULL`, the data are not
  subset (`:296-300`) and the later steps cannot work; always pass `V`.

## 2. Shapes of the external fits

"Phase-two rows" below means `data_internal`: the rows with `C_samp == 1` in their original order
(`txshift.R:293-295`), or all `n` rows when there is no two-phase sampling (`:300`).

| object | shape | rows | locators |
| --- | --- | --- | --- |
| `samp_fit_ext` | numeric vector, `P(C_samp = 1 \| V)`: a probability, not a weight | **all `n`** | used as `C_samp / samp_estim` (`txshift.R:290`, `tmle_txshift.R:82`) and as the offset of the sampling tilt (`eifs.R:230`); internal version returns `samp_probs` (`fit_mechanisms.R:530-547`); test `test-censoring_mech.R:84` |
| `gn_exp_fit_ext` | table with columns `downshift`, `noshift`, `upshift`, `upupshift`: the conditional density of the dose given `W` at `A - delta`, `A`, `A + delta`, `A + 2 delta` | phase two | columns and shifts `fit_mechanisms.R:62-77, 192-198`; read by name in `est_Hn` (`:566-582`); tests pass `[C_samp == 1, ]` (`test-censoring_mech.R:86`) |
| `Qn_fit_ext` | table with columns `noshift` (`Q(A, W)`) and `upshift` (`Q(A + delta, W)`), **in that order** | phase two | `fit_mechanisms.R:468-470`; order matters because later passes rename the new columns by position (`tmle_txshift.R:122-133`); tests `test-censoring_mech.R:88` |
| `gn_cens_fit_ext` | numeric vector, `P(C_cens = 1 \| A, W)` at the observed dose: a probability, the code forms `C_cens / g` | phase two (all `n` without two-phase sampling) | `txshift.R:334`; tests `test-censoring_mech.R:54-55, 205` |

**Scale of `Qn_fit_ext`.** For the TMLE it must lie in `[0, 1]`, as predictions of
`y* = (Y - min Y) / (max Y - min Y)` with the range taken over the phase-two `Y`
(`fit_mechanisms.R:368`; `tmle_txshift.R:255-263`; `bound_precision` asserts the range,
`bound.R:17`, and is applied to every column of the table). The internal fit predicts both columns
under `C_cens = 1` (`fit_mechanisms.R:380-386, 405-406`). The vignette's external example scales by
`min(Y)` and `diff(range(Y))` and clamps out-of-range values to 0.025 and 0.975.
**[derivation]** Take the range from the phase-two rows, since that is the range the fluctuation uses
to map back. The one-step does **not** treat this table the same way (section 7).

**The density table.** `est_Hn` floors `noshift` at `1 / (number of rows)` (`fit_mechanisms.R:568`,
`bound.R:38-43`) and forms

- `H(A, W) = downshift / noshift + 1{upshift == 0}` (`:571-572`);
- `H(d(A), W) = (noshift / upshift) 1{upshift != 0} + 1{upupshift == 0}`, with `NA` replaced by 1
  (`:575-577`).

No other bound is applied to the densities or to `H`. The internal density fit is weighted by
`C_samp / pi` on the phase-two rows (`txshift.R:290, 307-312`; `fit_mechanisms.R:86, 119`).
**[derivation]** `Q` is evaluated at `A + delta` for every row (`shift_funs.R:13-16`), with no support
rule, while `H` carries the support-respecting indicator terms.

**Censoring.** The whole censoring step is skipped when every `C_cens` is 1 (`txshift.R:332, 352`);
the default is all ones (`:194`). The internal fit is a binomial GLM of `C_cens` on `A, W` (or an `sl3`
learner), weighted by the sampling weights, with predictions at the observed `A` and **no bound** in
0.3.8 (`fit_mechanisms.R:253-304`).

**Sampling.** The internal GLM is `C_samp ~ .` on `V`, binomial, unweighted
(`fit_mechanisms.R:530-540`), with no truncation of the probabilities.

## 3. Outcome scaling and the fluctuation

- `scale_to_unit(v) = (v - min v) / (max v - min v)` (`bound.R:58-62`), with no `na.rm` and no
  user-supplied outcome bounds. `Y` is scaled over the phase-two rows (`fit_mechanisms.R:368`,
  `tmle_txshift.R:255-257`). **[derivation]** `Y` must therefore be a number on every phase-two row,
  including rows with `C_cens = 0`.
- Internal `Q`: binomial GLM of `y*` with the sampling weights, `subset = C_cens == 1`
  (`fit_mechanisms.R:395-402`); `sl3` fits use `quasibinomial` (`:430-459`).
- The only prediction bound is `bound_precision` (`bound.R:16-21`): a value exactly 0 becomes
  `.Machine$double.neg.eps`, a value exactly 1 becomes one minus it (`fit_mechanisms.R:464-465`,
  `tmle_txshift.R:260-263`).
- Observation weights `ipc_weights = (C_cens / g_C) * (C_samp / pi)` on the phase-two rows
  (`tmle_txshift.R:176`, `:112`).
- **`"standard"`** (`:269-285`): `y* ~ -1 + offset(logit Q(A, W)) + H(A, W)`, binomial,
  `weights = ipc_weights`, `start = 0`. The shifted prediction uses `H(d(A), W)` and
  `offset(logit Q(A + delta, W))` (`:357-368`).
- **`"weighted"`** (`:308-321`): `y* ~ offset(logit Q(A, W))`, an intercept only, with
  `weights = H(A, W) * ipc_weights`. The shifted prediction adds the same intercept (`:369-378`).
- Both maps back with the range of `Y` (`:346-351, 381-385`).
- Safety branch (`:288-307`, `:325-342`): if the fit has not converged or `abs(max(coef)) > 50`
  (`flucmod_tol`, `:252`), refit without `start`; then set `coefficients <- 0` if the refit fails.
  The second test reads the **first** fit's `coefs_fluc` (`:304, 339`). **[derivation]** A first-fit
  coefficient above 50 therefore always zeroes the refit, and assigning `$coefficients` changes the
  shifted prediction (`predict`) but not the observed-dose values (`fitted`).

## 4. The IPCW loop (TMLE)

Entered when `!all(C_samp == 1) && ipcw_efficiency` (`tmle_txshift.R:85`). Start (`:91-97`):
`eif_mean = Inf`, `eif_tol = 1/n`, `pi* = samp_estim`, `Q = Qn_estim`.

**Exact stopping rule** (`:100`, `:143-148`): keep iterating while

`abs(eif_mean) > eif_tol && n_steps <= max_iter`,

where after each pass `eif_mean = mean(D)`, `eif_var = var(D) / n`,
`eif_tol = sqrt(eif_var) / max(10, log n)`, and `D` is the length-`n` augmented curve. `max_iter`
defaults to 10 (`txshift.R:201`, `tmle_txshift.R:74`).

**One pass** (`eifs.R:145-313`):

1. Fluctuate the current `Q` with weights `g_cens weights * C_samp / pi*` (`tmle_txshift.R:112`,
   `eifs.R:162-168`).
2. Evaluate the full-data EIF at that fit (`eifs.R:176-184`).
3. Regress the unweighted EIF on `V` among phase-two rows and predict `G` on all rows
   (`:191-223`; section 5).
4. Tilt the sampling probabilities on all `n` rows, unweighted:
   `C_samp ~ -1 + offset(logit pi*) + G / pi*`, binomial, `start = 0`, with `pi*` passed through
   `bound_precision` (`:226-243`); same safety branch as above (`:248-262`). The new `pi*` is
   `fitted()` (`:265`).
5. `component = (C_samp - pi_new) / pi_new * G`, with `G` from step 3, not refitted (`:273`).
6. New weights `C_samp / pi_new` (`:276`). Refit the outcome fluctuation **from the same current
   `Q`** with them (`:283-290`) and re-evaluate the EIF (`:292-300`).
7. Back in the loop (`tmle_txshift.R:121-148`): the next pass's `Q` is
   `scale_to_unit(Q*_noshift)`, `scale_to_unit(Q*_shift)`; `pi*` and the weights are replaced;
   `D = eif - component`.

**What follows from the code ([derivation]):**

- **The loop will usually stop after one pass.** The refit in step 6 solves the fluctuation score, so
  the mean of the refitted full-data curve is zero and `eif_mean = -mean(component)`. The tilt solves
  `sum (C - pi_new) G / pi_old = 0`, so `mean(component)` is `n^-1 sum (C - pi_new) G (1/pi_new - 1/pi_old)`,
  second order in the size of the tilt.
- **From the second pass, `Q` is distorted.** Step 7 rescales each updated vector by its **own**
  minimum and maximum (`tmle_txshift.R:122-131`, `bound.R:58-61`), not by the range of `Y`, although
  the comment says "within bounds of Y". The smallest value becomes 0 and the largest 1, which
  `bound_precision` turns into logits near -37 and +37; the two columns are stretched differently.
  This happens for binary outcomes too. A result with `n_iter >= 2` is not a fluctuation of the
  initial fit and should not be read as a match or a mismatch of method.
- **Non-convergence would be an error.** The condition `n_steps <= max_iter` admits pass
  `max_iter + 1`, which writes row `max_iter + 1` of a `max_iter`-row matrix (`:93, 100-102, 144`).
- **Censoring weights drop out.** `eifs.R:276` forms the new weights without `g_cens`, and the step-6
  refit and EIF use them alone (`:283-300`). The censoring weights enter only step 1, which feeds the
  EIF regression. With some `C_cens = 0`, the returned `psi` and `eif` of the two-phase TMLE therefore
  fit whatever `Y` sits on those rows, at weight `1/pi*`. `NEWS.md:53-55` says the censoring weights
  "are not updated in the two-phase sampling correction"; the code goes further for the returned
  values. The package's censoring tests generate `Y` for every row, so this does not show there.

## 5. `eif_reg_type`

`"glm"` (`eifs.R:211-222`):

- formula `eif ~ <name 1> + <name 2> + ...` from `names(V)` (`:157, 212-213`), main effects only;
- `stats::glm` with no `family`, so **Gaussian identity**, and no weights, so the regression is
  **unweighted** among phase-two rows (`:214`);
- response: the unweighted full-data EIF `H(A, W)(Y - Qbar) + Qbar(d(A), W) - psi` (`:67-73, 193-195,
  214`), with `psi` the weighted plug-in (`:57-63`); `Qbar` is the pass's first fluctuation for the
  TMLE and the initial fit for the one-step;
- predictions on **all `n` rows** of `V` (`:218-221`).

`"hal"`, the default (`:191-209`): `hal9001::fit_hal` of the same response on the phase-two `V`,
`max_degree = length(v_names)`, `family = "gaussian"`, `cv_select = TRUE`, MSE; predictions on all rows.

## 6. The returned object

A list of class `"txshift"`; `call` is added in `txshift.R:398, 417`.

| path | fields | locators |
| --- | --- | --- |
| TMLE, two-phase, `ipcw_efficiency = TRUE` | `psi` (last pass's plug-in), `var = var(D)/n`, `eif = D` (length `n`), `.iter_res` (table `psi`, `var`, `eif_mean` per pass), `n_iter`, `estimator`, `.outcome` (phase-two `Y`), `.delta` | `tmle_txshift.R:157-169, 208` |
| TMLE otherwise | `psi`, `var = var(eif)/length(Y)`, `eif` (weighted), `n_iter = 0`, `estimator`, `.outcome`, `.delta`; no `.iter_res` | `:191-204`; `eifs.R:81-89` |
| one-step, two-phase, efficient | `psi` (corrected), `var = var(D)/n`, `eif = D`, `n_iter = 0`, `estimator`, `.outcome`, `.delta`, plus a second `psi`, `var`, `eif` and an `eif_unweighted` spliced in from the inner evaluation | `onestep_txshift.R:92-115` |
| one-step otherwise | as the second row | `:128-140` |

- `var` is **already the variance of the estimator**; the standard error is `sqrt(var)`.
- There is **no convergence flag** anywhere.
- **[derivation]** In the spliced one-step object, `$psi`, `$var` and `$eif` return the first match,
  which is the corrected value.
- **[derivation]** With two-phase sampling and `ipcw_efficiency = FALSE`, `eif` has length `n` but
  `var` divides by `length(Y)`, the phase-two count (`eifs.R:82`; `Y = data_internal$Y`).
- `confint` (`confint.R:57-72`) is a Wald interval `psi ± z sqrt(var)` when `.outcome` has more than
  two values, and for a binary outcome a delta-method interval on the logit scale, back-transformed.

## 7. What the one-step does differently

- No fluctuation and no loop: `fluctuation` and `max_iter` are not passed to it (`txshift.R:400-414`).
- Without two-phase correction (`onestep_txshift.R:116-125`; `eifs.R:57-79`):
  `psi = sum(w_norm * Q(d)) + mean(eif)`, with
  `eif = w * (H (Y - Q) + Q(d) - plug-in)`; `var` is computed from that curve.
- Two-phase (`onestep_txshift.R:73-99`): one call of `ipcw_eif_update` with `estimator = "onestep"`.
  The sampling probabilities are **not** tilted (`eifs.R:266-268`), the outcome is not refitted, and the
  censoring weights **are** kept (`onestep_txshift.R:84`). Then
  `D = eif - (C_samp - pi)/pi * G`, `psi = plug-in + mean(eif) - mean(component)`, `var = var(D)/n`.
- **Scale.** The one-step uses the `Q` table as given, with no back-transform (`eifs.R:52-55, 68`),
  while the internal `est_Q` returns unit-scale predictions (`fit_mechanisms.R:368, 464-470`).
  **[derivation]** For an outcome whose range is not exactly `[0, 1]`, the internal one-step subtracts
  unit-scale predictions from the raw outcome. The augmentation then still has the right limit if the
  density ratio is right, but the outcome model no longer protects against a wrong density, and the
  variance carries the unremoved outcome. An external **raw-scale** `Qn_fit_ext` with
  `estimator = "onestep"` is coherent, since no step on that path asserts the unit range. The tests that
  compare the one-step with the TMLE use binary outcomes, where the scaling is the identity.
- `NEWS.md:34-39` (the January 2021 entry) reports simulations with loss-to-follow-up censoring in
  which the TMLE outperforms the one-step for the two-phase correction; it recommends the TMLE and says
  "performance of the one-step estimator is much worse".

## 8. Changes in 0.4.0 (diff of `R/`)

| change | 0.4.0 |
| --- | --- |
| new `txshift(gps_bound = 0.01)` | `est_Hn` floors `noshift` at `max(1/rows, gps_bound)`; 0.3.8 floors at `1/rows` only |
| `est_g_cens(bound = 0.02)` | internal censoring predictions are floored; external vectors are not |
| `est_Q(scale_outcome = TRUE)` | optional fit on the original scale, with predictions then mapped to `[0, 1]` |
| other | documentation and formatting |

**[derivation]** `eifs.R`, `tmle_txshift.R` and `onestep_txshift.R` have no change in logic, so the
points of sections 4, 6 and 7 apply to 0.4.0 as well. A 0.3.8 and a 0.4.0 run can differ through the
density floor.

## What this means for S3 ([derivation])

- `tests/canonical/txshift/run_txshift.R` on cleverly-tmle `main` is a placeholder with
  `g_exp_fit_args = list(fit_type = "hal")`. S3 declares GLM nuisances on both sides, and the route for a
  GLM dose density is the external table: evaluate it at the four doses on the phase-two rows and pass
  `g_exp_fit_args = list(fit_type = "external")`, `gn_exp_fit_ext = ...`. With a normal density
  `upshift` is positive on every row short of underflow, so `H = g(A - delta | W) / g(A | W)`.
- Record `n_iter` for every draw. Expect 1. A draw with 2 or more uses the rescaled `Q` of section 4,
  so the runner's design should say in advance how such draws are reported.
- A pass in which the loop does not converge raises an error rather than returning a flag.
- Keep `C_cens` at its default in the comparison.
- txshift's one pass is not cleverly's one pass: txshift refits the outcome fluctuation from the
  **initial** `Q` with the tilted weights (step 6) and keeps the `G` of the pre-tilt fit (step 5).
- With a binary outcome, use the runner's own identity-scale interval from `sqrt(var)`, not
  `confint`, if the two sides are to be compared on one scale.

## Not obtained

- No R run: the error cases, the one-pass behavior and the `fitted` / `predict` remark above are read
  from the code and R semantics only.
- `haldensify`, `hal9001` and `sl3` internals, and `R/msm.R`.
- Hejazi et al. (2020/2021) was not re-read for this; see `rows/X7/sources.md`.
