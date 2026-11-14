# Design review: `hazard-multinode` (X70 part (a))

Reviewed 2026-11-13 against local branch `x70-part-a` in `/home/user/x70-a`: study commits c52f507,
b52eb5f and 03e4c50 on top of 5f02095. I read plan X70 (section 4.3, section 5's part (a) row, and
rev 2.7), the implementer notes, `method-benchmarking.md` and `testing-strategy.md`. Precedent is
`design-review-c.md` and `design-review-d.md`. I changed no study code. The design test passes on
the branch's sources (`PYTHONPATH=/home/user/x70-a/src`): 32 passed, 14 skipped because no pilot
is committed, in 28 s. I ran only cheap smokes and exact-law sums. Their scripts are in
`/tmp/claude-0/-home-user/b976697b-405d-51bb-8295-65273d3dc964/scratchpad/`
(`held.py`, `held2.py`, `heldfit.py`, `kurt.py`, `five_alt*.py`, `five_node.py`, `onestep.py`).

## Verdict

**Fix then run pilots.** Finding 1 is blocking. As declared, the calibration pilot of `five` will
almost certainly record refusals, which fails the design test. The declared run will almost
certainly stop on a fatal `CapabilityError` or `AssertionError`. The fix is small, so I do not
call for a redesign. Findings 2 to 4 must be settled before the pilots run, because they change
what the pilot records and which fits it runs. Findings 5 to 9 must be settled before the
declaration commit.

## Answers to the brief

**Deviation 1: regimen fits with `targeting="iterative"`.** Acceptable as the main design, but
the claim has to follow it (finding 2). The iterative per-horizon walk is the shipped default, so
the gated regimen cells validate what most users run. The one-step multi-node walk is shipped
too. The longitudinal reference says "on both algorithms" (`longitudinal-tmle.md:1429`), and the
user-facing table there recommends `one_step` for a monotone curve (line 21). In this study the
one-step walk appears only in the MSM cell. That cell covers static paths and coefficient
scores. It does not cover a regimen with enumerated policy slots, or per-regimen curves. The
slowness is a real finding, and the page explains it wrongly. On one draw of `base` at n = 2,000
(`onestep.py`), `one_step` took 0.6 s over {always, never}, 33.5 s over {policy, stay} and 96 s
over {always, never, policy}. The policy causes the slow walk, not the rule's collinearity with
always and never. Record it as a fix-row candidate, and add a small reporting cell or narrow the
claim.

**Deviation 2: the separate five-node law.** Positivity is good: the smallest cumulative
probability is 0.0182, and the design test recomputes it. The held-cell guard is read by code,
but only as a per-fit expectation at n = 2,000 (`test_the_prefix_cells_stay_populated`,
`held < 0.005`). The study runs about 14,000 `five` fits, so 0.002 per fit is about 28 expected
held fits. A held fit stops the run (finding 1). The law is near-balanced: treatment is 0.47 to
0.55, with W2 and A_{k-1} coefficients of 0 and 0.2. The wrong hazard learner is therefore almost
unbiased on it, with plug-in gaps of +0.54 SE for the contrast and -0.08 SE for the policy. The
`five` robustness cells cannot detect a broken weighted walk over the 32 paths (finding 3).

**Deviation 3: `g_bounds=1e-3`.** Fine, and checked: the smallest cumulative probability is
0.0196 on `base` and 0.0182 on `five`, at least ten times the bound. The comment at
`canonical_hazard_multinode.py:77` says "0.011 on five", which contradicts the test and the page
(nit 10). The pilot does not record whether the shipped default of 0.01 would have clipped
(finding 8).

**SparseInfluenceWarning and n = 2,000.** The arms that the calibration gate reads are not
fragile. I computed the exact-law kurtosis and skewness of each efficient influence function
(`kurt.py`). The Kish size n/κ at n = 2,000 is 74 for the `base` contrast and 49 for the `five`
contrast. It is above 130 for the rule, the policy and stay. The Edgeworth-predicted coverage
loss is at most 0.001 for every calibration arm. The fragile estimands are inside the joint band
and the primary rows: always@3 on `base` (Kish 22.6, skew 6.1) and never@5 on `five` (Kish 16.5,
skew -7.2, loss about 0.006). The `simultaneous_coverage` cell is gated at [0.92, 0.98], but the
pilot never measures it, and no red-cell reading covers it (finding 4). n = 2,000 can stay.

**The rest, in brief.**
- *Truths and bounds.* Independent and adequately cross-checked. The enumerated risk matches
  inverse weighting over the support to 1e-10. Exact-sample fits match every truth to 1e-7. The
  iterated-mean EIF matches the fit's reported curve row by row to 1e-5, and the bounds match it
  to rel 1e-6, including the MSM coefficients.
- *DR configurations.* Every positive limit equals the truth on the exact sample. The
  `both_wrong` gap is +3.07 SE, and the control is discriminated at 1.0 and 1.5 spreads at 1,200
  replicates.
- *Necessity.* The plug-in gap is +3.54 SE. The plug-in matches the limit on the exact sample,
  and the untargeted control is discriminated.
- *Ladder, power and seeds.* The ladder (800 replicates at 1,000, 2,000 and 8,000 rows) follows
  the sibling studies. The power cell is trivial (z about 6.8) but harmless. Seed streams are
  distinct, and the test checks the first 50 replicates of every stream, the pilot streams and
  the other X70 studies.
- *Sizing.* The calibration count is 4,000, by the arm-pooled rule at a pilot of 8,000 with a
  ratio of one, and the test that reads the pilot replaces it. The wrong-learner rule of rev 2.7
  is implemented exactly (`_needed`): max(1,200, the smallest multiple of 400 that passes at
  |bias| + 1 SE), and an assert stops the declaration above 4,000. On `base` it pools
  `fits_differ_mechanism_correct`, as rev 2.7 did for hazard-mtp.
- *Skips.* Every pilot-reading test skips until the pilot is committed, and the
  calibration-at-a-ratio-of-one test skips once it is. That is right.
- *Allow-lists and clause bindings.* `UNCOMMITTED_MODULES` and `SYNTHETIC_MODULES` are
  extended, with 19 binding rows plus one reason row for the n = 1,000 coverage clause, the
  pattern of hazard-mtp and hazard-msm.
- *Cost.* My recount from the noted timings gives about 21 core-hours for the study (calibration
  8, primary 4.8, DR 4.2, ladder 1.6, fits-differ 1.5, the rest 0.8) and about 16 for the
  calibration pilot. This matches the notes, and holds unless finding 1 is fixed by raising n on
  `five`.

## Findings

### 1. Blocking: held cells are expected in every large `five` fit set and in the `base` n = 1,000 rung, and a held fit stops the run

**Evidence.** On a `five` draw with a held cell (n = 250, `heldfit.py`, six of six seeds), the
policy's estimate has status `constant_node_plugin`. What happens next depends on the code path:

- `estimate.ci` raises `CapabilityError`. That breaks the primary rows
  (`canonical_hazard_multinode.py:498`) and the pilot (`hazard_multinode_pilot.py:118`).
- The calibration fit with `simultaneous=True` raises `AssertionError` in `joint_coverage_rows`
  ("the five_curve band covers ...").
- `cleverly.validation._failures.FATAL` lists both classes, so the harness stops the run instead
  of recording a lost replicate.
- The pilot catches every exception as a `refusal` row (`pilot.py:207`).
  `test_the_calibration_replicates_follow_the_pilot` then asserts that no refusal exists
  (`test:551`).
- The other property paths read `plugin_interval` (`schema.reported_inference`). There, a held
  fit's no-claim interval is silently counted as coverage.

Expected held fits, as the law's own formula gives them, multiplied by each fit set's replicate
count (`held2.py`):

| fit set | n | held per fit | expected held fits |
| --- | --- | --- | --- |
| `calibration_five` pilot | 2,000 | 0.00197 | 15.8 |
| `interval_calibration` `five` | 2,000 | 0.00197 | 7.9 (P ≥ 1: 0.9996) |
| primary, all scenarios | 2,000 | | 5.5 |
| `root_n_and_efficiency` `base` n_1000 | 1,000 | 0.0172 | 13.8, above the bound's allowance of 8 |
| `double_robustness` `five_mechanism_correct` | 2,000 | 0.00197 | 2.4 |
| `calibration_base` pilot | 2,000 | 0.00015 | 1.2 (P ≥ 1: 0.70) |
| `interval_calibration` `base` and `msm` | 2,000 | 0.00015 | 0.6 each |

Over all fit sets the total is 28 in the declared run and 20 in the pilot. "0.002 per fit" is
the right per-fit number, but the unit that matters is the study.

**Fix.** Do both of the following:

- (a) Replace the per-fit guard with a study-wide one. Sum the replicate count times the expected
  held count over `FIT_SETS`, the primary scenarios and `PILOTS`, each at its own n, and assert
  the total is below a declared value (say 0.05).
- (b) Make every path handle a non-inferential estimate the same way. In `fit_drawn`,
  `subject_rows` and the pilot, check `estimate.inference` for every estimate read (and every
  joint estimate) before building rows. On a held fit, raise a `RECORDED` exception class, or the
  harness's sanctioned recordable wrapper, so the fit becomes a lost replicate under the 0.01
  bound. The pilot should record held fits in their own column and not as `refusal`. Add a
  red-cell bullet that names the route.

To meet (a), either raise n for the `five` fit label to 4,000 (1.8e-7 held per fit, but about
+12 core-hours), or drop `five` to four nodes (16 paths). The plan's "five-node variant" would
then need a rev note. For the `base` n = 1,000 rung, move the smallest rung to 1,600 (9.8e-4 per
fit, 0.8 expected), or accept recorded losses there. That rung carries no claim, but the rate
slope reads it. Do not rely on (b) alone at the n = 1,000 rung: 13.8 expected losses against an
allowance of 8 reads `bound exceeded`.

### 2. Should-fix: the one-step walk on regimen curves has no cell, the slowness is mis-explained, and the claim does not say so

**Evidence.** Part (a) ships the multi-node path "on both algorithms" (`longitudinal-tmle.md:1429`)
and points users who want a monotone curve to `one_step`. The study covers `one_step` only on the
MSM's static paths. Timings on one `base` draw at n = 2,000: {always, never} 0.6 s,
{policy, stay} 33.5 s, {always, never, policy} 96 s, and the notes' {always, never, rule, policy}
10,776 steps and 158 s. The page says the rule "follows only the paths of `always` and `never`,
so its targets lie close to theirs" (`hazard-multinode.md:91`). The data point to the enumerated
policy instead. The Limitations row states, without evidence, that "the one-step walk reaches
the same targets" (`:163`).

**Fix.**
- Record the slowness as a fix-row candidate on the roadmap: the one-step multi-node walk takes
  30 to 160 s a fit when a known policy is present, against 0.6 s with static arms alone.
  Include the step counts.
- Correct the page's explanation, and drop "reaches the same targets" unless a cell shows it.
- Add a small `reporting` cell: about 200 draws of `base` with `one_step` over
  {always, never, policy}. Record each estimate's SE ratio, its coverage, the paired difference
  against the iterative fit on the same draw, and convergence. That is about 5.5 core-hours. A
  cheaper option is {always, never, stay}, which is fast, but it leaves out the policy slots.
- If the owner declines the cell, the grid row and the page must scope the regimen claim to
  `targeting="iterative"`, and the support row must not list `one_step` for regimen curves on a
  multi-node design.

### 3. Should-fix: the `five` robustness cells, and `base_rule`, cannot detect a broken weighted walk

**Evidence.** These are the wrong learner's exact plug-in gaps (`WRONG_GAPS`):

| arm | gap in efficiency SEs |
| --- | --- |
| `five_contrast` | +0.54 |
| `five_policy` | -0.08 |
| `base_rule` | +0.46 |
| `base_stay` | -0.96 |
| `base_policy` | -1.01 |

At a margin of 0.25 SD, `five_policy__mechanism_correct` passes whether or not the targeting
works, and `five_contrast` is borderline. `ROUTE_DR_LABELS` says these cells read "the weighted
walk ... over 32 policy paths" (`canonical_hazard_multinode.py`, ARMS comment). CLAUDE.md asks
for a nonzero witness where a component can vanish. I tried stronger treatment confounding and
stronger hazard dependence on W2 (`five_alt.py`, `five_alt2.py`). The contrast gap reached about
1.1 at best, held cells rose and positivity fell to 0.004. The policy gap stayed below 0.3. A
node-only hazard learner gives +1.57 on the contrast and +0.16 on the policy (`five_node.py`).

**Fix.** Declare these cells as consistency checks with low discriminating power. Remove the
"32-path walk" wording from the cell rationale and the page, and state each cell's exact gap. The
32-path weighting then rests on the exact-law witnesses of `tests/unit/test_hazard_multinode.py`,
so cite them there. If a study-level witness is wanted, add a `five` `mechanism_correct`
contrast cell with a node-only hazard learner (gap +1.57). Its plug-in contrast is zero in every
sample, which the plan allows for a positive DR arm (`msm_dose_W1` already does this). That
witness covers the contrast only, and the policy still has none.

### 4. Should-fix: the gated joint band is not piloted and has no red-cell reading

**Evidence.**
- `simultaneous_coverage` gates `base_curve` and `five_curve` at [0.92, 0.98]. Each band holds
  25 to 27 estimates, among them always@3 on `base` (Kish 22.6, skew 6.1) and never@5 on `five`
  (Kish 16.5, skew -7.2).
- The calibration pilot fits with `simultaneous=False` (`pilot.py:206`), so it never sees the
  band.
- `regenerate.py` gives readings for primary, calibration, DR, necessity, the ladder, the
  derived controls and fits-differ. It gives none for `simultaneous_coverage` or `power`.

**Fix.** Fit the `calibration_base` and `calibration_five` pilots with `simultaneous=True`, as the
declared fits do, and record per draw whether the band covers jointly and pointwise. The design
test should then read the pilot's joint coverage and require that its 99% interval meets the
band. Add red-cell bullets for `simultaneous_coverage` (read like calibration) and for `power`.

### 5. Should-fix: the fits-differ rationale is false for this setup

**Evidence.** The text says both fits are efficient and differ by o_P(n^-1/2)
(`properties.py:62`, `:348`, `hazard-multinode.md:151`, `regenerate.py`). The iterated-mean
regression is an additive quasi-binomial fit on [W1, W2] plus arms. For k < T,
Q_k = λ_k + (1 - λ_k) V_{k+1} is not logit-additive in W1 and in a four-level W2, so the
regression is misspecified. With the correct mechanism the iterated-mean fit is consistent but
not efficient. The paired-difference SD will not vanish, and the reading cannot be interpreted
as stated. The family carries no verdict, so this changes no gate.

**Fix.** Either give the iterated-mean fit a regression that is correct here (saturated in
W1 × W2 × the conditioned arms, at most 64 cells at n = 2,000), or rewrite the claim: both fits
are consistent, only the hazard fit is correctly specified, and the ratio measures the
iterated-mean fit's loss under a misspecified regression.

### 6. Should-fix: the Limitations table omits settings the claim says carry over

**Evidence.** The longitudinal reference says competing causes, weights, clusters, cross-fitting,
`node_bounds`, `stopping` and so on "act on the walk as on a held design" (`:1449`). The study
fits one cause, no weights, no clusters, `n_folds=1`, a binary treatment and default stopping.
The Limitations table lists only the binary treatment, finite covariates, held cells, one-step
and no comparator.

**Fix.** Add rows for one cause (the competing-risk path rests on unit tests),
`n_folds=1` with no cross-fitting, no weights or clusters, and a treatment with more than two
levels. `method-benchmarking.md` asks every evidence row to say what it does not cover.

### 7. Should-fix: the convergence and timing claims rest on one draw per configuration

**Evidence.** The cost and the "few iterations" claim come from single timings, all at the
correct learners. The `mechanism_correct` and `both_wrong` fits use `LastArmLogistic` and prior
mechanisms with the iterative walk, and were not timed. A cell with more than 1% non-converged
fits is a defect suspect that blocks the PR.

**Fix.** Before the declaration commit, record from the wrong-learner pilot rows (they already
carry `converged` and `final_score`) the non-converged share and the mean `n_iter` per fit label.
Run a `both_wrong` smoke of about 20 draws on `base`. Restate the cost from those readings.

### 8. Should-fix (small): record whether the shipped default bound would have clipped

`g_bounds=1e-3` is justified. The evidence then covers a non-default setting while the default
sits within a factor of two of the true minimum. Add a pilot column with each fit's smallest
estimated cumulative probability, and state on the page the share of draws in which 0.01 would
have clipped.

### 9. Nit: duplicate fits on separate streams

The `targeting_necessity` fit set repeats the `base` `mechanism_correct` DR fits on its own
stream. `power` and `n_2000` repeat the `both_correct` calibration configuration. Reading the
existing fits would save about 1.2 core-hours. Keep the separate streams if that is the house
pattern, as in hazard-mtp, but say so in the module docstring.

### 10. Nit: inconsistent smallest-probability comment

`canonical_hazard_multinode.py:77` says 0.011 on `five`. The design test (0.0182), the law
docstring (0.018) and the page say 0.018.

## Order

1. Fix finding 1, with its design test, and findings 2 to 4, before any pilot. Finding 4 changes
   the calibration pilot's fit, finding 1 changes what the pilot records, and finding 2 may add a
   pilot or reporting label.
2. Then run the pilots one label at a time, and fix findings 5 to 8 and the nits before the
   declaration commit.

## Re-review (8b05c2e)

Reviewed 2026-11-13 against `x70-part-a` 8b05c2e and the implementer notes. On the branch's
sources the design test passes: 33 passed, 22 skipped because no pilot label is committed, in
21 s. I re-ran the held-cell smoke (`held3.py` in the scratchpad). On draws of 120 to 150 rows of
`four` and `base`, every calibration key raised `HeldCellError`, which `recordable()` accepts,
before any row was built. This holds with `simultaneous=True`, so the joint-band `AssertionError`
is gone.

**Verdict: run pilots.** Every finding is fixed or answered. The three items below are small:
R1 should be fixed before the pilot readings are used to set counts, and R2 and R3 can go into
the declaration commit.

| finding | status |
| --- | --- |
| 1 held cells | Fixed. `refuse_held_cells` runs inside `fit_recorded` on every path (primary, property, pilot). It checks every reported estimate for status `influence_curve` and raises `HeldCellError(DataError)`. The pilot writes `held=1`, and `_kept` drops held draws and bounds them at floor(0.01 R). `five` is now `four` (held per fit < 1e-8 at n = 2,000). The ladder's low rung is 1,600 (9.8e-4 per fit). `TestTheHeldCells` sums the expected held fits over every fit set, primary scenario and pilot label at its own n: 6.65 in total, all on `base`, with a union of allowance tails of 0.003. The five-to-four change departs from the plan's "five-node variant" and needs a plan rev note |
| 2 one-step | Fixed. A reported `one_step_walk` family on `onestep` ({always, never, policy}, 200 draws, paired with the per-horizon fit of the same draw). The slowness explanation is corrected (the policy, not the rule), the Limitations row is rewritten, and the notes raise a fix-row candidate. When the study is registered, the grid and support rows must scope the gated regimen claim to `targeting="iterative"` |
| 3 weak DR cells | Fixed. The low-gap cells are relabelled consistency checks in the code, the page and the red-cell readings. A gated `four_contrast__node_hazard` witness (+2.20 SE) is sized by rev 2.7's rule from `wrong_learner_node` |
| 4 joint band | Fixed in structure: the calibration pilots fit with `simultaneous=True` and record `joint_band` and `joint_pointwise`, and readings for `simultaneous_coverage` and `power` are added. The pilot test is weak (R1) |
| 5 fits-differ | Fixed: saturated cell-mean regressions, and the claim now reads "asymptotically efficient", with sparse cells named |
| 6 limitations | Fixed: rows for one cause, one fold, no weights or clusters, more than two levels, and the single node-only witness |
| 7 convergence | Fixed: pilot rows carry `converged`, `n_iter` and `seconds`, the `both_wrong_base` smoke is added, and `test_the_wrong_learner_fits_converge` gates every wrong-learner label at 1% |
| 8 default bound | Fixed: `smallest_cumulative` column and `test_the_default_bound_reading` |
| 9, 10 | Fixed. Necessity reads the `base` `mechanism_correct` fits, at their count, which is at least the contrast's need. Power reads the calibration fits. The bound comment is corrected |

### (i) Can dropping held draws bias calibration?

Not materially, and the drop is bounded and reported.

- **Bias bound.** Let A be the event that a draw holds a cell, so P(A) ≈ 1.5e-4 per `base` fit at
  n = 2,000 and < 1e-8 on `four`. For any statistic Z, |E[Z | not A] − E[Z]| =
  P(A) |E[Z | A] − E[Z]| / (1 − P(A)). By Cauchy–Schwarz this is at most
  sqrt(P(A)/(1 − P(A))) · sd(Z), about 0.012 SD on `base`. The margin is 0.25 SD. For a 0/1
  statistic such as `covered`, the shift is at most P(A), about 1.5e-4, against a coverage band
  of [0.92, 0.98].
- **The accounting covers what remains.** The harness's failure accounting judges each realised
  loss at the worst case of each clause (support fills for coverage, range fills for the bias
  and the SE ratio). A conditional bias of this size could not turn a cell green.
- **Bounded.** Every cell is capped at floor(0.01 R) losses. The design test sets each fit set's
  expected count against that cap.
- **Reported.** Each loss is written to `failures.csv` or `property-failures.csv` with its
  `HeldCellError` message, and stamped in `failed_replicates`. The red-cell readings name the
  route and require the held count beside any cell past its bound.

Nit: `PROPERTY_WITNESS` is the shared sample witness. A held-cell witness, such as the smallest
at-risk or event count over the prefix cells of the draw, would make each loss's
informativeness explicit. Optional.

### (ii) The 20-draw `both_wrong_base` smoke with an allowance of 0

The risk is real but small. With 20 draws at 1.5e-4 per fit, P(a held draw) is 0.003. If one
occurs, `_kept` fails the assert, and `test_the_wrong_learner_fits_converge` stops the
declaration on a draw that says nothing about convergence. A held cell depends on the draw, not
on the configuration being smoked.

**R2 (nit, recommended).** In `_kept`, give labels under 100 draws an allowance of
max(1, floor(0.01 R)). A simpler option drops held draws on a smoke label without an assert and
prints their count. Keep the strict allowance on the labels that size cells. The union bound in
`TestTheHeldCells` then falls to about 1e-4, and nothing a sizing rule reads changes.

### (iii) Is the pilot ready for a runner?

Yes.

- **Labels (11).** Run with `python -m tests.studies.hazard_multinode_pilot --jobs N --labels
  <label>`, one label per run, and commit `tests/canonical/hazard_multinode/pilot.csv.gz` after
  each.
  - `calibration_base`, `calibration_four`, `calibration_msm`: 8,000 draws each, about 9.8 core-h
    together.
  - `wrong_learner_base`, `wrong_learner_four`, `wrong_learner_msm` and `wrong_learner_node`: 800
    draws each.
  - `both_wrong_base`: 20 draws.
  - `fits_differ_base`, `fits_differ_four` and `fits_differ_mechanism_correct`: 200 draws each.

  The total is about 11.8 core-h. A label rerun replaces its own rows. A capped smoke (`--draws`)
  must write to `--output`. The runner commits only the CSV and records each label's wall time.
- **What the row thread sets afterwards** (not the runner), each from the design test reading
  that stops skipping:
  - `CALIBRATION_REPLICATES`, from `replicates_from_pilot` at the kept draws.
  - `PRIMARY_REPLICATES`, from `primary_replicates`.
  - `MECHANISM_REPLICATES` for `base`, `four` and `msm`, and `NODE_REPLICATES`, by rev 2.7's rule.
    The necessity count follows `base`. A need above 4,000 stops the declaration.
- **Page values the row thread fills in:** the joint-band and pointwise coverage, the
  default-bound shares, the fits-differ ratios and decreasing share, and each label's
  convergence, `n_iter` and seconds. After that, the declaration commit, in which the design
  test skips nothing, and then the run.
- **R3 (nit).** `test_the_calibration_replicates_at_a_calibrated_pilot` skips as soon as any one
  calibration label is committed. Until all three are committed, nothing checks the calibration
  count. That is harmless while counts are set only after all three, but say so in the runner
  brief.

### R1: the joint-band pilot test does not size the gated cell (should-fix before setting counts)

`test_the_joint_band_pilot_meets_the_band` only asks that the pilot's 99% interval overlap
[0.92, 0.98]. Suppose the pilot reads joint coverage 0.915 over 8,000 draws. Its interval
[0.907, 0.923] overlaps the band, so the test passes. The declared cell at 4,000 replicates
would then fail with probability above 0.9, and the red-cell reading calls that a defect
suspect. The exact-law moments make this a plausible reading, because always@3 has Kish 22.6.

Use the calibration rule's own shape instead. At the pilot's p̂ minus one SE (and plus one SE for
the upper edge), compute the probability that the 99% Clopper–Pearson interval at
`CALIBRATION_REPLICATES` lies inside [0.92, 0.98], and require at least 0.90. Fix this rule
before the pilot is read, and state it in the runner brief. If the rule fails, the declaration
stops for a diagnosis; the band is not widened.
