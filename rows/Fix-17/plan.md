# Fix-17 plan: Cox hazard fit on separated data

Rev 2.1, 2026-11-18. Rev 2 adopted all ten findings of `plan-review.md` (table in section 9). Rev 2.1 adopts `implementation-review.md` (section 10). Code cited at cleverly-tmle main 5d34744c.

## 1. Defect

`CoxHazard.fit` (`src/cleverly/survival/cox.py:166-245`) maximizes the Breslow log partial
likelihood by Newton's method with step halving. A trial is accepted when
`value >= target - 1e-12` (line 212). The comment says this is false for a non-finite value. It is
false for `nan` but true for `+inf`.

`_loglik_parts` (lines 99-116) shifts the linear predictor by its global maximum,
`risk = exp(eta - max(eta))`. On data with a monotone partial likelihood (separation: a direction
`d` with `d'(z_i - z_j) >= 0` for every event `i` and every `j` in its risk set), Newton's iterates run along `d`. Once the linear predictor's range passes about 745, every
member of a late risk set underflows, `s0 = 0`, `log s0 = -inf`, and the log-likelihood is `+inf`.
The trial is accepted and the coefficients jump.

Reproduction (n = 400, `time` = rank of `-L1`, all events, so L1 orders the events perfectly):
`CoxHazard("main")` ends with the L1 coefficient 196.7 and cumulative hazards up to 3e235.

Rejecting non-finite values alone is not enough. With only `np.isfinite(value)` added, the same
fit stalls at L1 coefficient 118, score 1.5, cumulative hazards up to 9e140: before the sums reach
zero they pass through subnormal doubles, the computed likelihood loses its precision, and step
halving wanders among values that no longer track the true likelihood.

The defect is not specific to separation. On regular data with a heavy-tailed covariate
(lognormal, sigma 2.5 to 3, n = 2,000) main accepts `+inf` trials and ends unconverged with the
covariate's standardized coefficient at 21 to 32 and linear predictors of 800 to 1,400, while the
maximum has |eta| below 30 (plan review finding 2; reproduced, e.g. sigma 2.5, n 2000, seed 3).
Any fit whose Newton trial reaches a risk-set range of about 745 is exposed.

A second, milder case: no events in one arm. `CoxHazard` converges by the score tolerance with the
treatment coefficient near -28 on the standardized scale, `converged_ = True`, and no warning.
The fitted hazard in that arm is about zero, which is the limit of the likelihood (the extended
MLE). That fit is numerically sound but its separation is unreported.

## 2. What the fix must do

1. Never accept a trial whose likelihood is not resolved in double precision.
2. Stop at a defined point when the coefficients run to a monotone-likelihood boundary, with
   finite coefficients, a finite Breslow baseline and finite cumulative hazards for rows inside
   the fitting rows' range of the linear predictor.
3. Report separation whenever it occurs, including the score-tolerance case, without changing the
   fitted values of any fit that today never leaves the resolved range.
4. Keep every fit that never leaves the resolved range bitwise identical (X106 K8 relies on
   bitwise Cox results; registered studies, section 6).

## 3. Design

### 3.1 Resolved range

`_ETA_MAX = 0.4 * log(finfo(float).max)`, about 283.9. A trial is resolved when its standardized
linear predictor satisfies `max_i |eta_i| <= _ETA_MAX` on the fitting rows and its penalized
log-likelihood is finite.

Why this bound. With `|eta| <= 283.9`:

- every shifted risk `exp(eta_i - max eta) >= exp(-567.8) ~ 1e-247`, a normal double, so no risk
  set sum is subnormal and `log s0`, `s1/s0`, `s2/s0` keep full relative precision;
- the fit's unshifted Breslow risks `exp(Zs @ beta) <= e^283.9 ~ 1e123`, so `s0` cannot overflow
  for any n below about 1e185, and each baseline jump `d/s0 >= e^-283.9 / n` is normal;
- a cumulative hazard for a row inside the range is at most `n * e^567.8 ~ 1e247 * n`, finite.

The bound reads only the linear predictor, so the check costs one matrix-vector product per trial
and touches nothing inside `_loglik_parts`, which X106 K8 rewrites. A fit whose linear predictor
stays below the bound (every fit that is not running to a boundary: a hazard ratio of e^284 to the
mean unit) is unchanged bit for bit.

### 3.2 Step halving

The halving loop computes `eta = Zs @ trial`. A trial is unresolved when `max |eta| > _ETA_MAX`
(then it is not evaluated) or its value is not finite. An unresolved trial is halved exactly like
one that lowers the likelihood, and the fit carries on, with the existing caps (100 Newton steps,
30 halvings). A regular fit's Newton step can leave the range (heavy-tailed covariate, finding 1),
so leaving it is never by itself a boundary. The loop records whether the full step of the last
Newton iteration was unresolved.

### 3.3 Declaring a monotone-likelihood boundary

On separated data, halving and carrying on ends by itself: once the iterate is pinned at the
range's edge no halved step is accepted (reproduction: 17 iterations, 36 evaluations, L1
coefficient 92.5, max |eta| = 283.9). A boundary is declared when either

- (a) the fit ends without convergence (no accepted step, or the step cap), its last full step was
  unresolved, and the iterate's `max |eta| > _ETA_MAX / 2` (pinned at the edge); or
- (b) the fit ends by the score or step tolerance and coxph's infinite-coefficient test fires
  (3.4).

The non-finite score exit is not a boundary: inside the range it is reached only by non-finite
input, and keeps a generic non-convergence warning (finding 9). A fit stuck at its start with no
accepted step (the nan-injection test) is not pinned and keeps the generic warning.

A boundary fit is not a maximum-likelihood estimate; it is the point the Newton path reached
where the likelihood is still resolved. The hazards the separating direction sends toward zero or
infinity are then below about e^-284 (or above e^284) relative to the mean unit, so they are at
their limit to far beyond any statistical precision.

### 3.4 Reporting

New fitted attribute `monotone_likelihood_ : bool`, set by 3.3. `converged_` keeps its meaning.

coxph test (`R/coxph.fit.R` 106-119, read first-hand): with `u` the penalized score and
`V = pinv(info)` (pinv because the `lstsq` fallback runs exactly when `info` is singular, and R
zeroes singular columns, finding 5a), flag coefficient j when `|u V|_j > eps` and
`> sqrt(eps) |beta_j|`, `eps = 1e-9`, on the standardized scale. The standardized scale is
deliberate: the relative criterion is scale-free and the absolute one then refers to unit-variance
columns (finding 5b). Columns coupled to the run through `V` pass the test with a step orders of
magnitude below the run's own (no-event arm with interactions: 1.7e-4 against about 0.5); only
columns with a step of at least a tenth of the largest are named (finding 5c). For case (a), the
named columns are those with the largest standardized coefficients (at least half the largest).

One `ConvergenceWarning` per boundary fit, R's wording: "the coefficients of <columns> may be
infinite", that the fit stops along its Newton path where the likelihood is resolved and is not an
MLE, and the remedies (ridge `penalty=`, or `StratifiedNelsonAalen` on a separating discrete
column). Other non-converged fits keep a generic warning.

`select_hazard` is unchanged. Its held-out `partial_log_likelihood` reads rows the bound does not
cover and can be `+inf`; the existing finiteness ranking guard then drops that member, which is
right (finding 8).

### 3.5 Not changed

- `_loglik_parts`, `partial_log_likelihood` and the Breslow baseline formula.
- Predictions for rows outside the fitting rows' range of the linear predictor. The engine
  predicts at held-out rows with A set to 0 and 1 (`engine.py:784-800`). Checked: on the
  separated reproductions both treatment-set copies give finite cumulative hazards (largest about
  1e175 with `"main"` and `"interaction"`), and an engine fit whose training folds hold a
  separated cause gives finite estimates and SEs (tests). A row far outside the training range can
  still overflow; not widened here.
- A Firth-type penalty (Heinze and Schemper 2001; not read here) as an automatic remedy: it changes the estimator
  of every fit and needs its own first-hand read and study; out of scope. The warning names the
  ridge penalty that exists.

## 4. Tests (`tests/unit/test_continuous_survival.py`)

- `+inf` injection: a trial away from zero reads `+inf`; the fit stays at zero with the generic
  warning. Fails on main.
- Heavy-tailed regular witness, `(n, seed) = (400, 6)` and `(2000, 3)`: converged, no warning,
  `monotone_likelihood_` false, score below 1e-9, max |eta| below half the bound; and with the
  bound disabled a trial does pass it (the witness is live). The n = 2000 case fails on main (the
  +inf acceptance); both fail under rev 1's stop rule (mutation control for 3.2/3.3).
- Perfect ordering, `"main"` and `"interaction"`: the warning names covariate 1, the fit is pinned
  (`_ETA_MAX/2 < max |eta| <= _ETA_MAX`), baseline jumps finite and positive, cumulative hazards
  finite on both treatment-set copies. Fails on main.
- No events in one arm: warning names only the treatment for `"treatment"`, `"main"` and
  `"interaction"`; `converged_` and `monotone_likelihood_` true; coefficients bitwise equal to a
  fit with the bound disabled; with `_INF_EPS = inf` the warning disappears (mutation control).
- Engine: one treated event of cause 1 kept, so cross-fit training folds are separated: the
  separation warning is raised and every estimate and SE is finite.
- Ridge on the separated data: converged, no warning. Regular fits, all three term sets: no
  warning, `monotone_likelihood_` false.
- nan injection: stuck at zero, generic warning, not a boundary.

## 5. Docs

`CoxHazard` docstring: a Notes paragraph on monotone likelihood, the bound, and the attribute
(numpydoc: `monotone_likelihood_` documented where fitted attributes are). Technical reference page
for continuous-time survival, if it lists `CoxHazard` behaviour: one sentence. Prose ledger refresh
for any doc change.

## 6. Studies

Registered studies whose fits use `CoxHazard`: `continuous-time-survival`
(`tests/studies/continuous_survival*.py`) and `continuous-survival-functionals`. X6 PR A's
`continuous-survival-variance` is on a branch and regenerates anyway.

Under 3.2 a fit's result changes only if main evaluated a trial to `+inf` or accepted a trial
above the bound (a trial above the bound that main rejected for a lower value takes the same
halving path). The measurement records the largest |eta| of any evaluated point (trials and
iterates) and the count of `+inf` trials; if the former stays below the bound, both conditions
fail trivially. Measured on
main's code with a counter in `_loglik_parts` and the targeting walk skipped: primary-cell draws of
both studies, the misspecified-nuisance engines, the no-cross-fit engine and the positivity and
dependent-censoring laws (counts and the largest `|eta|` reached by any trial in
`rows/Fix-17/impact.md`). If no trial reaches the bound, the change is result-neutral for these
studies and is declared in `tests/canonical/provenance-revisions.md`; no rerun. Otherwise the
affected studies regenerate under the study rules.

## 7. Coordination

- X106 K8 (`claude/x106-part-k8`, unmerged) splits `_loglik_parts` and changes the trial line to
  `_loglik(trial, ...)`. Fix-17 touches the halving loop only; whichever merges second resolves
  one line. Tell the K8 thread.
- X6: tell its thread before the PR; no conflicting lines (`engine.py` untouched).

## 8. PR

One cleverly-tmle PR: `cox.py`, tests, docstring, provenance revision line, prose ledger if
touched. Targeted tests only in the cloud.

## 9. Plan review findings

| finding | adopted as |
| --- | --- |
| 1 blocker: stop rule stops regular fits | 3.2 halve and carry on; 3.3 boundary only when pinned or by coxph's test |
| 2 blocker: defect wider; impact criterion | section 1 paragraph; section 6 criterion |
| 3 bound arithmetic, regular outlier beyond the range | kept symmetric bound; stated in the docstring Notes |
| 4 bitwise wording | section 6 criterion |
| 5 coxph test details | 3.4 (pinv, standardized scale, naming rule, R's wording) |
| 6 counterfactual rows | 3.5 checked; tests on both treatment-set copies and an engine fit |
| 7 missing tests | section 4 |
| 8 select_hazard sentence | 3.4 |
| 9 non-finite score exit | 3.3, generic warning |
| 10 docs | docstring Notes; no technical-reference page names `CoxHazard` convergence |

## 10. Implementation review findings (rev 2.1)

| finding | adopted as |
| --- | --- |
| major 1: a regular `"interaction"` maximum just past `max |eta| <= 283.9` (lognormal sigma 3.5) was pinned and falsely flagged | the bound is now on the spread, `ptp(Zs @ trial) <= _SPREAD_MAX = 0.8 log(max double)` (about 568); the design is centred, so the predictor spans zero and every 3.1 guarantee holds with `exp(+-568)`: shifted risks at least `1e-247`, unshifted baseline risks at most `1e246`, a fitting row's cumulative hazard at most `n * 1e247`. Rule (a) reads "pinned" as spread above `_SPREAD_MAX / 2`. The reviewer's cases now converge, bitwise with main |
| major 2: docstring wording | Notes rewritten: the log partial likelihood climbs to a limit it never reaches; coxph's test is a heuristic that a small separated sample can pass; the constant's comment no longer says only boundary runs reach it |
| major 3: K8 overlap is more than one line | listed for the K8 thread (trial line, the three test injections to `_loglik`, `test_cox_blocks.py` warning text and count, fixture comment); whichever merges second does it |
| minor: penalized fit pinned is called monotone | rule (a) requires `penalty == 0`; a pinned penalized fit gets the generic warning |
| minor: redundant warning filters | removed |
| minor: censoring-model engine test missing | the engine test is parametrized over the outcome and the censoring hazard |
| minor: no Attributes section | kept in Notes, as the class documented `converged_` before (no Attributes section) |
| minor: provenance revision line | not needed: Python module hashes in a manifest are not gated (CLAUDE.md); result-neutrality is recorded in `impact.md` |
| minor: warning volume inside `select_hazard` | accepted: one warning per separated fit is the report the row asks for; studies suppress warnings |
