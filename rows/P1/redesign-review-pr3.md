# P1 PR 3: review of the redesign after the declared run (plan rev 3, R3.1 to R3.6)

Reviewed: `plan-pr3.md` sections 5, 6, Revision 2, Implementation correction, and R3.1 to R3.6;
`pilot-diagnosis-pr3.md`; `impl-review-pr3.md`; worktree `/home/user/p1-pr3` at `c566a4c2`
(read only); `docs/development/method-benchmarking.md` (Red cells); the precedent
`ctmle_oat_per_arm_strata_missing_properties.py:70-90` and its study page
`docs/technical-reference/method-evidence/outcome-adaptive-per-arm-c-tmle-strata-missing.md`
("The re-declared ladder"). My scripts are `rv_a.py` and `rv_c.py` in
`/tmp/claude-0/-home-user/f9635f3d-2d15-5643-88e8-7d8ff09fe129/scratchpad/pr3diag/`. The checks
used 6 fits and arithmetic on the committed rows.

## Verdict: APPROVE WITH CHANGES

The redesign is scientifically honest in substance. No margin, band, rule, law, offset or n
changes. Both redesigned cells draw fresh streams. The two red rows are kept on the record, and
the changes in R sizing go in the conservative direction. The arithmetic checks out.

What it lacks is process. It does not answer the clause of `method-benchmarking.md` that names
"adding replications to cross a bound" and "dropping or relabelling a cell" as gaming. It also
says "no new route is added", which is not accurate. And it declares nothing about what happens
if the second run fails. Fix S1 to S3 before code. S4 to S8 can go into the implementation.

## Answers to the four questions

**(a) Is planning `dr_glm` at r = 1.12 circular?** No. Keep 1.12, but change its label.

- The quantity the cell measures is the finite-n SE ratio at n = 4,000, not the n = 200,000
  limit. Every 4k reading lies below the limit of 1.143:
  - the run: 1.108, 99% interval 1.066 to 1.151;
  - the fresh probe: 1.162 from SD and SE, and 1.133 from the per-fit projection residual.

  Planning from the limit alone would plan at a value the cell is not expected to reach.
- Adding the failed run's 1.108 to the pool lowers r, and a lower r raises R. That is the
  conservative direction.
  - Under rule C the chance of a false pass at a true ratio of 1.07 or less is at most 0.5% per
    attempt, whatever R is.
  - A larger R adds power only when the claim is true.
  - The draws are fresh, so the failed rows never enter the second verdict.
- Planning from independent sources only would give R = 4,400 at 1.143 and R = 2,800 at the
  probe's 1.162 (`rv_a.py`).
  - R = 8,800 would then clear the "> 0.999 at the planning ratio" rule easily.
  - It would break the "smallest multiple of 400" assertion (< 0.999 at 8,400) that R3.6 adds.
  - It would also give a cell with a predictive pass probability of about 0.8 if the true 4k
    ratio is near 1.10.

  Independent-only planning is less informed and less safe.
- Change: call 1.12 a pooled finite-n pilot reading, not a prediction. The derived prediction is
  the declared-guard limit, 1.143. Fix the wording "the lower of the two": 1.12 lies below both
  1.143 and 1.123.

R = 8,800 at r = 1.12 is the smallest multiple of 400 that passes, given the plan's spread
constant: (0.732 x 1.12 x 5.666 / 0.05)^2 = 8,631. Pass probabilities at 8,800:

| true r | 1.100 | 1.108 | 1.110 | 1.120 | 1.130 |
| --- | --- | --- | --- | --- | --- |
| pass probability | 0.821 | 0.966 | 0.979 | 0.9992 | about 1 |

At 8,400 and r = 1.12 the probability is 0.9987. Coverage is 2 Phi(1.959964 x 1.12) - 1 = 0.9718.
The pooled SD is 0.013499, which gives a ratio of 1.1231. The constant itself is 0.7322 from the
run's interval. That constant sits on an edge (S5).

**(b) Is replacing the 1k rung with 4k/16k/64k a legitimate redesign?** Yes. It repairs a
control and does not downgrade a claim.

- The ladder exists to show that the projection's first-order bias under a slow mechanism can be
  seen and grows with n. It never claimed anything at n = 1,000 in particular.
- At 1k the intercept rung measured something else: the active equation (10) absorbs about half
  of `R_3`, and a positive finite-sample bias of +0.0022 (no offset) opposes it. The run read
  -0.26 SD and the probe -0.095 SD. No reachable R clears -0.383.
- The new ladder keeps factor-4 spacing and the same factor-16 span for growth, with the same law,
  offset, margin and rule. This matches the precedent, where `n_500` was dropped and the ladder
  moved to 2,000/4,000/8,000.
- Taking the 4k and 16k planning values from the failed run is acceptable. Those cells passed,
  with wide margins: 0.531 against the 0.383 needed. Their only role is sizing, and the miss
  probability is still 8.9e-5 at a pessimistic 0.45.
- Rerunning them on `property_r3` is the right call, and the plan should say why. The precedent
  replayed its unchanged rungs on their first-run streams. Here, replaying would make the verdict
  data the same rows the planning values came from. Fresh streams avoid that.
- The 1k result is still a finding about the estimator, and it has to be published as one (S3).

**(c) Do the unchanged groups reproduce `c566a4c2` exactly?** The seeding supports it, and I
checked it.

- Sample and fold seeds are `stream_seed(STUDY, STREAMS[stream][i], label, replicate)`. That
  depends only on the record's seed (or `resampling_seed`), the stream label, the group label and
  the replicate. It does not depend on the replicate count or on which other groups exist.
- The primary uses `replicate_seed(record, scenario, replicate)`, keyed on the scenario's index
  in `record.scenarios`, which is unchanged.
- Verdict bootstraps key on `(family, cell)`, or `(family, cell, size)` for growth
  (`property_verdicts.py:407, 2334, 2376`). None is shared across groups.
- `rv_c.py` refit replicates 0 and 1 of `dr_known_4k`, `dr_both_4k` and `ctmle_points_4k` at
  `c566a4c2`. All 34 rows match `property-replicates.parquet` bit for bit (estimate and SE).
- Caveat: the venv's numpy is now 2.5.4, while `run.log` and the manifest record 2.5.5. Exact
  reproduction held anyway on these fits, but the check must not treat drift in the library stack
  as a defect (S6).

**(d) What is missing?** These are S1 to S3, plus the plumbing and documentation items S6, S8
and the nits. The precedent sets a higher bar for publication than R3.3 does (S3).

## Findings, ranked

### S1 (should-fix, before code). Answer the gaming clause and declare the route

`method-benchmarking.md` "Red cells" names "adding replications to cross a bound" and "dropping or
relabelling a cell" as gaming. R3.1 raises R from 2,400 to 8,800 on a cell that missed by 0.0039.
R3.2 drops the `n1000` cells. Rev 3 does not cite that section.

R3.6 also says "The red-cell readings are unchanged, and no new route is added". Yet
`regenerate.py` declares "no cell is re-sized, re-drawn or downgraded after the run" and "No
re-run buys a pass". For a `dr_glm` miss it declares "defect suspect", and for a defect suspect
plan 5.5 allows a rerun only after fixing a defect. Rev 3 is a route those readings did not
declare.

**Change.** Add a paragraph to R3 and to the `regenerate.py` docstring that places both changes
under the first row of the table: "a test or design bug that makes the cell measure the wrong
thing".

- The `dr_glm` cell was sized from a harness that modelled the (8)+(9) estimator, not the declared
  (8)+(9)+(10) one. The design showed a pass probability of 0.999 where the truth was about 0.66.
- The 1k rung measured a finite-sample bias of the opposite sign, not the first-order term. This
  matches the precedent's "outside the regime the claim addresses".
- State why this is not the gaming case:
  - the first verdicts stand;
  - the draws are new, and R follows the declared sizing rule at a corrected planning value;
  - no threshold moves;
  - no row of the failed cell enters the new verdict.
- Rewrite the two "no re-size / no re-run" sentences so they say this departure happened once.
- Change the `dr_glm` reading's "diagnosed against ... (1.19 and 1.00)" to 1.12 / 1.00 (the
  declared-guard limit is 1.143).
- Delete "no new route is added".

### S2 (should-fix, before code). Declare the outcome of a second failure, and the honest pass probability

The protocol is credible only if a second red cannot lead to a rev 4 resize.

**Change.** Add red-cell readings for the second run to R3.4 and `regenerate.py`.

- A red `dr_glm__intercept__conservative` or ladder cell publishes red. Its claim is withheld,
  and an owner row goes in `docs/roadmap.md` under `reporting`.
- PR 3 does not resize, redraw or re-ladder that cell again. The study registers without that
  claim, or does not register, whichever the registry rules allow. Say which.
- Publish the predictive pass probability beside the 0.999-at-planning figure. Integrated over
  the planning uncertainty, r ~ N(1.123, sd), it is 0.972 at sd 0.0136 and 0.922 at sd 0.020
  (the run and probe disagree by 1.8 SE). At 13,200 it would be only 0.989 / 0.951, so more R
  buys little. R = 8,800 is a sound choice, but the reader should see that a second red has a
  probability of about 3 to 8%, not 0.1%.
- Note that two attempts at the same claim allow a false-pass rate of at most about 1% at the
  boundary.

### S3 (should-fix). Publish the red rows as tables, not citations

R3.3 keeps the red rows "in git history" and has the notes "cite" them. The precedent's study page
does more. It has a section, "The re-declared ladder", that tables what the dropped rung measured
and the diagnosis findings.

**Change.** Require a section on the study page, "The re-declared cells", with two tables. Branch
history survives merges as merge commits, but history is not publication.

| table | contents |
| --- | --- |
| `dr_glm` intercept | SE ratio 1.1076 (99% interval 1.0661 to 1.1514), coverage 0.9675 (0.957 to 0.976), bias 0.00075, the (8)+(9) limit 1.189 against the declared limit 1.143, and the n = 200,000 guard table |
| `dr_slow_n1000` | -0.26 SD on the intercept and -0.44 on the slope, the probe's -0.095, the +0.0022 bias of the no-offset fit at 1k, and the 2x / 3x offset readings |

State the 1k finding as a limitation of the first-order claim. At n = 1,000 on law P, the slow
mechanism's bias on the intercept is masked by an opposing finite-sample bias.

### S4 (should-fix). The pooled 1.123 rests on a probe nobody can reproduce

`p4.py:8` seeds `default_rng([777, hash(mode) % 1000, i])`. `hash` of a string is salted per
process, which is how the 150-replicate batch was lost. The 1,000-replicate `glm4k` batch that
enters the pooled 1.123 has the same flaw. R3.6 has the design test assert
`PLANNING_RATIO >= pooled - 0.005`, which pins a number no artifact holds.

**Change.**
- Rerun the n = 4,000 `dr_glm` probe on a declared stream, for example `limit_probe` with
  `n = 4,000`, or a `glm4k_probe` stream. That costs about 0.14 CPU-h for 1,000 fits.
- Commit its SD and mean SE to `projection_methods_limit.csv`, and have the test compute the
  pooled value from the artifact and the committed run rows.
- Declare before the rerun that the planning ratio is min(1.12, pooled) rounded down to 0.005,
  and that R follows it.

### S5 (minor). The spread constant sits on the edge of the R rule

0.732 comes from one percentile interval. On the 2,400 committed rows (`rv_a.py`), I get:

- 0.742 from a 10,000-draw bootstrap SD of the ratio;
- 0.738 from the 99% percentile half-width;
- 0.736 from the delta method with the measured kurtosis of 3.17 and SE CV of 0.024.

At 0.74 the pass probability at (1.12, 8,800) is 0.9989, so the smallest multiple that passes
becomes 9,200.

**Change.** Have `RATIO_SPREAD` computed in the test from the committed rows, with a
10,000-draw bootstrap. Declare 0.74, and let R be what the rule gives: 9,200, which costs 0.06
CPU-h more. Or keep 8,800 and state that it reaches 0.9989 at 0.74. Do not pin the test's
"< 0.999 at 8,400" to the third digit of a noisy constant.

### S6 (should-fix, implementation). Make the determinism check a tolerant, coded step

"Any difference stops the run as a defect" will misfire on library drift. The stack has already
moved: numpy 2.5.5 at the run, 2.5.4 now. Exact reproduction held on my 6 fits, but CLAUDE.md
asks tests to tolerate rounding from library versions.

**Change.** Implement the check in code, not as a manual note. It should:

- read the first run with `git show c566a4c2:tests/canonical/projection_methods/<file>`;
- compare `property-replicates.parquet` and `replicates.parquet` for the four unchanged groups and
  the primary;
- also compare their `properties.csv` and `summary.csv` rows: verdict, intervals and SE ratios.

Expect exact equality. Record a relative difference within 1e-9 together with the stack
difference. Stop on anything larger or on any verdict flip. Put the outcome and both stacks in the
manifest notes.

### S7 (minor). The growth floor ignores the uncertainty of the 64k probe's SD

The 64k reading of -1.25 +- 0.16 carries only the bias SE. With 40 fits the SD itself is uncertain
by about 11%. The probe's SD of 0.00394 also lies above the root-n extrapolation of the 16k rung,
0.00688 / 2 = 0.00344.

- I can reproduce the "0.97 at the 99% low end" figure (0.976 at growth 0.204).
- Folding in the SD error lowers that low end toward about -0.7, and growth then sits near the
  0.116 the rule needs.
- At the planning value growth passes either way.

**Change.** Run the declared `ladder_probe` with 100 fits (about 0.25 CPU-h), and compute the
growth low end by the delta method on bias and SD together. Alternatively, standardize by the
extrapolated SD and say so.

### S8 (should-fix, implementation). Stream plumbing

`group.stream` must change only the `property` stream. Smoke, pilot and `pilot_2` keep their own
streams. `generate_property_rows` passes `seed_of=lambda key: sample_seed(*key)` for the failure
accounting, and that path must apply the same mapping, or a lost replicate's recorded seed will be
the wrong one.

**Change.** Route both paths through one function. Extend
`test_each_stream_has_its_own_samples_and_folds_per_group` to assert that, for every group on
`property_r3` and replicates 0 to 9, the sample and fold seeds differ from the `property` seeds
of the same label.

### Nits

- In `tests/studies/projection_methods.py`:
  - the module docstring says the ladder runs at "1,000, 4,000 and 16,000 rows";
  - the `PLANNING_RATIO` comment says "the quadrature's predicted ratios (1.19 ...)";
  - `LADDER_SECONDS` keys on 1,000;
  - `LADDER` sits in `projection_methods_law.py:48`.

  Update all four with the redesign, and point the comments at R3.
- Plan 5.2, 5.3, 5.6 and 6.2 (the "0.4 SD ... at n = 1,000" floor): mark each as superseded by R3,
  as R3.5 does for the SD figures. The floor now reads at 4k.
- The manifest's `configuration` should name both streams and both commits (`32f9d8ac` declared
  the first run; the new declaration commit declares this one). The registry record's
  `property_cells` loses `n1000` and gains `n64000`. Have the design test read the record and not
  only the module.
- R3.4: state that the precedent replayed its unchanged rungs, and give the reason this plan does
  not (see (b)).
- R3.1 "Other clauses": the slope's `valid` sanity band is (0.80, 1.20) by
  `Margins.se_ratio_sanity`. Cite it.

## Checks run

- Sizing and pass-probability grid, predictive pass probability, coverage, pooled SD, and the
  spread constant three ways (`rv_a.py`, arithmetic on the committed rows, no fits).
- Bit-exact refit of 6 replicates in the three unchanged groups against the committed parquet
  (`rv_c.py`).
- Seeding code read: `tests/studies/evidence/seeds.py`, `projection_methods_properties.py`, and
  the verdict seeds in `property_verdicts.py`.
- Not run: any new 64k or 200k fit. The S4 and S7 probes belong in the implementation.

## Re-check (plan rev 3, R3.0 to R3.9)

**Verdict: APPROVE.** Every finding is resolved. Two small items are left for the
implementation, and neither blocks.

I reran `p10.py` against the committed run and the declared-stream probes `glm4k_probe.csv` and
`ladder_probe.csv`. It reproduces every new number in the plan:

- pooled ratio 1.108;
- planning value 1.105;
- R = 17,600 at k = 0.74 (pass probability 0.99904; 0.99881 at 17,200);
- R = 17,600 at k = 0.736 as well;
- coverage 0.970;
- 64k rung -1.401 +- 0.141 on the intercept and -0.898 +- 0.118 on the slope;
- growth 0.766 / 0.367.

The predictive pass probability reads 0.933 at sd 0.0136. The plan's 0.928 at sd 0.014 is the
same figure inside the test's tolerance of 0.01. I checked the slope growth's predictive 0.973
by hand: Phi((0.367 - 0.115) / sqrt(0.118^2 + 0.032^2 + 0.045^2)) = 0.974.

| finding | status | note |
| --- | --- | --- |
| S1 gaming clause, route | resolved | R3.0 places both changes under the design-bug row, lists why each is not gaming, and rewrites the two "no re-size / no re-run" sentences as a one-time departure. The `dr_glm` reading is updated |
| S2 second failure, honest probability | resolved | R3.4 publishes a second red, withholds its claim, adds an owner row, and rules out a rev 4. It declares `publication_policy="reporting"` before the run, which is what the registry needs for a red to publish at all. The predictive probability is 0.93, about 0.90 jointly with the ladder. The unchanged groups cannot hide a red, because the R3.5 check stops the run on any verdict flip |
| S3 tables on the study page | resolved | R3.3 adds "The re-declared cells", with both tables and the limitation at 1k, and quotes them from committed `first_run` rows |
| S4 unreproducible probe | resolved, and the outcome counts | The declared-stream probe read 1.109, not the private 1.162. The rule declared before it ran (min(1.12, pooled) rounded down to 0.005) then gives 1.105, and R doubles to 17,600 (+1.2 CPU-h). Following a rule declared in advance against the plan's own interest is the opposite of rescue. I refit replicate 0 of `glm4k_probe` through the study's `draw_from_seed` and `fit_group`, and it matches the probe row bit for bit, so the probe fits the declared estimator |
| S5 spread constant | resolved | k = 0.74 sits at or above every estimate. R is found by search, and no third digit is pinned |
| S6 determinism check | resolved | It is code (`first_run.py`, listed in the record's modules) with tolerance rules: exact equality expected, 1e-9 noted, anything larger or a verdict flip raises. It has a fixture test and runs through an optional `check_rows` hook that reports into `RUN_NOTES`. `c566a4c2` is reachable from the run's checkout `/home/user/cleverly-tmle` |
| S7 64k probe | resolved | 100 fits on a declared stream, with a delta-method SE on bias and SD together. The probe's SD (0.00329 / 0.00395) now agrees with the root-n extrapolation (0.00344 / 0.00393). The slope's low-end growth (0.062) would fail, and the plan says so. It sizes from the predictive 0.973 instead, which is honest |
| S8 streams | resolved | `_stream_labels` remaps only `property`, and every path (draw, fold, `seed_of`) goes through it. A test covers the seeds of replicates 0 to 9 |
| nits | resolved | R3.7 marks superseded sections. R3.5 covers the manifest's two commits. R3.8 covers the record's cells, `publication_policy` and the module nits |

**Remaining (implementation, non-blocking).**

1. **Red-cell ledger.** A red under `reporting` also needs its owner in
   `tests/studies/evidence/red_cells.py` (`OWNERS`), beside the roadmap row.
   `tests/unit/test_red_cell_ledger.py` requires every red row in a registered study to have an
   owner that the roadmap lists. Name this in R3.4 so a second red is not caught out by the fast
   tier.
2. **Probe regeneration path.** `projection_methods_limit.py` must regenerate the probes through
   the study's own `draw_from_seed` and `fit_group` path, not `p9.py`'s `s.fit` with a patched
   `treatment_learner`. I confirmed the two paths are equal bit for bit for `glm4k_probe`. For
   the 64k probe they are equal by reading only: `treatment_learner` already returns
   `SlowMechanism(group.n)` (`projection_methods.py:426`). The module's test should refit one
   replicate of each probe against the committed rows.
