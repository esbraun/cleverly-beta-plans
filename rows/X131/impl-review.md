# X131 Part A: implementation review

Verdict: **merge after fixes** (no re-review is needed if the fixes are as below).

Diff: cleverly-tmle `86ae852d...b49f1156` (`claude/project-thread-p97afc`). Plan rev 5; decisions in
`progress.md` (latest entry); PR body `pr-body.md`.

Counts: blocker 0, major 1, minor 4, nit 1.

## Verified, no finding

- **Plan conformance.** Section 1 items 1-8, section 3 and section 4 tests 1-7 are all built. Section 7
  docs are present: the roadmap section and its table row, the technical-reference subsection and
  Assessment row, nuisance-learners, validation-methods, the plotting docstring and reference, user
  guide plots and survival-exact-times, and the notebook. Registration items are known as pending
  and not reported. Nothing outside the plan changed.
- **The implementer's decisions** in `progress.md`:
  - (1) Record assembly in `diagnostics.py` is fine. `_pit.py` stays a numpy/scipy leaf, and the study can call `pit_reading`.
  - (2) Mutation (b) is built into the law. The shipped path never decides ties: it reads `status`. So a data-level control is the only one that means anything. (f) and (g) as one `past_before` flag read per run is fine.
  - (3) The interior-decile rule keeps tied rows together. Tested: three bins for three risks.
  - (4) Withholding at rank 0 is fine, with its own text.
  - (5) Reusing `EVENT_SHARE_STEP` is fine.
  - (6) Dropping the clause for X101 rows is correct in substance, since every continuous-time law censors. No doc, artifact or test quotes it.
  - (7) The einsum cost: I measured 0.22 s per (1000 × 3000 × J=2) block, against 0.18 s for the survival cumprod in the same block. That is about 2× the survival build, in every fit and refit. Acceptable.
  - (9) The matrix test does not assume in-sample: correct.
  - (10) The commit subjects carry an "X131:" prefix. The implementer already listed this; it must be reworded before the PR.
- **Record arrays** (`engine.py:1579-1673`):
  - Inside the grid, `own` is the row's own grid index. "Before" reads `survival[own-1]`, or 1 at index 0, giving S(T−); "through" reads `survival[through]`, giving S(T).
  - Past the cut, `own = through = M−1`. "Before" then holds S(u_M−) and G(u_M−), and "through" holds S(u_M) and G(u_M), as documented.
  - The arrays come from the same bounded `dlam` the walk uses, which is consistent with the reading; the censoring curve is clipped, as `retention_at_time` already was.
  - `risk_at_targets` pairs S(u_{m}) with dΛ(u_{m+1}) and adds the u_0 term. The record witness recomputes all five arrays independently. The out-of-fold witness and the in-sample control pass.
- **Interval contributions** (`_pit.py:230-266`):
  - Survival run: event rows read [S(T), S(T−)]. Censored rows and past-cut rows read [0, S(τ)].
  - Censoring run: censored rows read [G(T), G(T−)]. Event rows read [0, G(T−)], and past-cut rows [0, G(u_M)].
  - An event or censoring exactly at u_M is not past the cut and stays observed.
  - An empty interval becomes a point mass at `lo`, so S=0 gives bin 0. `hi` is clamped to at least `lo`.
- **Merge rule** (`merge_groups`): groups close at m, and a short top group joins the group below. Tested on four count patterns.
- **Wald** (`null_wald`): z = c − w over the first G−1 groups, with Σ̂₀ centred at the null. The pseudo-inverse keeps eigenvalues above 1e-10·max, and df is the rank. Checked by the hand computation and by the rank-deficiency test.
- **IPCW table:**
  - Only event rows with T ≤ t_k ≤ u_M are weighted, at `retention_at_time` = G(T−).
  - The cause indicator is read.
  - `largest_weight` and `below_floor` cover the bin's event rows only.
- **Verdict lookup** (`censored_pit_configuration`):
  - `observed_share` is computed per run with the same `grid_end >= T` cut as the reading.
  - `min_event_count=None`, `event_share=None`, `coarsened=False`, `variance=None`, `inference="censored_pit"`.
  - It goes through `resolve`; in-sample takes precedence, then bins ≠ 10.
- **Containment** (`_interpretation.py:2748-2806`):
  - `observed_share_range` is read against size cells only.
  - `_share_axis_problems` requires `observed_share_range` on rows with `estimand_kinds == {"continuous:censored_pit"}` and `event_share_range` on the other ContinuousSurvivalTMLE rows.
  - The mismatch and plain-mismatch entries are present.
- **Mutations run** (each file copied with its sha256, mutated, tested, restored, hash verified OK):
  - censored spreading dropped in shipped code: caught (finite-law, both runs);
  - censoring run reads G(u_M−) for past-cut rows: caught (finite-law, censoring);
  - containment reads power cells for the share axis: caught (2 tests);
  - `past = time >= grid_end`: caught;
  - risk sum drops the first grid time: caught (record witness).
- **Plots and assessment:**
  - `tests/unit/test_sweep_coverage.py` and `tests/unit/test_plotting_result_matrix.py` pass (1649 passed).
  - No new exemption.
  - Refusal texts match the plan: regimen, IMPLEMENTATION_GAP naming X131 Part C with NO_ALTERNATIVE, and INVALID_DECLARATION "does not hold".
- **Docs impact.** `python -m tests.docs_impact --worktree --body-file .../pr-body.md` prints PASS. I read both page waivers:
  - assessment.md states no continuous-time row's detail;
  - refutation.md does not quote the clause.
  The five mutation-literal waivers are true: they are private `_mutation` values.
- **Docs claims.** Each claim is backed by code or tests, with its conditions. No page claims a verdict before registration; each says "will" or "pending". The roadmap X131 section matches plan sections 1 and 7.
- **Project rules:**
  - no compatibility code;
  - numpydoc on the public names;
  - float tolerances 1e-12 on exact laws and rtol 1e-10 on recomputation;
  - nothing beyond 3.11 syntax.
  The `except (AttributeError, KeyError, TypeError, ValueError)` around the configuration read follows the sibling pattern in `sensitivity/{evalue,marginal,missingness,omitted_variable}.py`.
- **Nuisance standard.** No learner is certified or singled out. The docs lead with "the user owns the validation", and the study's Cox learners appear only as known-correct nuisances.
- **Serialization.** The round trip keeps the four arrays and `grid_end`.
- **Bootstrap and refutation refits** go through `_initial`. They carry the arrays and pay the einsum; nothing breaks.

## Findings

### M1 (major): the memory model does not count the new record arrays

- **Where:** `src/cleverly/survival/_memory.py:432-445` (`fixed`) and `:130-131` (`bootstrap_held`); unchanged by the diff. The new arrays are allocated at `engine.py:1584-1588` and copied at `:1845-1851`.
- **State:**
  - `_Initial` now holds a `(J, n, K)` `risk_at_targets` and three `(n,)` arrays, `8n(JK + 3)` bytes. They stay alive through the walk and the final phases.
  - The record keeps a second copy from `_target` onward, so the estimates/band phase holds about `16n(JK + 3)`.
  - Neither `fixed` (which lists "the record arrays, live through every phase", for example `16 n Q` for the retention readers) nor `bootstrap_held` (whose docstring lists the record's `(2, n, K)` retention and per-unit vectors) gained a term.
  - The module contract says each term matches the line that allocates it, and `check_memory` relies on the prediction being an upper bound.
- **Why the test missed it:** `test_continuous_survival_memory.py` passes because its fixtures use K=2, J≤3 and N=2,000, where `FIXED` (1 MiB) absorbs about 0.3 MB.
- **Size:** at n=10⁶, J=2, K=10 the gap is about 0.18 GB, uncounted in the walk phase and doubled at the band phase.
- **Probe:** I tried to measure it with a many-horizon fixture (J=3, K=12 and 24), but the probe hit the 10-minute limit. The finding stands on the code.
- **Fix:** add `F8 * n * (J * K + 3)` to `fixed`, with K the number of target times. Add the second copy to the `band` phase and `F8 * n * (J * K + 3)` to `bootstrap_held`. Add a fixture with several target times (or a mutation control dropping the new term) to `test_continuous_survival_memory.py`.

### m1 (minor): plotting a result built by hand crashes with a raw ValueError

- **Where:** `src/cleverly/plotting/_continuous.py`, `_pit_panel`, the `axis.bar(edges[:-1], masses, …)` call.
- **Failing input:** `plotting.calibration(dataclasses.replace(result, data=None))` raises `ValueError: shape mismatch ... 'x' with shape (10,) and 'height' with shape (0,)`. I reproduced it.
- **Why:** the readings are correctly withheld with `NO_DATA_TEXT`, but the drawer assumes the masses exist.
- **Fix:** raise `_invalid(NO_DATA_TEXT …)` when `reading.masses == ()`, as `_risk_figure` already does, or draw an empty panel with the reason. Add a test.

### m2 (minor): no test pins that occurrences are counted at the interval's lower end

- **Where:** `src/cleverly/survival/_pit.py:312`.
- **Mutation:** `event_bins = _bin_of(nextafter(hi[observed], 0), bins)` (count by the upper end) leaves all 41 non-fit tests of `test_censored_pit.py` passing.
- **Why it matters:** the merge partition, and so the shipped test's size, depends on this plan rule (section 2.3). The study would then measure whatever ships.
- **Fix:** assert `reading.events_per_bin` on the finite law against the lower-end bins computed directly, or on a hand case with an event whose jump straddles a bin edge.

### m3 (minor): an event row with Ĝ(T−)=0 gives an infinite weight

- **Where:** `src/cleverly/survival/_pit.py:424` (`weight[event] = 1.0 / retention[event]`).
- **State:** the censoring curve is only clipped, so a Cox censoring jump of 1 or more on one row's covariates sets its Ĝ to 0 from then on. A later event of that row at or before t_k divides by zero.
  - Tests treat the RuntimeWarning as an error, so `nuisance_models()` and `assess()` fail.
  - The table's `observed` becomes inf, and the risk plot's `nanmax` limit becomes inf.
  - This is rare, but `below_floor` exists because small Ĝ values happen.
- **Fix:** compute the weight with `np.divide(..., where=retention > 0)`. Report the share of event rows at Ĝ=0, either as `below_floor` with `observed=nan` for that bin or as a stated column.

### m4 (minor): the new public names are missing from the API reference

- **State:** `CensoredPIT` and `RiskCalibration` are in `cleverly.survival.__all__`, and `cleverly.survival.diagnostics.censored_pit` is public. None of them is in the autosummary of `docs/api/methods.md:119-127` (Continuous-time survival), which lists `ContinuousSurvivalRecord`. The docs-impact tool does not flag them, because the technical reference mentions them by name.
- **Fix:** add them to that autosummary.

### n1 (nit): commit subjects

The "X131:" commit-subject prefix is already listed in `progress.md` item 10. Reword the subjects before the PR.

## Remediation (2026-12-02)

All five findings adopted; none rejected. Commits on cleverly-tmle `claude/project-thread-p97afc`,
b49f1156..a130c881 (seven commits, pushed).

| finding | decision | files changed | note |
| --- | --- | --- | --- |
| M1 | adopted | `src/cleverly/survival/_memory.py`, `src/cleverly/survival/_chunked.py`, `tests/unit/test_continuous_survival_memory.py`, `tests/unit/test_continuous_survival_bootstrap.py`, `docs/technical-reference/continuous-time-survival.md` | New `record_readers(n, J, Q) = 8 n (J Q + 3)` (Q bounds K, as the retention readers' `16 n Q` already does) in `fixed`, in the band phase (the record's copy, made after the final pass) and in `bootstrap_held` (now takes `causes`). Measured (n = 2,000, J = 2, K = 12): the final window rose by exactly the term and the estimates window by twice it against the base commit. The many-horizon fixture also exposed a pre-existing gap, on the base commit too: the walk's `chosen`/`judged` names kept two (n, P) trial arrays alive through the next pass and the final pass (final window 0.7 MB over at K = 12, 3.8 MB at K = 24). The walk no longer binds them (result-neutral). New test: n = 4,000, J = 2, K = 24, every window within its prediction; without the term the final window fails its bound (36.40 MB > 35.40 MB), and the mutation control `predicted - readers < peak` is asserted. |
| m1 | adopted | `src/cleverly/plotting/_continuous.py`, `tests/unit/test_censored_pit.py` | Refusal (INVALID_DECLARATION) naming the reading's reason, for the hand-built result and for one withheld `CensoredPIT`; an empty panel would draw nothing, and the risk table already refuses the same case. |
| m2 | adopted | `tests/unit/test_censored_pit.py` | Hand case (jumps 0.45 to 0.15 and 0.85 to 0.55, across three edges) for both runs, and the finite law against `bincount(floor(S B))`; both fail under the upper-end mutation `_bin_of(nextafter(hi[observed], 0))`. |
| m3 | adopted | `src/cleverly/survival/_pit.py`, `src/cleverly/survival/diagnostics.py`, `src/cleverly/plotting/_continuous.py`, `docs/technical-reference/continuous-time-survival.md`, `tests/unit/test_censored_pit.py` | Rule: an event row at Ĝ(T−) = 0 has weight `inf` (computed with `np.divide(where=...)`, no warning); its bin's `observed` is `nan` (undefined), `largest_weight` is `inf`, and `below_floor` counts it (the floor is positive). The risk plot skips the point (finite limits) and records a note. Tests run under `simplefilter("error")`. |
| m4 | adopted | `docs/api/methods.md`, `docs/api/object-index.rst` | `CensoredPIT`, `RiskCalibration` and `censored_pit` in the Continuous-time survival autosummary, with one sentence on what they are; the object index lists them too (`test_documentation_api.py` requires both), so their stub pages are built. |
| n1 | already done | none | Subjects reworded earlier. |
