# Implementation review: X106 J2d rev 11c and rev 11d

Reviewer: Opus, 2026-11-20. Range `ac50f857e..5001e1808` on `claude/x106-part-j2d`, worktree
`/tmp/claude-0/wt_j2d`. Commits: `46aff3c49` (user-guide nit), `52c1fd2ed` and `98082ffa5`
(rev 11c refit with density-bin cells), `5001e1808` (rev 11d, the density route). Spec:
`comparison-plan.md` "## Rev 11c" with its three amendments, and "## Rev 11d". This replaces a
review lost to a container restart. No partial file existed.

**Verdict: READY WITH CHANGES.** 1 major, 2 should and 6 minor findings. The rev 11c and rev 11d
code does what the plan says. The route choice matches the density step on every path I traced,
and no path I found under-counts by picking a cheaper route. The literals match the records. The
tests check values and fail under the route mutations. The major finding (1) and should finding 3
are older gaps that this range does not introduce. I found them while answering the brief's
under-count questions. They do not block these commits, but they need a plan disposition before
J2d acceptance, because they break the in-range "at least the true peak" reading that the refusal
states.

## Worktree state

At the start, `git status` showed changes left over in `tests/canonical/ctmle_derivative_witness/inputs.csv`,
`tests/canonical/ctmle_logistic_plugin/inputs.csv` and four `__pycache__/*.pyc` files under
`tests/canonical/ctmle_oat_per_arm_parametric_*`. The csv files had last-digit float changes and
were dated 00:51, two minutes after the tip commit. They look like a regeneration side effect, not
a review edit. I restored them with `git checkout -- tests/canonical/` in the worktree only. Each
temporary mutation below was restored from a backup and checked with `cmp`. At the end,
`git status` is clean at `5001e1808`.

## Verified

- **Route choice against the density step (brief item 1).**
  - The fit resolves `treatment_learner = resolve_learner(self.treatment_learner, ...,
    random_state=learner_seed)` (`estimator.py:7318`). For `None` that is a `SuperLearner`, which
    has no `bin_design`. Otherwise it is `seed_unset(template, seed)`, which returns either the
    template or a clone.
  - `fit_conditional_density` (`density.py:1040`, `_density_checks`, `_table_size`) reads
    `_index_only(learner)` on that learner. Per-fold clones do not affect the design.
  - `density_route` returns `"_index"` only when both the template and `clone_learner(template)`
    carry `bin_design == "index"`, so it can only err toward binned, which over-counts.
  - `None` gives `""`, which matches the default `SuperLearner`. A Pipeline or `SuperLearner`
    wrapping an index learner gives `""` in both the guard and the fit.
  - `ratio="classifier"` goes first. `_continuous_node_ratios` fits no conditional density on that
    route, with or without atoms. `fit_mechanism` sends a mixed node on the classifier route
    through `_continuous_node_ratios` (classifier), which matches `_classifier`.
  - On the density route, a mixed node goes through `evaluate_joint_density`, which calls
    `fit_conditional_density` with the same learner, so the index route is honoured there too.
  - SDR's `fit_fold_mechanisms` receives the same `treatment_learner` and `ratio`.
  - The regimen mix (Shift, Stochastic, static) does not change the route.
  - Hazard families with `ratio="classifier"` still count bins, which over-counts.
  - Conclusion: no under-count path through the route choice.
- **Literals (brief item 2).**
  - `constants.json`, `extbox.out` and `worker-share.json` in the repo are byte-identical to
    `evidence/2026-11-19-j2d/rev9/`.
  - In `constants.json`, `ac50f857e → 98082ffa5` changes only `ltmle_continuous` and
    `sdr_continuous`. `98082ffa5 → 5001e1808` only adds the four route families.
  - In `extbox.out`, the diff changes the two continuous fitted lines, adds four lines and adds
    the floor-check verdict ("none"). Every other line is unchanged.
  - The fast suite checks that the module literals equal these files, and it passes.
- **Recomputed from the records with the installed module.** Every `dens*` fitted cell reads 1.35
  to 2.39. `dens_check` reads 1.34 to 1.48. `bins`, `bins-5k` and `bins-low` read 1.35 to 2.18,
  and `bins_check` reads 1.38 to 2.08. All are in range. `ROUTE_CELLS`, `HELD_OUT` and
  `SDR_F5_B40_PEAK` equal the jsonl rows. `rss11d.jsonl` gives an RSS rise of 405 MB against a
  450 MB traced peak (0.90 ≤ 1.32).
- **Value tests and mutations (brief item 3).** The memory-guard and mixed-node files: 172
  passed. The documentation prose and links tests and `test_planned_fits_parity.py`: all passed.

  | mutation | result |
  | --- | --- |
  | `fit_counts` ignores the route (drop `family += density_route(...)`) | 5 fail: `test_each_density_route_is_its_own_family` ×4 and `test_the_registered_mtp_primary_on_the_index_route_predicts_tens_of_mib` |
  | `density_route` returns `"_index"` for a `None` learner | 1 fails: `test_a_mixed_panel_counts_as_continuous_without_raising` (family value) |
  | drop the clone check | 1 fails: `test_a_bin_design_lost_on_cloning_keeps_the_binned_family` |
  | count bins on the classifier route | 2 fail (classifier rows of the route test) |
  | rev 11b `sdr_continuous` constants on the F 5, B 40 cell | reads 1.20 < 1.35, which fails the margin test |
  | binned constants under the `_index` family at B 320 | reads 38× > 3.5, which fails `ROUTE_CELLS`' upper bound |

- **Docs (brief item 4).** In "## Memory", the numbers match the records:
  - fitted 1.35 to 2.50 (`fit.out`, `hazard_separable` max);
  - checked in range 1.33 to 3.31;
  - 92 parallel runs reading 1.29 to 1.94 (`coldterm.out`, j 2 and 4);
  - the seven sum-objective and six relative-objective families;
  - the route table, the constants table (generated and tested) and the range table, which
    matches `extbox.out`.

  The anchor `#the-density-route` resolves. `density_route` and `fit_counts` pass numpydoc
  validation for the checks in `docs/conf.py`. The user-guide nit follows the reader rules.
  `nox -s docs` was not run.
- **Wording (brief item 5).** On the classifier route `bins` is 0. The refusal and the preview
  then name no density bins and do not offer "fewer density_bins=", which is right because the
  bin count does not matter there.

## Findings

1. **major (pre-existing, outside this range): the default `simultaneous=True` band is not
   counted, so the guard under-counts in range at default settings.** All calibration cells and the
   fast-suite harness run with `simultaneous=False` (`cases.py` `settings`,
   `_longitudinal_memory_guard_support._settings`, plan line 56). The default is `True`
   (`estimator.py:5100`). With two or more estimates, the multiplier band adds a buffer of about
   32 MiB (`multiplier._BLOCK_BYTES`, at least 4 × 8n bytes) plus the centred scores. I traced
   this with the fast-suite harness in a warm process (scratch `simul.py`, `simul2.py`):

   | fit | n | simultaneous False | simultaneous True |
   | --- | ---: | ---: | ---: |
   | `ltmle_eos` T 4, R 4 (`ltmle`) | 5,000 | 1.54 | **0.52** |
   | `ltmle_eos` T 4, R 4 | 20,000 | 1.52 | **0.58** |
   | `ltmle_surv` T 4, R 4, H 4 | 5,000 | 1.98 | **0.82** |
   | `mtp` classifier T 2, R 4 | 5,000 | 1.39 | **0.49** |
   | `mtp` classifier T 2, R 4 | 20,000 | 1.39 | **0.56** |
   | `sdr_mtp` classifier | 5,000 | 1.54 | **0.63** |
   | `mtp` binned B 20 | 5,000 | 1.55 | 1.45 |
   | `ltmle_eos` R 1 (one estimate, no band) | 20,000 | 1.65 | 1.65 |

   All of these are in range. The absolute gap is small (tens of MiB up to about n 10⁶, then 32n
   bytes), so it rarely decides a refusal. But it breaks the stated contract ("can exceed the true
   peak by up to 3.5 times") on light fits, and rev 11d makes light fits common: the classifier
   and index routes are the registered studies' routes. Fix: add a band term when
   `simultaneous` and two or more estimates hold, with a witness at `simultaneous=True`. Or put
   the fit out of range with a reason ("a simultaneous band"). Either needs a plan revision.

2. **should: the registered shapes that motivated rev 11d lie outside the new families' fitted
   range.** The `dens` grid has no P 1 cells, so the index and classifier families start at width
   5. The test itself records this: `longitudinal_mtp`'s primary has width 4 and gets
   `outside_range == "4 design columns"`. Rev 11c added P 1 for exactly this shape on the binned
   families. Going by the acceptance review's probe, `mtp_boundaries` (n 5,000, B 590) is out on
   bins (fitted up to 320), and `mtp_policy_variance`'s tail fits (n 104,400, classifier) are out
   on n. Those fits get the "extrapolation" clause. This is not a deviation, because the plan's
   `dens` grid had no P 1. The acceptance packet should say it, or add width-4 `dens` cells and
   cells with more than 320 bins.

3. **should (pre-existing, now on every route): mixed nodes are reported in range but were never
   calibrated, and they read below the 1.32 floor.** `fit_counts` gives a mixed panel a continuous
   family (the rev 10 "does not raise" fix). No mixed cell was fitted or checked. `outside_range`
   has no reason for it. I traced the mixed law of `tests/discrete_law_longitudinal_mtp` with
   continuous jitter on the doses, resampled to n 5,000. Settings: T 2, four joint policies, F 1,
   `simultaneous=False`, warm process (scratch `mixed5.py`). All fits are in range:

   | route | B 20 | B 160 |
   | --- | ---: | ---: |
   | binned, LTMLE / SDR | 1.22 / 1.27 | 1.37 / 1.36 |
   | index, LTMLE / SDR | **1.19** / 1.51 | **1.07** / **1.13** |
   | classifier, LTMLE / SDR | 1.29 / 1.48 | 1.29 / 1.48 |

   None is below 1 on this small design. But several are below the floor that is supposed to
   cover the RSS rise, and a design with more continuous components or cells has nothing behind
   it. Under the rev 11c rule (a checked cell below 1.32 inside the range breaks the range),
   mixed nodes should be out of range. A one-line reason in `outside_range` and a `FitCounts`
   flag would do it, or the plan can calibrate mixed cells.

4. **minor:** The reference cites `smoke11d.py` for "1,600 MiB, 43 MiB and 3.5 to 3.9 MiB", but no
   output of that script is recorded. The same figures are in `bins.jsonl` (1,600.4 MiB) and
   `dens.jsonl` (43.0, 3.5 and 3.9 MiB). Cite those, or commit `smoke11d.out`. The classifier rows
   ran at the default 26 bins, not 320, which does not matter on that route.
5. **minor:** The fast-suite floor literals (`HELD_OUT`) cover `bins_check` only. The four
   `dens_check` rows are not kept, and `sdr_continuous_index` there reads 1.336, the closest to
   the floor of any held-out cell. Add them for parity with rev 11c amendment 3. The rev 11d text
   asks only for `extbox.py`'s check, which passes.
6. **minor (carried over from acceptance minor 6):** `coldterm.out` rows do not name the route or
   B. The rev 11d rows (`mtp`/`sdr_mtp` at n 20,000 F 10 and n 5,000 F 3) cannot be told apart
   between index and classifier.
7. **minor:** The refusal and the preview never name the route. On the binned route, the
   remedies omit the cheapest lever, which is about 400 times at B 320: `ratio="classifier"`,
   which targets the same estimand by another ratio estimator. This is optional, because the
   remedy list is otherwise sensible and the classifier route correctly drops "fewer
   density_bins=".
8. **minor:** The `None`/`SuperLearner` path of `density_route` is pinned only incidentally, by the
   older mixed-panel test. An explicit witness would document it: a `SuperLearner` whose library
   holds an index learner gives `""`.
9. **minor:** In the reference, "(rev 11d of `rows/X106/J2/comparison-plan.md` ...)" is plan
   vocabulary on a statistician's page. Also, outside this range, "the constants $c_k$ are bytes
   per unit per count" beside $8n\sum c_k x_k$ is off by the factor 8: `TERMS` is "in units of
   `8 n` bytes", so $c_k$ is in 8-byte words per unit per count.

## Commands

- `PYTHONPATH=src OMP_NUM_THREADS=1 .venv/bin/python -m pytest -q -n 2
  tests/unit/test_longitudinal_memory_guard.py tests/unit/test_longitudinal_mixed_node.py`:
  172 passed (43 s).
- `... tests/unit/test_documentation_prose.py`: 25 passed.
  `... tests/unit/test_documentation_links.py tests/unit/test_planned_fits_parity.py`: 5,145
  passed.
- Mutations as tabled above, each restored with `cmp` verification.
- The probe scripts are in
  `/tmp/claude-0/-home-user/6775bede-638d-5e80-a1dc-518b3a268ed8/scratchpad/`: `chk.py` (records
  against the module), `simul.py`/`simul2.py` (finding 1), `mixed5.py` (finding 3), `ctrl*.py`.

## Second pass: rev 11e (`5001e1808..6a6e88589`)

Reviewer: Opus, 2026-11-20. Commit `6a6e88589`, which implements "## Rev 11e" and its
"### Amendment after the band runs". Evidence: `rev9/band-*.jsonl`, `band_check.out`,
`band_check-outside.out` and `band_check.py`. The worktree was clean before and after.

**Verdict: READY WITH CHANGES.** 0 major, 1 should and 3 minor findings. They concern documentation
and coverage, not the code. Every first-pass finding assigned to this commit is resolved, the band
term matches the multiplier code, and the MARGIN move is recorded honestly. Finding 2 is still for
the packet. Finding 6 is still open: `coldterm.out` has no route or B labels yet.

### Status of the first-pass findings

| # | status | evidence |
| --- | --- | --- |
| 1 (band) | resolved, with should finding S1 below | `band_bytes` = `2 · _block_size(n, n_multiplier) · 8n`, inside MARGIN, once per call. From the records with the installed module: band-on cells 1.54 to 5.02, band-off cells 1.349 to 4.34 (see m3), 280 ok rows of 292 |
| 3 (mixed) | resolved | `FitCounts.mixed` and the reason "a mixed treatment node"; the prediction is unchanged; the mixed-panel test asserts it |
| 4 | resolved | the reference cites `bins.jsonl` and `dens.jsonl` |
| 5 | resolved | the four `dens_check` rows are in `HELD_OUT`, and their values equal `dens-check.jsonl` |
| 7 | resolved | `ratio="classifier" (no binned density)` appears only for `ltmle_continuous`/`sdr_continuous`; the classifier route gets no bins remedy and no ratio remedy (tested) |
| 8 | resolved | `None` and a `SuperLearner` holding an index learner both count as binned (tested) |
| 9 | resolved | "units of $8n$ bytes per count, so $c_k = 1$ is one double per unit per count"; the plan wording is dropped |
| 2, 6 | packet / plans repo | not in this commit |

### The band term against the multiplier code

- **`_block_size`.** `band_bytes` calls the package's own `_block_size(n, n_multiplier)`, so the
  32 MiB budget, the 4 to 256 clamp, the rounding down to a multiple of four and the cap at
  `n_replicates` are all shared. The reference's figures check out: 2 · 256 · 8 · 2,000 = 7.8 MiB,
  and 2 · 208 · 8 · 20,000 = 63.5 MiB, which the reference rounds to 64.
- **The `n_multiplier` plumbing.** `fit_counts` reads `estimator.n_multiplier` and
  `estimator.simultaneous`, the attributes `_bands` uses (`estimator.py:8109`). Both are set on
  every `_SequentialEstimator` (`estimator.py:5100`).
- **Rows.** The band draws over `cluster_sums` when there is a cluster, so its rows are at most
  n and the term over-counts. `kind="normal"` (`_normal_statistics`) allocates no
  `block × n` buffer, so the term over-counts there too.
- **Repeats.** With `repeats > 1`, `_bands` calls `median_bands`, which loops over the draws
  sequentially (`multiplier.py:1307`). Each draw calls `multiplier_critical_value` with its own
  buffer, and the buffer is released before the next draw, so one buffer is live at a time. Once
  per call is right. An MSM fit calls `_bands` twice (`estimator.py:6051`, `6055`), also
  sequentially.
- **Bootstrap.** Replicates run with `replicate.simultaneous = False` (`estimator.py:7778`). The
  bootstrap band is B × k numbers. So there is no band inside the parallel workers, and the band
  term correctly sits outside `max(workers, bootstrap)` and is not multiplied by `j`.

### The MARGIN move

The plan's amendment records what happened, in order:
1. the declared term outside MARGIN failed the floor (1.30, `band_check-outside.out`);
2. the term moved inside MARGIN;
3. the three band-on cells above 3.5 are all `hazard_separable` at T 2 with peaks under 20 MiB,
   and two of them are outside that family's range;
4. the refusal's bound sentence changed.

The reference repeats points 1, 3 and 4. I re-derived the readings independently from the
installed module: band-on cells read 1.536 to 5.019. That record is honest.

### Mutations (temporary, each restored and checked with `cmp`)

| mutation | result |
| --- | --- |
| `band_bytes` returns 0 | 3 fail (lowest band cell, the exact-value test, counts read the setting) |
| band added outside MARGIN | 2 fail (lowest band cell reads below 1.35; exact `predicted` identity) |
| `fit_counts` ignores `simultaneous` | 1 fails |
| `_block_size` ignores `n_multiplier` | 1 fails |
| mixed reason dropped | 1 fails |
| `ratio="classifier"` remedy dropped | 1 fails |
| band multiplied by `repeats`, or by `jobs`, inside `predicted` | **none fail** (m1) |

`test_mutation_a_dropped_band_term_fails_the_band_cell` monkeypatches the term away and asserts
the prediction drops below the peak. That control is sound, and the source mutation of
`band_bytes` above fails the value tests independently. Suite: the memory-guard and mixed-node
files, 183 passed. The documentation prose and links tests and `test_planned_fits_parity.py`:
5,170 passed. `band_bytes` and the changed classes pass the numpydoc checks in `docs/conf.py`.
`nox -s docs` was not run.

### Wording

The code, `scope-and-refusals.md` and `longitudinal-tmle.md` carry the same bound sentence ("up to
3.5 times, more on fits under about 20 MiB with the simultaneous band on, and more with n_jobs >
1"), and a test pins it. The remedy list matches. One template mismatch is minor finding m2.

### Findings

- **S1 (should): the reference calls the factor 2 analytic, but the records show it is
  empirical, and close to its limit.** The reference says the bits and draws "add at most 0.6 of
  the buffer, so band = 2 · block · 8n" and "the term is analytic, not fitted". The measured band
  increment (band-on minus band-off peak, over `block · 8n`) is much larger on most families:
  - `ltmle_eos` 1.56 to 1.67;
  - `ipsi` and `sdr` about 1.5;
  - `mtp` about 1.6;
  - `ltmle_surv` 1.82 to 1.85.

  That exceeds the 1.6 the "0.6" argument gives. The excess grows with the estimate count: about
  14 bytes per unit per estimate, from `ltmle_surv` R·H 8 to 16 at n 20,000. That fits the
  `column_stack` of the influence curves plus the `centred` copy, which are `n × k` doubles and
  are not in the term.
  - In the checked cells the effective cover, 1.35 · 2 = 2.7 buffers plus the margined draw,
    holds.
  - But the k part is linear in n while the buffer stays at 32 MiB. At n 100,000 and the largest
    in-range k (T 8, H 8, R 4, about 56 estimates), extrapolating gives about 4 buffers. Only
    R 2, T 4 cells were run at 100,000, so that is unchecked. There the margined draw is several
    GiB, so the total almost surely still covers it.
  - Fix: state in the reference that the measured increment reaches 1.85 buffers and grows with
    the number of estimates, that the factor 2 is set on those runs, and that the `n × k` score
    copies are covered by the margin rather than by the term. Or add a `16 n k` term and say so.
    A text-only fix is enough for acceptance.
- **m1 (minor):** "Once per call, not per worker or per repeat" is pinned only on the
  `Prediction.band` field (`parallel.band == on.band`), not on `predicted`. Multiplying the band by
  `repeats` or `jobs` inside `predicted` passes every test. Both are over-counts, so this is a
  test gap only. Add a `repeats=2` case asserting `predicted == ceil(MARGIN · (2 · draw + band))`.
- **m2 (minor):** The `scope-and-refusals.md` template "including the prepared panel{, the
  simultaneous band}{ and the parallel workers}" renders as "the prepared panel, the simultaneous
  band" when only the band applies. The code (`_whole_call`) says "the prepared panel and the
  simultaneous band" there.
- **m3 (minor):** The record and the reference say "every family" and band-off cells "at least
  1.35". All 12 `hz_point` R 4 rows failed in the harness ("needs regimens="), so
  `hazard_one_node` is checked at R 2 only. The lowest band-off cell reads 1.349. Say "R 2 for
  `hazard_one_node`", and 1.34 or 1.35 by rounding. The `FACTOR` comment in `_memory_guard.py`
  ("the largest margined ratio over the fitted and checked cells was 3.31") could add "with the
  band off".

Second-pass probe: `/tmp/claude-0/-home-user/6775bede-638d-5e80-a1dc-518b3a268ed8/scratchpad/band2.py`
(readings and band increments from the records against the installed module).
