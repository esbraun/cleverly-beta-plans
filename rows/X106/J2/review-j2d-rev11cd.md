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
