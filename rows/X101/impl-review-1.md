# X101 PR 1 implementation review 1

**Verdict: fix then merge.** Counts: 0 high, 2 medium, 10 low. Every deviation the implementer
reported is accepted (judgements below).

Reviewed: cleverly-tmle worktree `/home/user/x101-pr1`, branch `x101-pr1`, `git diff
origin/main..HEAD` (one commit, `6864726`, on base `7da99c5`), against `plan.md` rev 2 PR 1 scope
and `plan-review.md`. Nothing in the worktree was edited. Scratch scripts are in
`/tmp/claude-0/-home-user/246f8841-7383-5160-b5d4-ee4f1dd47e9e/scratchpad/scripts/`.

## What I verified

| check | result |
| --- | --- |
| Bit-identity of seeded fits against main | **identical.** `fits.py` ran the same six fits on `git archive origin/main` and on the branch: in sample with Cox members; cross-fitted with Cox members and `simultaneous=True` (band compared); cross-fitted with the default library, 5 folds; in sample with the default library and `g_bounds=0.05`; cross-fitted with a seeded SAGA `treatment_learner`; and `fit_data` with declared causes. Every psi, SE, support label and reason, `initial_psi`, standardized score, record share, steps, halvings, floor, `p1`, `retention_before`, `n_folds`, selection reprs, band critical value and band agree exactly. I checked `__file__` to confirm each run imported the source tree it was meant to |
| Exact, deterministic refit and replay | `refit(data, random_state=stored seed)` reproduces in sample, cross-fitted, unseeded and with SAGA plus band (T2, which passes). The curve run twice gives equal frames. The global numpy RNG is untouched. The off-grid generator is rebuilt from `_Initial.rng_state` at every floor (`engine.py:816-817`) |
| Placebo nulls and descriptive status | null 0 for a difference and 1 on the log scale for a ratio (`_no_effect_difference`). Arm risks are refused by scale (`_continuous_survival_refute.py:163`). I resolved every `VERDICT_EVIDENCE` instrument and rule against continuous configurations: in sample, 3 folds, and 10 folds at n = 1,000; RD, RR and a level; replicates None, 3 and 20; draws None, permute and draw. **No placebo or subset row licenses.** Only the unrestricted generated-outcome and plasmode rows cover these configurations, and both tests are refused before any refit (see L3) |
| Truncation curve | the floor acts on all `(2, n, M)` cells (`engine.py:785`). `truncated_fraction = mean(product.min(axis=(0, 2)) < b)` is the point unit share over both arms and every grid cell `u <= t_K` (`diagnostics.py:486, 495`). `bounded_share` is unchanged from the fit. The `1x` point is `record.weight_floor` exactly, and that row reuses the replay with the fit's settings. The replay compares psi, SE, `initial_psi` and four shares exactly. T11 checks each row against a refit at `g_bounds=b` on two laws |
| Shared record builders | read line by line against the removed code: the placebo, noise and subset records are field-for-field the same on the point, longitudinal and structural paths. The subset reading's `len(fits) < 2` equals the old `replicate_count < 2`. The family tests pass (337 tests in the eight point, longitudinal, structural, band, learned-rule, contract and serialization files) |
| Interpretation changes | `FitConfiguration.event_share` and `causes`, and `CalibrationScope.causes` and `event_share_range`, all default to `None`. `mismatches` and `plain_mismatches` skip a `None` scope axis, so resolution is unchanged for every existing family. The point, longitudinal and band registry tests pass |
| Saved results | the cross-fitted n = 300 fit pickles to 83 kB, against 70 kB without estimator and data. `serialize.dumps` and `loads` round-trip, and so do `save` and `cleverly.load`. After the load, `refit` reproduces the fit and the curve runs |
| Refusal texts, codes and rows | all of section 6.2 matches the plan word for word, including reasons and the X105 roadmap. Each refusal is checked from `refute`, from the facade and from the row (T9) |
| Tests and CI | `test_continuous_survival_refute.py` and `test_continuous_survival_assessment.py`: 89 passed in 20 s serially. Sweep `-k continuous`: 11 passed. Predicates (M3 included), gate, links, roadmap layout, study provenance and registries: 5,424 passed. `test_documentation_api` and `test_documentation_prose` pass, and the prose ledger is clean. The module doctests pass |

## Medium

### M1. A failing subset draw refuses only after the placebo and noise refits have run

`src/cleverly/validation/_continuous_survival_refute.py:418-423`. The guard runs inside the
`subset` branch of the test loop. With the default `tests=("placebo", "random_common_cause",
"subset")`, the placebo and noise refits (40 at the default 20 replicates) run before the guard
raises. Plan 3.2 says "a failing draw refuses the request before any refit", and so does the
6.2 table. Review m4 asked for exactly this, because "raising that ... after k refits wastes those
refits".

Failure scenario, run in `probe3.py`: `refute(result, estimand=RD, n_replicates=3,
subset_fraction=0.05)` refused after 6 refits ("subset draw 1 of 3 leaves arm '0' with no event of
cause '2'..."). At the defaults on an n = 4,000 cross-fitted fit, that is 40 refits of 60 to
120 s, about 40 to 80 minutes, before a refusal the request could have met at once. T6
(`test_t6_a_draw_that_loses_events_refuses_before_any_refit`) passes only because it requests
`tests=("subset",)` alone.

Fix: draw the subset rows and run `_guard_subset` before the test loop whenever `"subset"` is
requested. Use a child stream, for example `_generated_child_seeds(seed, "subset", 1)`, or draw
up front from `rng`. The structural path has the same shape, but this plan promised the stronger
contract. Extend T6 to the default tests with a refit counter of 0. The draws are new and
descriptive, so moving them in the stream costs nothing.

### M2. The technical reference states the wrong refit count for a refute

`docs/technical-reference/continuous-time-survival.md:147` and
`docs/technical-reference/validation-methods.md:3160` both say "A refute costs about 41 refits of
the fit with the default 20 replicates". The default tests are placebo, random_common_cause and
subset (`refute.py:174`), each at 20 replicates (`refute.py:187`, `191`). That makes 60 refits on
a contrast, and 40 on an arm risk, where the placebo is refused. The 41 is PR 2's per-trial study
count (1 + 20 + 20).

Failure scenario: a reader budgets a refute at n = 4,000 as 41 to 82 minutes. It takes 60 to
120 minutes. Fix: "about 60 refits (40 on an arm risk, where the placebo is refused)".

## Low

**L1. The curve's memory note is understated.** `survival/diagnostics.py:445-447` and
`continuous-time-survival.md:149-150` count one extra `(2, J, n, M)` array, about 400 MB. With
`consume=False` the curve also keeps the `(2, n, M)` product alive (`engine.py:777-783`), which the
fit path deletes before the walk. Each floor also allocates its own `(2, n, M)` weight. At
n = 4,000 the product is about 200 MB more. Say "about 600 MB".

**L2. `refit` ignores `_fold_override`, while the curve honours it.** `engine.py:519-547`: with
`_frozen_folds=None`, `refit` redraws folds from the seed. A result produced with frozen folds
records `_fold_override` (`engine.py:592`). `result.estimator.refit(result.data,
random_state=result.estimator.random_state)` then does not reproduce it: verified `False` in
`probe3.py`. The curve passes the override (`diagnostics.py:479`) and replays correctly. The
docstrings at `result.py:364` and `engine.py:525` promise reproduction without that condition.
Only the private `_frozen_folds` path reaches this. Default `_frozen_folds` to
`self._fold_override`, or qualify the two docstrings. Deviation 4 itself is right.

**L3. Latent licence: the unrestricted generated-outcome and plasmode rows cover every
continuous configuration.** Six `VERDICT_EVIDENCE` rows (`_interpretation.py:1599-1660`:
`CalibrationScope(nodes={None})`, `inference={"influence_curve"}`, and `clusters_min=1`) license
every continuous-time configuration I resolved. They are unreachable in PR 1, because
`continuous_survival_rules` refuses `dummy_outcome`, `simulated_outcome` and `plasmode`. When X105
lifts those tests, verdicts derived for held-design point and panel draws would print on
continuous-time fits with no measurement. This is the drift M5 warned about. Add a fast test that
no row covers a continuous configuration for an instrument the adapter runs. Also add a line to
the X105 entry that those rows need a method restriction first.

**L4. The `truncation_curve` row stays available under arguments the call refuses.**
`assessment.py:3074` returns every non-point row unchanged. On a continuous fit,
`_capability_for_arguments("truncation_curve", {"mechanism": True})` and `{"bounds": [1.5]}` both
read available, and the call raises `CapabilityError`. This follows the longitudinal precedent,
which also refuses `mechanism=True` outside the row, and the sweep does not try those arguments.
A combined report with `mechanism=True` would run the row and record a raised refusal rather than
an unavailable item. Optionally resolve `mechanism` through `_argument_resolved` for this family.

**L5. The stored data may alias the caller's arrays.** `engine.py:603` stores the user's
container by reference on the `fit_data` path. On the `fit` path, `frame[treatment].to_numpy()`
(`engine.py:496`) can be a view of the frame. An in-place edit after the fit then changes what
`refute` refits, silently. The curve's replay would catch it and refuse. The stored estimator also
shares `treatment_learner` and the library members with the caller (review n2 covered only `arms`
and `causes`). Copy the four arrays when storing. The cost is `n x (p + 3)` values.

**L6. No exact witness for the unit-share definition of `truncated_fraction`.** T11 asserts 0
below every cell, a value above 0 in the counterfactual band, and monotonicity. A cell share
(`np.mean(product < b)`) or a received-arm-and-counterfactual cell share would pass all three. Add
an equality against `np.mean(product.min(axis=(0, 2)) < b)` from `_initial`, or a hand-built case
where the unit and cell shares differ.

**L7. No witness for seeding the hazard and censoring library members.** Deviation 3 seeds them
in `_initial` (`engine.py:661-662`). T2's mutation patches `engine.seed_unset` for every use at
once, and its witness is the treatment learner. A change that dropped only the library seeding
would pass. Add a stochastic sklearn-style hazard member, or assert that `select_hazard` receives
seeded clones.

**L8. The imbalance clause says "mean over permutations" under `placebo_mode="draw"`.**
`_continuous_survival_refute.py:353-359` appends the `1/n` permutation-bias clause whatever the
mode. Under `"draw"` the arm sizes vary from draw to draw, and the clause's reasoning is about
`"permute"`. Restrict the clause to `"permute"`, or word it for both modes.

**L9. Stale docstring.** `_assessment_cache.py:108-111` still says "A continuous-time survival
result keeps no container". The code path is right, since `data.backend` equals `result.backend`,
but the sentence is now false.

**L10. Roadmap order and scope description.** `docs/roadmap.md:88` puts X105 (tier 6) above X80
(tier 3) in the survival table, where the rows otherwise run in tier order. Separately,
`CalibrationScope.describe()` (`_interpretation.py:717-741`) does not print the new `causes` and
`event_share_range` axes. PR 2's descriptive "Covered: ..." sentence would then omit them, though
`mismatches` names them. Fix both, or leave the second for PR 2.

## Deviations

| # | deviation | judgement |
| --- | --- | --- |
| 1 | T4 law intercept -1.0 (with `horizons=(0.5, 1.0)`) | accept. The test asserts the precondition `|t| > 5` itself, so the law only has to put the effect far from the null at n = 300. The stale-row control reads `|t| > 5`. Note it in the plan |
| 2 | `CalibrationScope.causes` and `event_share_range` in PR 1 | accept. T10 needs the event-share exclusion witness, and the axes default to `None` and change no existing resolution (verified). `describe()` nit in L10 |
| 3 | hazard members seeded in `_initial`, not `cox._clone` | accept. Equivalent, and it also covers the censoring library with no seed threaded through `select_hazard`. `CoxHazard` has no `get_params`, so default fits are untouched (bit-identity verified). Missing witness: L7 |
| 4 | `_fold_override` on the stored estimator | accept. The exact replay of a frozen-fold result needs it. `refit` should honour it too (L2) |
| 5 | refute tests at horizons (1.0, 2.0) | accept |
| 6 | facade `_validate_refute_arguments` fix | accept. A real pre-existing bug: the facade validated without `future_treatment_control` and the other three arguments, so a valid facade call could fail validation. T9's `future_treatment` facade case exercises it. It changes only which error a malformed point request meets first, in line with the documented order. Mention it in the PR body |
| 7 | delivered row links the base commit | accept. The convention links the last commit whose roadmap held the parts, and `7da99c51` holds the X101 anchor |
| 8 | noise refits at the fit's seed; placebo and subset at the request seed | accept. Noise at the fit's seed is what T7 and the "under its seed and folds" sentence need. Placebo and subset follow the point loop. The request seed defaults to the fit's (`resolve_assessment_seed`), so the plan's "placebo refits share the fit's folds" holds only when `random_state` is omitted. That is harmless to the null (folds read only `D`), but update the plan sentence |
| 9 | X105 in tier 6 | accept. Tier 6 "starts when a user or a higher item needs it", which is X105's "on demand". Row-order nit in L10 |
| 10 | T1 compares `fit` with `fit_data` | accept. Plan m8 offers it. I ran the comparison against main independently (above): identical on six configurations |
| 11 | `continuous_survival` in M3's `fails_on`; regex widened | accept. Under the identity gate the sweep's default estimand (a `cif_regimen`) meets the level-placebo refusal, so the kind must detect the mutation. Widening `exact` to `(exact|fixed)` is minimal |
| 12 | doc links to the parent heading | accept. `docs/conf.py:61` sets `myst_heading_anchors = 3`, so the h4 "Continuous-time survival refutation" has no cross-page anchor, and linking it would fail `-W` |

## Commands

All commands ran with `/home/user/cleverly-tmle/.venv/bin/python`, `OMP_NUM_THREADS=1`.

1. `fits.py`: six fits on `git archive origin/main src` and on the branch. Their pickled
   summaries compare equal.
2. `probe1.py`: the registry sweep of continuous configurations; pickle sizes; `serialize`,
   `save` and `load` round-trips, then a refit and a curve after the load.
3. `probe2.py`: the capability rows under `mechanism=True` and `bounds=[1.5]`.
4. `probe3.py`: the refit count before the subset refusal, the override replay, the curve's
   determinism and global RNG, the zero-floor grid, and the imbalance clause.
5. pytest, serial: the two continuous files (89 passed, 20 s); sweep `-k continuous` (11);
   predicates, gate, links, roadmap, provenance and registries (5,424); point and family
   refutation, contract and serialization (337); documentation API (275); prose (25); doctests.
