# X54 (l) design review: S-l2 and S-l3 pilots (Opus, 2026-12-21)

Reviewed: cleverly-tmle `claude/x54-l23-code` at `a55df93f31a`; plan `rows/X54/plan.md` rev 7.2
(1.2 item 3, 5.0, 5.2, 5.3, 5.7, 5.8), `progress.md` "Current state", `diag/l-step6/README.md`.
Probes ran on one core with `PYTHONPATH=.`. The scripts are in `/tmp/probes/` and are not
committed. Each probe used the `probe` stream or ad hoc seeds, never `pilot`.

## Verdict: fix first

Four blockers. Each one changes the pilot numbers that 5.2 says the pilot must deliver. One
makes about 5,200 estimate cells red by construction. One attaches the wrong seed to S-l3. Two
assign losses to the wrong kinds. None needs a plan redesign, and each fix is small. Once they
are fixed, the law, the truths, the S-l3 projection, the composed `always` contrasts and the
runner are sound enough to run the pilot. A re-review is not needed if the fixes land as
described here with the tests named.

What checks out:

- **Law and truths.** The code matches 5.2 term by term. I checked these terms: $L_k$ on
  $s_{k-1}$; the centred multinomial; censoring after $A_k$; $0.4L_K$ in the end outcome; one
  latent per factor and $A_1$ arm; $b_1 = 0.2$; and the cause-share latent at
  `u[k + node - 1]`. The truths enumerate exactly over $L$ and use Legendre quadrature on each
  half-line, so the sign rules have no kink inside a cell. The stochastic regimen's truths match
  Monte Carlo at 5 x 20,000 clusters (z within ±1.6 on `k2_l3_censored_end` and
  `k3_l3_none_survival`).
- **S-l3 projection.** An independent check fitted the working model by GLM on counterfactual
  draws (5,000 clusters per regimen, cluster-robust SE), with no LTMLE involved. It reproduces
  `coefficient_truths` on `k2_l2_censored_competing`, `k3_l3_none_survival` and
  `k2_l3_censored_end` for all three links: |z| ≤ 2.1, except the `q` coefficient at 2.6 to 3.2.
  That coefficient's draws reused one seed across the three designs, and a separate check with
  fresh seeds confirms the stochastic truths.
- **Package `MSM` weights (g).** With no `weights=`, the package weights every
  (regimen, horizon) cell and every unit uniformly (`longitudinal/msm.py:408-414`, `_cell_weights`
  at 460). Each cause gets its own projection (`longitudinal/msm.py:30`). Survival and competing
  designs project the cumulative risk or incidence (`horizons=None` means every node). The truth
  code does the same.
- **Regimen independence (c).** On three configurations I fitted every regimen, then refitted
  without `adverse` and `stochastic`. All 49 remaining estimates kept their estimate, SE, df,
  trigger and floor exactly. The configurations were `k2_l3_censored_survival` J6 cross-fitted
  estimated, `k3_l2_censored_end` J8 in-sample known and `k2_l2_censored_competing` J10
  cross-fitted known.
- **Kinds (h).** The declared kind equals the package kind on every estimate of six designs
  (end, survival, competing and both continuous designs).
- **Runner.** A pilot-stream smoke ran both specs: S-l2 on `k3_l3_censored_competing`,
  `unequal40`, J4, 6 replicates, and S-l3 on `k2_l2_censored_survival`, `equal40`, J6, 4
  replicates. It wrote every declared file, listed the unreadable cells, and the lost records
  match.

## Blockers

### B1. S-l3 never reads its own seed: its draws are S-l2's draws

`key_rows` draws with `draw_seed(name, sizes, clusters, replicate, stream)`
(`few_cluster_longitudinal_designs.py:768-770`). That call takes the default `seed=SEED`, which
is S-l2's 20261230 (`:591-599`). `Spec.seed` is declared (`:573`) but nothing reads it. So every
S-l3 draw is the S-l2 draw with the same (design, sizes, J, replicate, stream). Plan 5.3 says
S-l3 runs "on its own seed streams". The S-l3 failure records then name seeds that do not
reproduce the lost draws. They are computed with `study.SEED` = 20261232
(`few_cluster_longitudinal_msm_properties.py:122-128`), and the draws were not.

**Fix.** Pass `seed=spec.seed` in `key_rows`. Have S-l2's `records_of` pass `study.SEED`
explicitly. Add a test that a key's first frame from `key_rows(spec=S_L3)` equals
`law.draw(..., draw_seed(..., seed=S_L3.seed))`, that it differs from S-l2's frame, and that the
seed in each spec's failure record reproduces the draw. Also add a check, as S-l1 has, that the
four seeds 20261230 to 20261233 differ from every registered study's seeds.

### B2. Contrasts against `always` that are zero by construction are withheld on every draw

On every curve design with K ≥ 2, `rule` and `first` assign the top level at node 1, as `always`
does. So `rule vs always @ t=1` and `first vs always @ t=1` are the same functional on both
sides: truth 0, estimate exactly 0, SE exactly 0. A probe on `k2_l2_none_survival` and
`k3_l3_censored_competing` at J10 gives `psi 0.0 se 0.0`, and `readings` writes
`trigger='zero standard error'`. `readings` (`:486-497`) withholds a zero SE, and G1 counts a
withheld draw as a miss. Each such cell therefore has all-draw coverage 0 at every count. That
puts `rule_contrast` at 40 on all 16 curve designs and `contrast_static` at 40 on the 8 binary
curve designs, for a reason that has nothing to do with intervals. The scale is 36 declared
estimates on 16 designs, or 5,184 estimate cells (24 `rule_contrast` and 12 `contrast_static`).
Exact-law tests cannot see this, because the truth is a finite zero.

**Fix.** Do not declare a pair whose two regimens assign identically at every node through the
horizon. Check this generically in `estimands()` by comparing the plans node by node up to `t`,
so nothing is hard-coded. Add a test that no declared estimate has a structurally zero truth.
Use a mutation witness: put the pair back and confirm the test fails. The duplicates noted in n2
are a related, harmless case.

### B3. A refused `never` loses the whole draw for every regimen of the design

`fit_draw` never drops the reference (`:257`), so a draw whose `never` has no follower loses
every cell of the design. On the deep designs `never` is often the *least* followed static plan,
because $L_k$ pushes the treatment toward the top level. Measured shares (`/tmp/probes/loss.py`,
`unequal40`):

| design, J, configuration | `never` refused (whole draw lost) | other regimens dropped |
| --- | --- | --- |
| `k3_l2_censored_competing`, 4, cross-fitted estimated | 14/40 | rule 1/40, always and first 0 |
| `k3_l3_censored_survival`, 4, cross-fitted known | 15/40 | middle 15, adverse 14, rule 3, always 1 |
| `k3_l3_censored_competing`, 4, cross-fitted known | 10/30 | adverse 14, middle 11, rule 9, always 6 |
| `k3_l3_censored_survival`, 6, in-sample estimated | 4/30 | adverse 4, middle 2, rule 1 |
| `k3_l3_censored_competing`, 10, cross-fitted known | 2/40 | adverse 13, middle 6, rule 3, always 2 |
| `k3_l2_censored_survival`, 6, cross-fitted known | 1/40 | first 1 |

On `k3_l2_censored_competing` at J4, for example, `always`, `first` and the stochastic regimen
can be read. The current code would still put their kinds at a 35% loss. Plan 5.2 asks the
pilot for lost shares "per design, kind and count", and the 5.2 adverse-rule clause exists so
that "a single unreadable regimen" does not decide the other kinds. Losing the reference breaks
both. The levels do not read `reference=` (5.2; my probe shows the estimates do not depend on the
other regimens), so the draw can be kept.

A second, smaller hole: `_UNFOLLOWED` matches only the deterministic wording. A policy regimen
is refused with "regimen 'stochastic' puts probability on 2.0 at time 3, but no unit ..."
(`sequential.py:3758`) or "no unit's observed treatment history ... under regimen ..."
(`:3790`). Neither matches, so the whole draw is lost. This happened once in 40 draws on
`k3_l3_censored_survival` at J4.

**Fix.** When the refused regimen is the reference, refit without it and with
`reference=ALWAYS`, or with `reference=None` if `always` was also dropped. Report the reported
contrasts' cells through the composition already validated by test 14, generalised to any static
base. Only `never`'s own cells and the contrasts that read `never` then lose the draw. Widen the
regex to every follower or support refusal that names a regimen (the three wordings above). Add
tests: (i) a constructed draw with no `never` follower keeps `always`'s cells; (ii) the
composed-vs-`always` contrasts on that draw equal a `reference="always"` fit without `never`;
(iii) a stochastic refusal drops only `stochastic`. S-l3 is unaffected: there a refusal must lose
the fit (accepted, see (c)).

### B4. The estimated treatment model refuses at separation as the censoring GLM did

Choice (a) replaced the censoring `GLM` because it refused at separation. The treatment model
uses the same package `GLM`, and it refuses the same way at the small counts:

| design, J (cross-fitted estimated, `unequal40`) | treatment-`GLM` refusals |
| --- | --- |
| `k3_l3_censored_survival`, 4 | 17/40 ("information matrix is singular", "within 1e-13 of 0 or 1", "multinomial fit did not converge") |
| `k3_l3_censored_competing`, 4 (runner smoke) | 4/6, every draw whose `never` was followed |
| `k3_l2_censored_competing`, 4 | 4/40 |
| `k2_l2_censored_survival`, 4 | 2/40 |
| `k3_l3_censored_end` and `k3_l3_none_end`, 4 | 1/30 and 1/40 |

Because the two mechanisms are gated together, these learner refusals raise the floor of every
kind on those designs and counts. That contradicts the reasoning behind (a) and plan 2's "no
learner is a key". The library leaves the learner to the user, and a floor should not move
because one learner cannot fit a separated cell.

**Fix.** Treat the treatment model the way (a) treats censoring. Use a separation-tolerant,
main-effects multinomial logit over the history, which is correctly specified, since the law's
baseline-category logits are linear in $(W_2, L_k)$. `LogisticRegression(C=1e6, max_iter=5000)`
is near-unpenalized, handles singular designs, and is S-l1's and this study's
`shift_classifier`. Alternatively, write a multinomial version of the study IRLS. Either way,
declare it parametric. Re-run `probe_lost.py` to show the estimated mechanism loses no fits
except the 5.2 unfollowed regimens. Record this in plan 5.2 together with (a). If the owner keeps
the package `GLM` on purpose, the plan must say so, and the design test must report learner
refusals separately from interval failures, so a floor raised only by them can be told apart.

## Majors

### M1. The pilot outputs miss three inputs that 5.2 and 1.2 say the pilot sets (i)

1. **Follow shares of dropped and lost draws.** `pilot_draws` reads the fit's rows. A regimen
   that was dropped, or a fit that was lost, writes no row, so it records no follow share for
   that draw. The share is "read from the data and the declared regimen only, before any
   learner" (1.2 item 3), and the missing draws are the low-follow draws. So the per-regimen
   5th percentile is truncated from below and $f_{min}$ comes out too high. That errs toward
   the label, but it also misstates the noise at the bound that test 13 reports. At J4 to J10
   `adverse` is dropped on 10% to 50% of draws on the deep designs. **Fix:** compute each
   non-static regimen's follow share on every draw from the frame and the declared regimen.
   `law.rule_level` and `stochastic_top` with the `_reached` logic suffice. Write it to
   `pilot-draws.parquet` for every draw, including dropped and lost ones, with a `fitted` flag.
   Add a test that it equals the package's share on fitted draws.
2. **The shift ratio for $b_{policy}$.** 1.2 item 2 declares $b_{policy}$ from the pilot's
   95th percentile of $\max_k |\delta_k|/\mathrm{sd}(A_k)$ on the fit's rows. The policy kinds
   are not in `PILOT_DRAW_KINDS` (`:647-649`), and no row carries the ratio. **Fix:** add
   `policy_mean` and `policy_contrast`, plus a `shift_ratio` column computed as the package
   computes it. Add a test that checks it against the package.
3. **Timing of configurations that lose every draw.** `key.csv` groups the rows by fit
   (`:995-1012`). A configuration that lost every draw is missing entirely. The smoke's
   `ltmle_cross_fitted_estimated` row is absent, with both its CPU and its lost-fit count. Lost
   fits' CPU is never counted either. The property shards are packed from these timings. **Fix:**
   write one row per configuration in `fits_of`, and time lost fits too.

## Minors

- **m1. No test for the runner.** The fast tests do not cover `key_rows` checkpoints and resume
  (whole key equals the same key in parts, which 5.7 says is "tested"), `run_shard` resume from
  scratch, `summarize_shard`'s unreadable path, `combine`'s "every declared cell once", or
  `records_of`. My smoke and a read of the flush arithmetic found no bug. Port S-l1's runner
  tests, with `ROW_CHUNK` monkeypatched small.
- **m2. The regimen-independence claim has no test.** `fit_draw`'s docstring says it is "checked
  exactly by the design test" (`:238-240`), and no test checks it. My probe confirms it (49
  estimates exact). Add it as a fast test on one in-sample and one cross-fitted configuration,
  since (c) rests on it.
- **m3. The adverse-rule clause reads a 400-draw point estimate against the 1% bound.** At 400
  draws a true 1% loss gives 4 ± 2 losses, so near the bound the decision is a coin flip. Declare
  it instead on the predicted probability that the property run exceeds its allowance
  (`floor(0.01 n)` with the registered accounting at the decisive looks), or on a Jeffreys upper
  end. Write this down before the pilot is read.
- **m4. The clause-1 latent step cannot run.** `draw` has `latent=` (`clustered_panel_laws.py:312`),
  but keys are (design, sizes, J), and `key_rows` cannot pass a latent. The step pilot of 5.2 needs
  a `latent` field on the spec or the key, distinct seed labels, and step-law cells. Add these
  before the pilot is read, so a failed licensing does not wait on code.
- **m5. `PanelKnownMechanism` with a single class.** `predict_proba` for censoring always
  returns `[censored, uncensored]`, but `classes_` comes from `y`. With `classes_ = [1.]`, the
  package's `predict_mean` reads column 0 and returns about 0.09 as P(uncensored). Treatment
  returns the constant 1. A probe confirms both. The package prevents this today, because a
  single-class fold is predicted as its constant before the learner is called
  (`sequential.py:4162`). As a result, the "known" mechanism is the empirical constant in such
  folds. A training fold or at-risk set holds one censoring or treatment class on about 4% to 23%
  of draws at J4 to J6 on the censored K = 3 curve designs (`/tmp/probes/single2.py`). **Fix:** set
  `classes_` to the declared classes in `fit`. State in the module docstring that single-class
  folds take the package's constant.
- **m6. The S-l3 package kind (h).** `package_kind=estimate.floor_reason or ""`
  (`few_cluster_longitudinal_msm.py:232`) records a reason, not a kind. Record the package kind
  as the estimator computes it, `msm_{link}` when the term count is in `KIND_RANGES`
  (`estimator.py:6390-6393`), and keep the reason separately. The declared `Estimand.kind` is the
  placeholder `"msm"` with `regimen` holding the term and `horizon=0`. Any code that keys floors
  must read the row's `kind`, never `estimands()`. Say so in the docstring, or set the kind per
  link.
- **m7. Record the step-6 deviations in the plan before the pilot.** These are (a), B4's
  learner, (b) (the policy keys gate on the estimated mechanism only, whereas 5.2 says "gated
  together"), B3's reference handling, and (f) (the pilot reads the registered bootstrap rule,
  and the 5.8 delta-method form applies to the property run).

## Nits

- **n1.** `draw_seed` keeps 32 bits (`generate_state(1)[0]`). At R = 8,000 that gives about
  0.0075 duplicate-draw pairs per key, or about 8 within S-l2's 1,140 keys. The effect is
  negligible, but `generate_state(2, np.uint64)` or passing the `SeedSequence` removes it.
- **n2.** On curve designs with K ≥ 2, `rule @ t=1` and `first @ t=1` are exactly `always @ t=1`,
  and `rule vs never @ t=1` and `first vs never @ t=1` are exactly `always vs never @ t=1`. These
  are duplicate cells in `rule_mean`, `rule_contrast` and `contrast_static`. They are harmless,
  but they add cells to the key sizing and carry no information. Either drop them along with B2,
  or count them in 5.0's chance-raise sizing.
- **n3.** S-l3 drops the continuous designs (`fits_of` returns `()`). Confirm that the step-3
  probe's refusal of `msm=` with a node policy is on 1.1's refused list, as 5.3 requires.
- **n4.** S-l1 diagnoses heavy-tailed SEs by kurtosis. On S-l3, `diag/l-step6` saw a one-draw
  |z| of 3.8 to 4.2 on `k2_l2_censored_competing`. The pilot's moments will show whether this is
  a heavy-tailed SE. The independent projection check above rules out a truth error.

## The step-6 choices (a) to (j)

| choice | judgement |
| --- | --- |
| (a) `SeparationTolerantLogit` for censoring | **Accept.** It is correctly specified (a main-effects logit contains $\mathrm{expit}(-2.5+0.3W_1+0.3L_k)$), parametric, and S-b's convention. It is a learner choice, not an interval change. Incomplete without B4. |
| (b) continuous designs estimated only | **Accept.** There is no known-mechanism input to the classifier ratio route, and the classifier is correctly specified: for a unit-variance normal, the shift's log density ratio is linear in $(a, W_2, L)$. The deviation from 5.2's "gated together" goes in the plan (m7). The pilot must still deliver $b_{policy}$ (M1.2). |
| (c) drop an unfollowed regimen and refit (S-l2); whole fit lost (S-l3) | **Accept the principle; fix the reference case (B3) and the regex.** Independence holds exactly (probe), but it needs a test (m2). S-l3: correct, since dropping a regimen changes the projection. |
| (d) `always` contrasts composed from the `never` fit | **Accept.** Test 14 checks estimate, SE, df and trigger against a `reference="always"` fit, and the restamp witness fails without the restamp. Remove the zero-by-construction pairs (B2). |
| (e) fewer than 2 kept draws means unreadable | **Accept.** It uses the registered `exhausted` path, and the cell reads red in every role. `combine` counts unreadable cells in its declared-cell check. The design test must read `property-unreadable.csv` as red (state it in test 13). |
| (f) the pilot reads the bootstrap rule | **Accept.** The pilot reads point ratios for licensing and coverage for the predicted floor. 5.7 m4 measured the bootstrap-to-delta gap at 0.010 at 400 draws, which cannot move a licensing decision at 0.70. Record it (m7). |
| (g) S-l3 columns and the uniform projection | **Accept.** It matches the package's uniform (regimen, horizon) weighting and the per-cause projections, and it is verified independently of LTMLE (above). |
| (h) kinds | **Accept S-l2** (declared equals the package kind on all probed estimates). **S-l3:** m6. |
| (i) pilot outputs | **Insufficient:** M1 (follow shares of dropped draws, the shift ratio, timing). The lost, withheld, licensing, predicted-floor and primary inputs are present. Their meaning is corrupted by B2 and B3 until those are fixed. |
| (j) seeds and hashing | **The seed values are fine** (distinct from S-l1's 20261130/31 and every other study's). **The wiring is broken for S-l3 (B1).** The hashing follows S-l1's pattern; 32-bit state (n1). |

## Checklist

1. **Law and truths:** correct and exact. The only defect is B2, a declared estimand that is
   degenerate, not a truth error.
2. **Controls:** the IID control can show the failure where the latent makes the clusters
   dependent. Licensing is per law from the pilot, as declared. The step latent cannot run yet
   (m4).
3. **Ladder and cell sizes:** as plan 5.2. B3 and B4 change which cells the pilot finds readable
   at J4 to J10.
4. **Replication counts:** 400 per pilot cell is adequate for the predicted floor and for
   licensing. It is too noisy for the adverse-rule clause at the 1% bound (m3).
5. **Something to measure:** not for the 5,184 zero-by-construction cells (B2), nor for
   $b_{policy}$ (M1.2).

## Remediation (row thread, 2026-12-21, cleverly-tmle `claude/x54-l23-code` at `bf7e132d`)

| finding | disposition |
| --- | --- |
| B1 S-l3 seed | Fixed: `key_rows` draws with `spec.seed`; test `test_each_study_draws_from_its_own_seed`. |
| B2 zero-by-construction pairs | Fixed: `agrees()` drops pairs that assign the same level through the horizon; test checks no declared pair agrees and no draw reads a zero SE. Plan 5.9. |
| B3 refused reference | Fixed: a refused reference is dropped with `reference=None`; undeclared-by-fit contrasts are composed (`compose`, generalised from `compose_always`); regex matches every "no unit" wording. Tests: refused `never` keeps `always` and equals a `reference="always"` fit; the three wordings. Plan 5.9. |
| B4 treatment at separation | Fixed: `ParametricMultinomialLogit` (C = 1e6, parametric). Plan 5.9. |
| M1 pilot outputs | Fixed: `pilot-follow.csv` (every draw's follow share from the frame, shift ratio on continuous designs; test equal to the package's reading), policy kinds in the compact draws, `key.csv` times every configuration with lost fits. |
| m1 runner tests | Fixed: resumed key equals uninterrupted; shard combines every declared cell with an all-lost key. |
| m2 independence test | Fixed: `test_estimates_do_not_read_other_regimens`. |
| m3 adverse removal rule | Declared on the Jeffreys posterior probability of a share above 0.01 at 39 clusters (plan 5.9). |
| m4 step pilot path | Fixed: `--latent step`. |
| m5 known mechanism classes | Fixed: declared classes; test 11 still passes to 1e-12. |
| m6 S-l3 package kind | Fixed: `msm_<link>` at the measured term count, as the estimator computes it. |
| m7 plan record | Done: plan rev 7.3 section 5.9. |
| n1 32-bit seeds | Accepted as is (negligible). |
| n2 duplicate t = 1 levels | Kept as their own cells (plan 5.9); they cost sizing only. |
| n3 continuous designs in S-l3 | Probe: `msm=` composes with a node `Shift`, so S-l3 now covers them with the five-term shift model (plan 5.3's condition, 5.9). |
| n4 one-draw z of 4 | Noted; the pilot's moments read it. |

## Re-review of the remediation (Opus, 2026-12-21)

Reviewed: cleverly-tmle at `bf7e132d9f3` (the four fix commits after `a55df93f`); plan rev 7.3
section 5.9. **The fix commits are not on the remote.** `origin/claude/x54-l23-code` is still
`a55df93f`, and `bf7e132d9f3` exists only in the local clone at `/home/user/cleverly-tmle`, so
the branch must be pushed before a pilot runner can check it out. Probes ran on one core with
`PYTHONPATH=.`, on the `probe` stream or ad hoc seeds. The scripts are in `/tmp/rr/` and are not
committed.

### Verdict: fix first

There is one new blocker, R1. It predates the remediation: it sits in `compose_always`, which
became `compose`. Neither the first review nor test 14 caught it. It loses whole fits the way B3
did. There is also one major, R2, which concerns S-l3 availability and needs a declaration, not
a code change. Every other fix is correct. Once R1 is fixed with its test, the pilot may run
without a further re-review.

### What checks out

- **B1.** `key_rows` draws with `spec.seed`. S-l2's failure records use the default
  `SEED = 20261230`, and S-l3's records pass `study.SEED = 20261232`. Both match the draws.
- **B2.** `agrees()` removes exactly the zero-by-construction set. That set is `rule` and `first`
  against `always` at $t = 1$, on the curve designs with $K \ge 2$, for each cause: 24 + 12 = 36
  estimates. No other declared pair agrees:
  - At $t \ge 2$, `rule` is history-dependent (`None`), and `first` assigns 0 at node 2.
  - On the end designs the only horizon is $K$, so the pairs differ at node 2. With $K = 1$, the
    `rule` (`W1 > 0`) and `adverse` rules are not constant, and `first` does not exist.
  - `stochastic` and `middle` never agree with `always`.

  A probe of 12 cross-fitted estimated draws of `k3_l3_censored_survival` at J4 found no
  zero-SE reading.
- **B3.** The `reference=None` refit is correct. `LTMLE._reference` takes `regimens[0]`. With
  `never` dropped, that is `always`, so the fit reports every `X vs always` itself and
  `fit_rows` takes the package's estimate. `compose` only runs while `never` is still the
  reference, so its base is always `always`. Its generalisation to another base is therefore
  never exercised, and it would be correct if it were. The kind and follow share come from the
  package's own `contrast_kind` on the same fits.

  The regex is not too broad. It sits behind `except LongitudinalError`, and `DataError` is not a
  subclass of `LongitudinalError`. It needs "no unit", and its match must be a regimen of the
  current fit. The only `LongitudinalError`s that say "no unit" are the three refusals at
  `sequential.py:3760` and `:3791-3796`, and each names its regimen first. The missing-level
  refusal (`sequential.py:1456`) does not say "no unit", so it still loses the fit, which is
  correct. `_unidentified_message` says "No unit", capitalised, raises `DataError`, and cannot
  fire with the known mechanism's positive probabilities. On `k3_l3_censored_competing` J4
  cross-fitted known, 3 of 15 draws refused `never` and kept every other regimen.
- **B4.** `ParametricMultinomialLogit` works in the package's protocol, checked with sklearn
  1.9.1:
  - `clone` and `get_params` return `{C, max_iter}`, and the clone keeps the class.
  - `nuisance_class` reads `"parametric"` through the class marker. The exact-class rule would
    not have matched a subclass.
  - A binary node goes through `predict_mean`, which reads column 1. A three-level node goes
    through `predict_probabilities`, which maps columns by `classes_`.
  - A separated binary and a separated three-level target both fit.

  In 12 draws of `k3_l3_censored_survival` at J4 cross-fitted estimated, no fit was lost to the
  learner. The first review's GLM lost 17 of 40 there. The cost is that near-separated fits now
  reach `g_bounds = 1e-8`: 48 reference rows of those 12 draws have SE > 1. That is the honest
  MLE limit, and it shows up as interval width, not as a loss.
- **M1.** `draw_follow` equals the package's `_follow` to 0 on 18 draws. The draws cover
  `k3_l3_censored_competing`, `k1_l2_censored_end`, `k1_l3_none_end`, `k3_l2_censored_end`,
  `k2_l2_censored_survival` and `k3_l2_none_competing`, cross-fitted known, J8, with dropped
  regimens. The frame already blanks treatment after an event, which `_reached` removes
  separately. The shift ratio is $|\delta|_{\max}/\min_k \mathrm{sd}(A_k)$ over the rows that
  reach node $k$, with `ddof=1`. Since $\delta$ is the same at every node, that equals
  $\max_k |\delta_k|/\mathrm{sd}(A_k)$. It matches the point convention
  (`estimators/_estimand_kinds.py:162`). The package has no longitudinal policy ratio yet, so
  there is nothing to test it against. When the package gains one, it must use this definition.
  The per-configuration timing in `key.csv`, the timing of lost fits and the pilot policy kinds
  are present.
- **m5.** The package maps the known learner's columns by `classes_`
  (`learners/_fitting.py:821-827`), so declared classes keep the law's probabilities. A class
  missing from a fold is never reached with the learner. At three levels the fold refuses first
  (`sequential.py:1456`, which loses the fit for both mechanisms). At two levels a single-class
  fold is predicted as its constant before the learner is called. The docstring note that the
  first review asked for, that such folds take the empirical constant, is still missing (n-a
  below).
- **m6.** S-l3 records `msm_<link>` at 5 terms on the end designs, the continuous ones included,
  and at 6 on the curves. That equals `estimator.py:6390-6393`, and probes on
  `k2_lc_censored_end` J6 and `k1_lc_none_end` J4 read `msm_<link>` on every configuration.
- **Item 6, continuous S-l3.** The working model is identified: three shifts give full rank in
  $(1, \delta, \delta^2)$, and $W_1$ and $W_1\delta$ are independent. `_continuous_grid`
  matches the law: the shifted natural dose, $L_2$ on the shifted $s_1$, no censoring under the
  regimen, and the latent at mean zero. An independent Monte Carlo check drew counterfactuals at
  6,000 clusters × 40 rows per shift and fitted the identity and logit GLM with cluster-robust
  SEs. It reproduces `coefficient_truths` on both continuous designs with |z| ≤ 2.13. The level
  truths agree within 0.003.

### Blocker

#### R1. `compose` refuses when the two levels carry different statuses, and the whole fit is lost

`compose` builds a composed contrast with `result.contrast(...)`, which runs
`inference_status` (`inference/results.py:216-222`). That function refuses a selection whose
fit-level statuses differ. After the restamp, one level can read
`no_cluster_variance_plugin` when its own follow arms span fewer than 3 clusters, while the
other reads `few_cluster_plugin`. Then `compose` raises `ValueError`, and `fit_rows` has no
handler. `key_rows` records **a lost fit for every cell of every regimen and kind** of that
configuration on that draw.

The package does not refuse here. `_estimates` (`estimator.py:5636-5710`) builds each contrast
from the levels' fit-level statuses (`_parameter_status(inference, read)`), not from their
restamped statuses, and then restamps the contrast with its own arms. On the failing draws, a
`reference="always"` fit reports every one of these contrasts. Some come back as
`no_cluster_variance_plugin` (withheld) and the rest as `few_cluster_plugin` with finite df.

Measured with `/tmp/rr/mixed.py` and `/tmp/rr/lost.py`, `unequal40`:

| design, J, configuration | whole fits lost to R1 |
| --- | --- |
| `k3_l2_censored_survival`, 6, in-sample known | 2/15 |
| `k3_l2_censored_survival`, 6, in-sample estimated | 2/15 |
| `k3_l3_censored_survival`, 4, cross-fitted estimated | 2/12 |
| `k3_l3_censored_competing` 4 CF known; `k3_l3_censored_survival` 10 CF estimated; `k2_l3_censored_end` 4 CF known; `k3_l2_censored_competing` 6 CF estimated | 0 |

Draws to reproduce: `k3_l2_censored_survival`, J6, `unequal40`, in-sample known,
`draw_seed(name, "unequal40", 6, r, "probe", 4242)` with r = 9 and 10. On r = 9 the levels are
`first @ t=3` (no cluster variance) and `always @ t=3`. On r = 10 they are `rule @ t=3` and
`always @ t=3` (no cluster variance).

This loss is like B3's, and it does the same damage. It raises the lost share of every kind on
the deep curve designs at the small counts, including `contrast_always_never` and the levels,
because one composed contrast cannot be built. Test 14 and the B3 test only use draws on which
the statuses agree.

**Fix.** Build the composed contrast as `_estimates` does. Give both level estimates the fit's
status for the composition, for example with `dataclasses.replace(level, inference=<the fit-level
status the package reads>)`, keeping any parameter status of `PARAMETER_STATUSES`. Then compose,
and restamp with the contrast's own reference, as `compose` already does. The alternative is to
call the package's contrast builder directly. Extend test 14 with one of the draws above, and
compare psi, SE, df and trigger with the `reference="always"` fit. That test is the witness: it
fails on today's code. If the owner prefers a stopgap, `fit_rows` should at least catch the
refusal for each composed estimate and record a lost draw of that one cell. That still
mis-scores the cell, since the package reports it, so it is not acceptable for the pilot.

### Major

#### R2. S-l3 loses most curve-design fits to a package refusal that is not declared

`msm=` refuses the whole fit with a `CapabilityError` when every follower of a regimen holds one
outcome value at a node: "every follower of regimen(s) [...] holds one outcome value, 0 or 1, at
time t ... Fit without msm=" (`longitudinal/msm.py:692`). On a curve design with
$K = 3$, few rows reach node 3 still following `middle`, `never` or `rule`, and those rows often
have no event of a cause. Measured with `/tmp/rr/msmlost.py`, in-sample known identity on the
S-l3 seed, `probe` stream, `unequal40`:

| design, J | lost to this refusal |
| --- | --- |
| `k3_l3_none_competing`, 10 | 20/20 |
| `k3_l2_censored_survival`, 6 | 13/20 (and 1 unfollowed) |
| `k3_l2_censored_survival`, 10 | 9/20 |
| `k2_l2_none_survival`, 6 | 6/20 |
| `k3_l2_censored_end`, 6 | 1/20 |

A rough count for `k3_l3_*_competing` at 39 clusters gives about 20 `middle` followers still at
risk at node 3, each with a cause-specific event probability near 0.1. The fit then refuses on
roughly 10% of draws, far above the failure bound of 0.01.

This does not make the pilot's numbers wrong. The refusal is the package's real behaviour, the
5.4 row "a design or kind whose cells lose more than the failure bound at 39" gives entry 40, and
5.5's `below floor (availability)` reading names it. But nothing in 5.3, 5.9 or `diag/` declares
it. It means S-l3's curve keys will mostly read entry 40 by availability, and a large part of
S-l3's 3,200 CPU-h property budget would go to fits that refuse.

**Fix (plan, before the pilot is read).** Add an S-l3 bullet to 5.9 that names the refusal and
its expected effect. The pilot must tabulate S-l3's lost fits by cause, separating this refusal
from unfollowed regimens and other errors, per design and count. Declare now that a design
whose pilot loss at 39 clusters is clearly above the bound has its property run cut to what the
availability reading needs, so the budget is re-estimated from the pilot. Whether to report
`msm=` horizons or regimens that the followers support is a separate estimand, and it is not in
scope.

### Minors and nits

- **R3 (minor), test 14's B1 witness.** `test_each_study_draws_from_its_own_seed` collects `seen`
  for each spec and never asserts on it. The other asserts compare two `law.draw` calls with
  different seeds, and those would pass even if `key_rows` ignored `spec.seed`. Assert that the
  two specs' `t_reference` estimates differ. Better, assert that the key's frame equals
  `law.draw(..., draw_seed(..., spec.seed))`. B1 also asked for a check that the four seeds
  differ from every registered study's seeds, and none was added.
- **R4 (minor), the step pilot's seeds.** `--latent step` does not change the draw seed or the
  cell names, and the failure record does not carry the latent. If the step pilot runs on
  `--stream pilot`, it reuses the scaled pilot's draws, with the same signs and rows, and writes
  the same cell names. A replay from a failure record with the default latent would not
  reproduce the draw. Refuse `latent="step"` on any stream but `step` in `run_shard`, or put the
  latent into `draw_seed`'s labels.
- **R5 (minor), the adverse-rule clause.** Posterior probability ≥ 0.5 on a share above 0.01 is
  the Jeffreys posterior median. With 400 draws that is about 4 or more losses, which is the
  same point-estimate rule that m3 called a coin flip near the bound. It is declared before the
  pilot, which was the main ask. If the owner wants the rule to resist noise, use a one-sided
  level such as 0.8 or 0.9. Otherwise say in 5.9 that the median rule is intended.
- **n-a.** The m5 docstring note is missing. State in `PanelKnownMechanism` that a fold holding a
  single censoring or binary-treatment class takes the package's empirical constant, not the
  law's probability.
- **n-b.** The S-l3 `package_kind` is recomputed from `KIND_RANGES`, so it cannot disagree with
  the declared kind. Read it from the fit instead: `msm_<link>` unless the estimate's
  `floor_reason` is "outside the measured magnitudes".

### Disposition of the first review's findings

| finding | re-review |
| --- | --- |
| B1 | correct; the test is weak (R3) |
| B2 | correct and complete; the removed set is exactly the 36 zero-by-construction estimates |
| B3 | correct; `compose` is only reached with base `always`; the regex is not too broad |
| B4 | correct for binary and three-level nodes; parametric; clone-safe |
| M1 | correct; `draw_follow` equals the package on six designs; the ratio is as 1.2 item 3 |
| m1, m2 | tests present |
| m3 | declared; it is a median rule (R5) |
| m4 | present; stream not enforced (R4) |
| m5 | correct; docstring note missing (n-a) |
| m6 | correct; recomputed rather than read (n-b) |
| m7 | 5.9 present; add R2 |
| n3 | continuous S-l3 truths verified independently |
| new | **R1 blocker**, R2 major |

### Remediation of the re-review (row thread, cleverly-tmle `claude/x54-l23-code` at `109b7231`)

| finding | disposition |
| --- | --- |
| R1 mixed-status composition | Fixed: `compose` calls the package's own `_estimates` again on the fit's recorded arguments with `always` as the reference. New test on the two witness draws (r = 9, 10) checks status, psi, trigger, SE and df against the `reference="always"` fit; the probe now reads 15/15 and 12/12 fits ok. Plan 5.9. |
| R2 S-l3 curve availability | Declared in plan 5.9: shipped behaviour, floors go to 40 by availability; the pilot tabulates lost fits; the looks stop a configuration once availability is decided red. |
| R3 seed test | Fixed: the runner's S-l3 estimates equal a direct fit of the S-l3-seeded draw and differ from the S-l2-seeded one; no other study module declares any of the four seeds. |
| R4 step latent stream | Fixed: `run_shard` refuses a step latent off the `step` stream and the `step` stream on the scaled latent (test). |
| R5 adverse removal level | Plan 5.9: posterior probability at least 0.9. |
| n-a | Docstring added to `PanelKnownMechanism`. |
| n-b | S-l3 reads the package kind from the coefficient's floor reason. |

The re-review said the pilot may run once R1 is fixed with its test, without a further re-review.

## Review 3: the weight bound of the estimated mechanism (2026-12-22, Opus medium)

Question: known at 1e-8 and estimated at `"auto"`, as S-l1, in place of 1e-8 in both. Evidence: the
first 55 pilot keys, 20 draws a design at 39 clusters under both bounds, and the reviewer's own
probes. **Verdict: switch now, with changes.**

| finding | disposition |
| --- | --- |
| 1 (blocking) a restart in place would mix bounds | Fixed (`79506eda`): `key.csv` records the bound, a shard and the pilot reading refuse a key at another bound or with none, and the relaunch uses new directories. |
| 2 the 1e-8 reading measures separation (SE ratios 24 to 4,127 against at most 1.31 known), and corrupts clause-1 licensing | The reason for the change; plan 5.9. |
| 3 `"auto"` withholds on the deep three-level designs | Declared in plan 5.9. `"auto"` in both would truncate a correct mechanism; a smaller fixed bound is nobody's default and would be picked after seeing data. |
| 4 S-l3 needs no other bound, but has no truncation status | Plan 5.9; the docs must say it. |
| 5 known fits stay valid; rerun every estimated fit | Whole keys rerun, since a key's files hold both mechanisms; the known cells are a repeat check. |
| 6 plan text | Rev 7.4. |
| 7 S-l3 bound untested | Tests for both studies' declared bounds and for the refusal. |

## Review 4 (2026-12-22, fresh Opus context): plan rev 7.7, deferred cells and the pilot reading

No blocker, four majors. Confirmed: no cell feeds two keys; floors, transfer floors and the study
error are unchanged; the price is reproduced. All findings are adopted in rev 7.8.

| finding | remedy (rev 7.8) |
| --- | --- |
| M1 "red" undefined: an unlicensed clause-1 fail publishes as not passed but moves no floor; reds removed by a defect repair not covered | red is what `kind_floor` counts; every undecided cell needs a standing red after reruns and repairs |
| M2 the driver cannot resume one configuration after its key is done; `gated=False` would drop the regimen | a `deferred` flag in the gates table and digest; resolution runs from replicate 0 in its own directory |
| M3 the record would publish undecided cells as red, refuse them, or read a blank as a pass | their own table, passed to the floor code, which refuses an unresolved cell |
| M4 what a step licence does was not stated | 5.2 "Step cells in the property run"; also a new stream, since the step pilot's draws select the cells |
| minors: page text, loose 0.03, S-l3 price | page text and S-l3 stated; the 0.0125 threshold is gone |
| cheaper: defer the clear-red count too, thresholds at the gate values with posterior 0.95 | adopted: 2,195 CPU-h against 2,421 |
