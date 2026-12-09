# X160-F2 fix plan: kept exposure-ranking fits share one covariate store

Rev 1, 2026-12-09. One cleverly-tmle PR. Finding:
[X160-F2](../../../../external-review/library-audit-2026-12-06/findings/X160-F2.md) (blocker).
Pinned cleverly-tmle `6547af18`; `origin/main` was still `6547af18` when this plan was written,
so `exposure_ranking.py`, `_exposure_ranking_assessment.py` and `assessment.py` are as audited.
Line numbers below are from that commit.

## Problem in one paragraph

`rank_exposures(keep_fits=True)` (the default) keeps one `TMLEResult` per candidate, and each holds
its own `CausalData` whose `covariates` is a dense float64 n x (p_enc + m - 1) array, where p_enc
is the encoded width of the base covariates. With `adjust_for_other_candidates=True` (the default)
each design carries the other m - 1 candidates, so the run holds m x 8n(p_enc + m) bytes. The
pre-pass (`exposure_ranking.py:1186`) keeps the designs from before the first fit, and
`fits[candidate] = result` (`:1231`) keeps the same objects after it. The objects are the same,
so this is one retention, not two. The probe in this plan (`/tmp/x160f2`, since deleted) found
no other n x k array in a kept fit: a walk over every attribute of `ranking.fits["a0"]` found
`data.covariates` and about 12 to 16 length-n vectors (nuisance predictions, targeted predictions,
score weights, influence curves, treatment, weights and fold labels).

## The R0 arithmetic that decides between options

Each option is costed at R0 with m = 100: n = 100,000, p = 100, a binary outcome, L0, and the X160
harness route. The encoded base block is 0.285 GB (`records/table.md`, "design GB", which is the
same in the `R0-curve` cell, where there are no candidates). That is about 356 float64 columns,
not 100, because 10% of the covariates are categorical with 5 to 50 levels. At m = 100 the route
adds 80 synthetic binary candidates, so one candidate's design is about 435 columns, or 0.348 GB.
Other inputs:

- The frame is about 0.70 GB. The `R0-rank100-nokeep` cell peaked at 1.34 GB RSS, which was
  2.26 designs, or 0.64 GB, above the data.
- A kept fit holds about 9 to 13 MB besides its design. The findings review measured
  (True - False)/m - design at 1.6 to 2.3 MB at n = 20,000, and the attribute walk counted 12 to
  16 vectors. For 100 candidates that is 1.0 to 1.3 GB, and it grows linearly in m.

The review's figure of about 8 GB for 100 designs of width p used the raw p = 100. At the
encoded width it is 28.5 GB, before the candidates widen each design. **Any fix that still keeps a
dense design per candidate stays far over 12 GB at R0. That includes making the designs narrower,
dropping only the pre-pass retention, and deduplicating the pre-pass against the kept fits.** The
only options that clear the line keep no per-candidate design (a, c, d) or share one store (b).

| option | default run, R0, m = 100: peak RSS | above data | verdict against section 4 |
| --- | --- | --- | --- |
| now | about 0.70 + 100 x (0.348 + 0.011) = 36.6 GB (observed: stopped at 13.98 GB, 25 s into the fit) | about 36 GB | blocker |
| a design per candidate, made linear in m (narrower or deduplicated) | 28.5 to 35 GB | over 27 GB | blocker |
| (a) default `keep_fits=False`, storage unchanged | 1.34 GB (measured) | 0.64 GB | default passes; the `keep_fits=True` opt-in is still about 36.6 GB, a blocker at R0 under the thresholds table |
| (b) shared covariate store, fits built on read (**chosen**) | 0.70 + 0.35 (store) + 0.35 (live design) + 1.0 to 1.3 (kept fits) + about 0.1 = 2.5 to 2.8 GB | 1.8 to 2.1 GB (5.2 to 6.0 designs) | passes: under 3 GB, under 8 designs |
| (c) fits drop their data and re-prepare from the frame on read | 0.70 + 0.35 + 1.0 to 1.3 + 0.1 = 2.2 to 2.5 GB | 1.5 to 1.8 GB | passes on memory; see "rejected" for cost and correctness |
| (d) byte guard before the first learner | about 1 GB (the pre-pass only), then refused | - | the default refuses at R0, which leaves the default unusable; a guard that refuses a fit which completes in 15 GB is itself a major |

Under (b), `keep_fits=False` costs about 1.34 + 0.35 = 1.7 GB, because the run also builds the
store (see change 2). Under (b), a read of `ranking.fits[c]` or of `validate()` adds one design
(0.35 GB) while that candidate's fit is in use.

## Chosen option: (b) one read-only covariate store per run; each kept fit drops its design and is rebuilt on read

### Why

- **It is the only option that keeps both settings within the thresholds.** The default keeps
  `diagnostics`, `sensitivity`, `validate()`, `assess()`, `replayability` and refits of every
  candidate. The opt-out (`keep_fits=False`) stays the low-memory setting. Peak memory becomes
  frame + one store + one live design + m small fits, which is linear in m.
- **The estimates stay bit-identical by construction.** Every candidate's design is a column
  selection, in its own order, of one set of named columns. `CausalData.covariate_names` names
  every column, including the `<column>__<level>` indicators, and a name has the same values in
  every candidate's design: encoding, constant drops and duplicate drops are decided per column,
  and a duplicate drop only removes a name. The probe built a name-to-column store from 6
  candidates' `_prepare` output, with a categorical covariate, and rebuilt each design
  Fortran-ordered, which is how `_prepare` returns it (`f_contiguous=True`, writeable). Each
  rebuilt design matched `_prepare`'s output byte for byte and in its flags, and `TMLE.fit` on
  it gave the same psi and influence curve bytes.
- **It needs no change to `CausalData` or `TMLEResult`, and none to the 80 readers of
  `data.covariates` in 37 modules.** A rebuilt fit is an ordinary `TMLEResult` with an ordinary
  dense design, so every reader works unchanged. The change stays in
  `exposure_ranking.py`, `_exposure_ranking_assessment.py` and two call sites in `assessment.py`.
- **The result is self-contained and immutable.** The store is the result's own read-only
  copy. Unlike (c), it does not depend on the user's frame staying unmodified, and it does not
  pin the frame. The 2026 removal of the frame from `CausalData` (see the `backend` field
  comment) went the same way.

### What a user sees change

- `ranking.fits[c]` builds candidate c's `TMLEResult` on each access. The result is equal in
  every field to the fit the run made, but it is a new object on each access
  (`ranking.fits[c] is ranking.fits[c]` becomes `False`). It costs one design while you hold it,
  and holding every candidate's fit at once (`list(ranking.fits.values())`) costs m designs. The
  docs say this.
- Iterating the keys, `len`, `in` and `hasattr(ranking, "fits")` stay cheap. The refusal on a
  `keep_fits=False` run is unchanged.
- The per-candidate assessment cache persists across accesses (change 3), so repeating a
  `ranking.fits[c].diagnostics...` call is still served from the cache.
- The `ExposureRankingResult` constructor loses the `kept_fits` field (see change 1). There is
  no compatibility shim, per `CLAUDE.md`.

## Rejected options

- **(a) Default `keep_fits=False`, storage unchanged.** A default run would lose every
  candidate's diagnostics, sensitivity, `validate()`, `assess()`, replay, plots and
  `fits[c].summary()`. `validate()` is the "inexpensive default battery", and losing it by
  default is a real usability loss. The bigger problem is that it fixes nothing: section 4 judges a
  configuration the user chooses by the thresholds table, and `keep_fits=True` at R0 with
  100 candidates would still be about 36.6 GB, a blocker. Choosing the default stays open for
  Eric (option C below), but it changes nothing in the storage fix.
- **A narrower or deduplicated design per candidate.** It is still 28.5 to 35 GB at R0 (the
  arithmetic above).
- **(c) Fits drop their data and re-prepare from the frame on read.** It saves 0.35 GB over (b)
  at R0, but:
  1. Each read re-runs `_prepare`, about 1.26 s per candidate at R0 (`rank_exposures_plan`
     prepares 100 designs in 126 s), so one `validate()` pass over 100 candidates spends more
     than 2 minutes preparing data. A store read is a column copy.
  2. It keeps a reference to the user's frame, and a frame changed in place after the run would
     silently rebuild a different design. Guarding against that needs a fingerprint of the frame
     checked on every read. Under (b), the bytes that were fitted are the bytes read back.
  3. It goes against the design decision to stop pinning input frames in results.
  4. It needs the same refactor of the assessment composers as (b).
- **A lazy `CausalData.covariates` (a property over a shared block, cached by weak reference).**
  It would make every reader work with no ranking-side changes. But `covariates` is a field of
  a frozen dataclass that `dataclasses.replace` rewrites at many sites, that pickling and joblib
  persistence restore, and that loops read repeatedly, where a weak-reference cache would recopy
  the design on each statement. That is a broad core refactor for one caller, and its
  performance traps are hard to test exhaustively.
- **Mapping the same physical pages into each design's address range (memfd/mmap) so that every
  design is a real zero-copy ndarray.** Linux-only, with padded and strided columns, so learners
  copy anyway; it also breaks pickling. Rejected.
- **(d) A byte guard before any learner** that names the cost and suggests `keep_fits=False`. It
  refuses the default at R0 instead of running it, so the default stays unusable, and the
  thresholds table makes "a guard that refuses a fit that completes in 15 GB" a major. After
  (b), a default run at R0 needs about 2.6 GB, so nothing is left to guard. Stating the cost
  in the docs (below) is kept.
- **Only stopping the pre-pass from retaining designs** (finding candidate (b)). The finding
  shows that the kept fits accumulate the same designs again. Change 2 below does drop the
  retention, as part of the store.

## Code changes, by file and function

### 1. `src/cleverly/exposure_ranking.py`

- New private class `_CovariateStore` (frozen once the run returns):
  - `columns: dict[str, ndarray]`, one owned, read-only (`setflags(write=False)`), contiguous
    float64 length-n column per covariate name, in first-seen order;
  - `names: dict[str, tuple[str, ...]]`, each candidate's `covariate_names` in its own order;
  - `add(candidate, data) -> None`, which records `data.covariate_names`. For a name not yet
    stored it copies the column (`np.array(data.covariates[:, j])`, never a view, because a view
    would pin the design). For a name already stored it checks `np.array_equal(stored, column,
    equal_nan=True)` and raises `RuntimeError` naming the candidate and column if they differ.
    The check guards the invariant that makes the fix bit-identical. At R0 it costs one pass
    over each design, small next to `_prepare`.
  - `design(candidate, like: CausalData) -> ndarray`, which allocates
    `np.empty((n, k), dtype=like_dtype, order="F" if the prepared design was F-contiguous else
    "C")` and fills it column by column. The prepared design's dtype and order are recorded per
    candidate in `add`. The result is writeable, as `_prepare`'s is.
- New private helpers `_without_design(data) -> CausalData`
  (`dataclasses.replace(data, covariates=_NO_DESIGN)`, where `_NO_DESIGN` is one shared,
  read-only `(0, 0)` float64 array) and `_with_design(fit, store, candidate) -> TMLEResult`. The
  second returns `replace(fit, data=replace(fit.data, covariates=store.design(...)))` and then
  carries the stored fit's `assessment_cache` onto the new result with `object.__setattr__`, the
  way joblib restores it. A stripped `CausalData` never leaves the module.
- New public read-only `Mapping` class `KeptFits` (exported only as the type of
  `ExposureRankingResult.fits`). It holds the store and the stripped fits. `__getitem__` returns
  `_with_design(...)`, `__iter__`, `__len__` and `__contains__` read the candidate names, and
  `values()` and `items()` yield one rebuilt fit at a time. Its docstring states the per-access
  cost.
- `ExposureRankingResult`:
  - The field `kept_fits: Mapping[str, TMLEResult]` becomes `kept: KeptFits | None`
    (`repr=False`, `compare=False`). `__post_init__` checks that `kept` covers exactly
    `facts.candidates` when `keep_fits`, and is `None` otherwise. The same two `ValueError`s
    stay, reworded.
  - `fits` returns `self.kept`, and refuses exactly as now on `keep_fits=False`.
  - The class docstring's `kept_fits` parameter and the `fits` attribute are rewritten.
- `rank_exposures`:
  - The pre-pass (`:1164-1189`) no longer stores `checked.data`. For each candidate it calls
    `store.add(candidate, checked.data)`, keeps `_without_design(checked.data)` and the
    adjustment set, and drops the design. This happens under both `keep_fits` settings.
  - The fit loop (`:1197-1257`) builds each design with
    `replace(stripped, covariates=store.design(candidate, stripped))` and fits it. The
    `muted()` re-preparation branch goes away: the stripped data still carries
    `validation_warnings`, so each fit records the same warnings and none is shown twice. The
    `_tracked` and `muted` tests check this; see the tests below. After the fit it keeps
    `replace(result, data=_without_design(result.data))` when `keep_fits`. Every other line,
    including the `_same_rows` check and the facts, is unchanged.
  - On return: `kept=KeptFits(store, stripped_fits)` when `keep_fits`, otherwise `None`, and the
    store is dropped.
  - The `keep_fits` docstring paragraph is rewritten with the cost (see the docs section).
- `rank_exposures_plan` is unchanged. It already drops each design.

**Implementer's choice, which changes no public behavior.** Both settings build the store, so
neither prepares a design twice. At R0 with m = 100 this saves about 126 s of the
`keep_fits=False` run's 842 s, and costs that run one design (0.35 GB, for 1.7 GB in total). If
the reviewers want `keep_fits=False` held to its current 1.34 GB, keep its re-prepare branch
instead: the bit-identity tests below cover either form.

### 2. `src/cleverly/_exposure_ranking_assessment.py`

`_CandidateFacade._facades` (`:126-128`) is a `cached_property` that holds every candidate's
facade, and each facade holds its fit. Under (b) that cache would rebuild all m designs and keep
them alive. Change:

- `_candidates()` (`:122-124`) returns a lazy mapping that builds one candidate's facade from
  `result.fits[name]` on each access and caches nothing. `bool()` reads `result.keep_fits`.
- Cache the per-candidate small records the composers read many times, keyed by candidate: the
  `_capability_map` rows, `_estimand_candidates` and the bound signature. These are
  `AssessmentCapability` records and tuples. Build them in one pass that rebuilds each
  candidate's fit, reads the records, and releases the fit before the next candidate. The
  14 call sites of `_facades` (`:132, 138, 156-158, 180-187, 198, 214-217, 230-232, 268-270,
  315, 474, 514, 546`) then read the cached records. Only `_invoke` (`:305-322`), `planned_refits`
  (`:474`) and `_template` (`:185-187`) need a live facade. They take one candidate at a time
  and drop its fit before the next.
- Rule for the implementer: no attribute of a candidate facade, and no cached record, may hold a
  rebuilt `TMLEResult`. The weak-reference test below enforces it.

### 3. `src/cleverly/assessment.py`

- `_exposure_ranking_replayability` (`:2762`): `[replayability(fit) for fit in
  result.fits.values()]` already releases each fit after its slot is read, once `values()`
  yields lazily. It only changes from `kept_fits` to `fits`.
- `_combined_item` (`:6357`): `result.kept_fits[candidate]` becomes `result.fits[candidate]`
  inside the per-candidate loop, which builds one fit at a time.
- Per-candidate reports that a combined report holds: the implementer checks each report type
  in the default `validate()` and `assess()` batteries for a reference to its fit (`grep` the
  report dataclasses for a `result`/`fit` field). A report that holds its fit would make
  `CandidateReports` pin m designs. Such a report must keep only what it reads; the
  weak-reference test below covers the battery.

### 4. Other `kept_fits` readers

`git grep kept_fits` on main lists only the sites above plus tests. The tests are renamed in the
same PR.

## Tests

All tests go in `tests/unit/test_rank_exposures_retention.py`, which already holds the
`tracemalloc` and weak-reference machinery (`_tracked`, `retained`). Small n, no cross-fitting,
linear learners, as the existing tests use. Budget: the new tests add about 20 s. Check
`tests/ci-budget.json` for the module's group, and update `tests/ci-durations.json` from the run.

1. **Memory grows at most linearly in m (the regression test).** Use a fixed n = 1,500, p = 3
   continuous base covariates plus one 4-level categorical, and binary candidates. Run
   `rank_exposures(keep_fits=True)` at m = 8 and m = 32, each after a warm-up call. With
   `tracemalloc`, measure R(m), the bytes retained with the result alive after `gc.collect()`,
   and P(m), the peak during the call, both net of the influence curves. Assert R(32)/R(8) <= 5
   and P(32)/P(8) <= 5. A linear cost with an intercept gives a ratio of at most 4. The
   arithmetic: now, R is about m(p_enc + m + c) n-vectors with c of about 14, giving a ratio of
   about 7 to 7.5. After the fix, R is about (p_enc + m) + m c, giving about 3.9. Also assert
   the absolute retention, as `test_without_kept_fits_the_result_holds_little` does:
   R(32) - R_nokeep(32) <= store bytes + 32 x 1.5 x (the nbytes of the arrays that one stripped
   fit holds, summed from the result itself).
2. **Deliberate-mutation control 1 (the fix reverted).** Monkeypatch
   `cleverly.exposure_ranking._without_design` to the identity, so that every kept fit keeps its
   own design, which is the behavior at the pin. Assert that the ratio in test 1 now exceeds 5
   (computed: about 7). If this control fails, test 1 cannot see the defect.
3. **Deliberate-mutation control 2 (the pre-pass retention restored).** Wrap
   `_CovariateStore.add` so that it also appends each prepared design to a module-level list,
   which is the pre-pass retention at `:1186`. Assert that P(32)/P(8) exceeds 5, and that
   `_tracked(keep_fits=True)` sees prepared data alive at the first fit.
4. **No design outlives its use.** Extend `_tracked` with a `keep_fits=True` mode that also
   wraps `_CovariateStore.design`. Assert three things: with the result alive, no prepared or
   rebuilt design is alive after the call; after `ranking.validate()`,
   `ranking.diagnostics.score_equations()`, one sensitivity analysis and `ranking.assess()`,
   still none is alive while the returned reports are held; and at each fit, at most the design
   handed to it is alive. The existing control (`test_holding_a_dataset_or_a_fit_is_caught`)
   gains a `keep_fits=True` case in which a composer caches its facades, and that case must fail.
5. **Bit-identity.**
   - `test_both_settings_report_the_same_thing` already compares the entry bytes, the influence
     curves, the frame and the summary between the two settings, over six fixtures (polars,
     clustered and weighted, several parameters, DR-TMLE). Keep it.
   - Add `test_a_kept_fit_is_the_fit_of_its_prepared_data`. For each fixture and candidate,
     build the reference with `TMLE._prepare(...)` and a fresh engine's `fit(...)`, outside
     `rank_exposures`. Assert that `ranking.fits[c].data.covariates` equals the reference
     design byte for byte, with the same dtype, shape and contiguity flags, and the same
     `covariate_names`. Assert that every `ParameterEstimate` field and the `repeats` nuisance
     arrays are byte-identical, and that `provenance.data_fingerprint` is equal.
   - Add a nonzero witness for the store's equality guard: a frame on which two candidates'
     designs differ under a shared name. Build it by monkeypatching `_prepare` to perturb one
     column for one candidate, and assert that `rank_exposures` raises the guard's
     `RuntimeError`. That way the guard cannot vanish silently.
   - One-off, recorded in the PR body and not as a test: run the six fixtures and
     `p08_many_candidates.py 20000 20 25 50` on `6547af18` and on the branch, and compare
     `_entries` bytes. They must be equal.
6. **Read semantics.** `ranking.fits[c]` is a `TMLEResult` equal to the stored fit in every
   field except identity. `ranking.fits[c].data.covariates` is writeable, and writing to it does
   not change the next access, so the store cannot be corrupted through a rebuilt design.
   `list(ranking.fits)` builds nothing; test this by counting calls to
   `_CovariateStore.design`. The assessment cache persists across accesses: a second
   `ranking.fits[c].diagnostics.score_equations()` is a cache hit. The `keep_fits=False`
   refusal tests are unchanged.
7. Update the existing tests that build `ExposureRankingResult(..., kept_fits=...)` directly
   (`git grep -n kept_fits tests`) to the new field.

Run: `pytest -q tests/unit/test_rank_exposures_retention.py tests/unit/test_rank_exposures.py
tests/unit/test_rank_exposures_max_t.py tests/unit/test_rank_exposures_plan.py
tests/unit/test_capability_row_sweep.py`, then the fast suite gate, `pytest -q -n auto --dist
loadgroup`, as the handoff gate. Also run `pytest -q tests/unit/test_documentation_runtime.py
-k ranking -m slow`, because the `ranking-exposures` notebook reads `run.fits[name]`.

No study is regenerated. The estimates are bit-identical, so the `variable-importance` rows of
the validation grid do not move. The fast suite recomputes their verdicts from committed
artifacts. Module hashes in study manifests are not gated (`CLAUDE.md`).

## Docs to update

- `docs/user-guide/rank-exposures.md`, "Large runs" (`:186-196`). Replace "memory grows with
  the number of candidates" with the cost: the result keeps one copy of the covariates every
  candidate uses, 8 x n x (encoded covariates + candidates) bytes, plus about a dozen length-n
  numbers per candidate. `ranking.fits[c]` rebuilds that candidate's fit on each access and holds
  one candidate's covariates while it is in use. Give the R0 figure (100,000 rows,
  100 covariates and 100 candidates: about 2 GB above the data by default, about 1 GB with
  `keep_fits=False`) once the rerun has measured it. Keep the `keep_fits=False` paragraph and
  drop "prepared a second time".
- `docs/user-guide/run-time-and-memory.md`, "Kept fits" (`:85-88`): the same cost in one
  sentence, with a link.
- `docs/technical-reference/validation-methods.md`, exposure ranking (`:5650-5660, 5668-5679`):
  the store, the rebuild on read, the bit-identity guarantee and its test, and the
  per-candidate assessment cache. Delete "Each candidate's data is prepared a second time" if
  change 1's unified path is taken.
- `docs/architecture-invariants.md` (`:687-693`): add the cross-module constraint. An
  exposure-ranking composer builds one candidate's fit at a time and caches only records, never a
  facade or a fit. No report a candidate operation returns may hold that candidate's fit. Name
  the test.
- `docs/technical-reference/scope-and-refusals.md` (`:693-696`): check the wording. The refusal
  itself is unchanged.
- Docstrings: `rank_exposures` (`keep_fits`), `ExposureRankingResult` (`kept`, `fits`),
  `KeptFits`. Follow `.claude/rules/docstrings.md`.
- A release-notes entry: the bug fix, plus the API change (`kept_fits` to `kept`, and
  `fits[c]` returning a new object on each access).
- Before the PR: `python -m tests.docs_impact --worktree --body-file <draft body>`, then
  `nox -s docs`.

## Rerun cells that confirm the fix

Run from the harness directory on the PR branch: `python -m harness cell
../../rows/X160/probes/scale/<cell>.json --out <scratch>`, under the section 4 environment rules.

| cell | before (pin) | expected after | confirms |
| --- | --- | --- | --- |
| `R0-rank100` (default) | memory_budget stop at 13.98 GB | completes; peak about 2.5 to 2.8 GB RSS, at most 2.3 GB above data, at most 8 designs (0.348 GB); `to_frame` bytes equal to `R0-rank100-nokeep`'s | the blocker is gone |
| `R0-rank20` (default) | 6.57 GB, 20.9 designs | about 1.6 to 1.8 GB (frame 0.70 + store 0.29 + live design 0.29 + 20 x about 11 MB) | the 20-candidate major is gone |
| `R0-rank100-nokeep` | 1.34 GB, 842 s | about 1.7 GB if both settings build the store, else 1.34 GB; fit wall down by about 100 to 130 s on the unified path | no regression of the opt-out |
| `R0-rank20-nokeep` | 0.97 GB | about 1.25 GB, or 0.97 GB | same |
| `R0-rank100-validate` (new: `R0-rank100` with route option `report: "validate"`, calling `ranking.validate()` in the report stage; add the option to `x160_routes.py:rank`) | not run | report-stage peak at most the fit's retained level + 2 designs; report wall under max(60 s, 0.5 x fit wall) | the composers build one fit at a time |
| `R1-rank20` (default) | not yet run | peak above data at most 3 GB; estimates equal to `R1-rank20-nokeep` | the same at R1 (CatBoost) |
| `R1-rank100` (new: `R1-rank100-nokeep` with `keep_fits` left at the default) | not run | completes under 12 GB; above data at most 3 GB | the row's many-candidates focus at R1 |

Also rerun `p08_many_candidates.py 20000 20 25 50 100`. Expected: keep_fits=True peak above base
at about keep_fits=False + a store of about 19 MB + m x 1.8 MB, which is about 0.3 GB at m = 100
instead of 2.2 GB. The doubling factor should fall from 2.7 to 3.1 to about 2.

## Decision for Eric

**What should `ranking.fits` be, and what should `keep_fits` default to, once kept fits share one
covariate store?**

- **A (recommended).** `keep_fits=True` stays the default, and `fits` stays a read-only mapping
  that rebuilds a candidate's fit on each access (a new object each time, one design while it is
  held; iterating the names is free). Every candidate's checks remain available by default, at
  about 2.6 GB at R0 with 100 candidates, and the docs and notebook code that reads
  `ranking.fits[name]` keeps working.
- **B.** `keep_fits=True` stays the default, but `fits` is replaced by a method,
  `ranking.fit(candidate)`. The call makes the rebuild explicit and discourages
  `list(ranking.fits.values())`, which costs m designs. Every docs page and notebook that reads
  `fits[...]` changes, and so does the plot redirect wording.
- **C.** Default `keep_fits=False`, with the store for the opt-in. This gives the smallest
  default memory (about 1.3 to 1.7 GB at R0), but a default run then has no diagnostics,
  sensitivity, `validate()` or `assess()` on its candidates. The storage fix is still needed for
  the opt-in.

Recommendation: A. It keeps the checks by default at a linear cost well inside section 4, and the
cost of holding every fit at once is stated where `fits` is documented.
