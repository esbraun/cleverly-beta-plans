# X160-F2 fix plan: kept exposure-ranking fits share one covariate store

Rev 4, 2026-12-10 (Rev 3 and Rev 4 sections at the end). Rev 2, 2026-12-09. Rev 2 answers [review 1](review-1.md); "Review-1 dispositions" at the end maps
each item to its change. One cleverly-tmle PR. Finding:
[X160-F2](../../../../external-review/library-audit-2026-12-06/findings/X160-F2.md) (blocker).
Pinned cleverly-tmle `6547af18`; `origin/main` was still `6547af18` when rev 2 was written, so
`exposure_ranking.py`, `_exposure_ranking_assessment.py` and `assessment.py` are as audited.
Line numbers below are from that commit.

Probes added in rev 2, all run against `6547af18` (scripts in `rows/X160/probes/`, output in
`rows/X160/probes/out/`):

- `p23_kept_fit_reference_walk.py`: what in a kept fit holds an n x k array or a `CausalData`,
  for every retention fixture plus cross-fitted TMLE, CTMLE and a DR-TMLE evaluation companion.
- `p24_retention_ratio_timing.py`: `tracemalloc` retention, peak and wall time of
  `keep_fits=True` at n = 1,500 and 5,000, m = 8 and 32.
- `p25_store_rebuild_time.py`: the wall time of one rebuild at R0 width.

## Problem in one paragraph

`rank_exposures(keep_fits=True)` (the default) keeps one `TMLEResult` per candidate, and each holds
its own `CausalData` whose `covariates` is a dense float64 n x (p_enc + m - 1) array, where p_enc
is the encoded width of the base covariates. With `adjust_for_other_candidates=True` (the default)
each design carries the other m - 1 candidates, so the run holds m x 8n(p_enc + m) bytes. The
pre-pass (`exposure_ranking.py:1186`) keeps the designs from before the first fit, and
`fits[candidate] = result` (`:1231`) keeps the same objects after it. The objects are the same,
so this is one retention, not two. The rev-1 probe walked every attribute of
`ranking.fits["a0"]` and found `data.covariates` and about 12 to 16 length-n vectors. The rev-2
walk (`p23`) extends that to every template a ranking admits; see change 1, "What the strip
covers".

## The R0 arithmetic that decides between options

Each option is costed at R0 with m = 100: n = 100,000, p = 100, a binary outcome, L0, and the X160
harness route. The encoded base block is 0.285 GB (`records/table.md`, "design GB", which is the
same in the `R0-curve` cell, where there are no candidates). That is about 356 float64 columns,
not 100, because 10% of the covariates are categorical with 5 to 50 levels. At m = 100 the route
adds 80 synthetic binary candidates, so one candidate's design is about 435 columns, or 0.348 GB.
Other inputs:

- The frame is about 0.70 GB. The `R0-rank100-nokeep` cell peaked at 1.34 GB RSS, which was
  0.64 GB above the data: the live design plus the learner's own copies of it while it fits.
  That transient (0.64 GB) recurs in every option that fits a design, so rev 2 counts it.
- A kept fit holds about 9 to 13 MB besides its design. The findings review measured
  (True - False)/m - design at 1.6 to 2.3 MB at n = 20,000, and the attribute walk counted 12 to
  16 vectors. For 100 candidates that is 1.0 to 1.3 GB, and it grows linearly in m.
- One store rebuild at R0 width (100,000 x 435, Fortran order, column by column) takes 0.10 to
  0.20 s (`p25`).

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
| (b) shared covariate store, fits built on read (**chosen**) | 0.70 + 0.35 (store) + 0.64 (live design and learner transient) + 1.0 to 1.3 (kept fits) + about 0.1 = 2.8 to 3.1 GB; allow 2.7 to 3.3 GB | 2.0 to 2.6 GB (5.7 to 7.5 designs) | passes: under 3 GB and under 8 designs (2.78 GB) |
| (c) fits drop their data and re-prepare from the frame on read | 0.70 + 0.64 + 1.0 to 1.3 + 0.1 = 2.4 to 2.7 GB | 1.7 to 2.0 GB | passes on memory; see "rejected" for cost and correctness |
| (d) byte guard before the first learner | about 1 GB (the pre-pass only), then refused | - | the default refuses at R0, which leaves the default unusable; a guard that refuses a fit which completes in 15 GB is itself a major |

Under (b), `keep_fits=False` costs about 1.34 + 0.35 = 1.7 GB, because both settings build the
store (change 1, "One code path for both settings"). Under (b), a read of `ranking.fits[c]`, or
a composed operation such as `validate()`, adds one design (0.35 GB) while that candidate's fit
is in use; the composers hold one candidate's fit at a time (change 2).

The upper end, 2.6 GB above the data, is 7.5 designs, close to the 8-design line. The rerun
judges the cell by the section 4 lines (at most 3 GB and at most 8 designs above the data), not
by the midpoint of this estimate.

## Chosen option: (b) one read-only covariate store per run; each kept fit drops its design and is rebuilt on read

### Why

- **It is the only option that keeps both settings within the thresholds.** The default keeps
  `diagnostics`, `sensitivity`, `validate()`, `assess()`, `replayability` and refits of every
  candidate. The opt-out (`keep_fits=False`) stays the low-memory setting. Peak memory becomes
  frame + one store + one live design + m small fits, which is linear in m.
- **The estimates stay bit-identical by construction.** Every candidate's design is a column
  selection, in its own order, of one set of named columns. `CausalData.covariate_names` names
  every column, including the `<column>__<level>` indicators, and refuses colliding names
  (`data/causal_data.py:3231`). A name has the same values in every candidate's design:
  encoding, constant drops and duplicate drops are decided per column on the same rows, and a
  duplicate drop only removes a name. The rev-1 probe built a name-to-column store from 6
  candidates' `_prepare` output, with a categorical covariate, and rebuilt each design
  Fortran-ordered, which is how `_prepare` returns it (`f_contiguous=True`, writeable). Each
  rebuilt design matched `_prepare`'s output byte for byte and in its flags, and `TMLE.fit` on
  it gave the same psi and influence curve bytes. The store's equality guard (change 1) checks
  the invariant on every run, by bytes.
- **It needs no change to `CausalData` or `TMLEResult`, and none to the 80 readers of
  `data.covariates` in 37 modules.** A rebuilt fit is an ordinary `TMLEResult` with an ordinary
  dense design, so every reader works unchanged. `CausalData` has no `__post_init__`, and `n`
  reads `outcome` (`:1163`), so a `(0, 0)` design is safe inside the module. `TMLEResult` has no
  `__post_init__`, and its only `init=False` field is `assessment_cache`, which the strip and the
  rebuild carry. The change stays in `exposure_ranking.py`, `_exposure_ranking_assessment.py`
  and the ranking branches of `assessment.py`.
- **The result is self-contained and immutable.** The store is the result's own read-only
  copy. Unlike (c), it does not depend on the user's frame staying unmodified, and it does not
  pin the frame. The 2026 removal of the frame from `CausalData` (see the `backend` field
  comment) went the same way.

### What a user sees change (option A of the decision below)

- `ranking.fits[c]` builds candidate c's `TMLEResult` on each access. The result is equal, field
  by field and byte for byte, to the fit the run made, but it is a new object on each access
  (`ranking.fits[c] is ranking.fits[c]` becomes `False`). It costs one design while you hold it,
  and holding every candidate's fit at once (`list(ranking.fits.values())`) costs m designs. The
  docs say this.
- Iterating the keys, `len`, `in`, `keys()`, `==` between rankings and
  `hasattr(ranking, "fits")` build nothing. The refusal on a `keep_fits=False` run is unchanged.
- The per-candidate assessment cache persists across accesses, so repeating a
  `ranking.fits[c].diagnostics...` call is still served from the cache.
- `ranking.validate()`, `ranking.assess()` and every `ranking.diagnostics.*` and
  `ranking.sensitivity.*` call return the same reports as before; they now visit the candidates
  one at a time (change 2). When a battery raises a refusal, it raises the same error as before,
  but it may have run fewer operations on the earlier candidates first. That is visible only as
  fewer entries in those fits' assessment caches.
- No public name changes. `ExposureRankingResult.kept_fits` stays a
  `Mapping[str, TMLEResult]` constructor field, and `fits` stays a `Mapping`. The object behind
  both is a private `_KeptFits`.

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
     prepares 100 designs in 126 s), against 0.10 to 0.20 s for a store rebuild (`p25`). Under
     change 2's bound of 2 rebuilds per candidate per battery surface, `assess()` at R0 with
     m = 100 would spend about 19 minutes preparing data, over the 421 s line.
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
  (b), a default run at R0 needs about 3 GB, so nothing is left to guard. Stating the cost in the
  docs (below) is kept.
- **Only stopping the pre-pass from retaining designs** (finding candidate (b)). The finding
  shows that the kept fits accumulate the same designs again. Change 1 drops the retention as
  part of the store.
- **Gate passes on a zero-stride placeholder design** (review M1, last bullet). Not needed:
  change 2's bound of 2 rebuilds per candidate per surface already puts `assess()` at R0 inside
  the line (90 to 180 s against 421 s). It would add a second code path whose every gate row
  must be proven equal to the full fit's row. Held in reserve only if the `R0-rank100-assess`
  cell fails its line.

## Code changes, by file and function

### 1. `src/cleverly/exposure_ranking.py`

#### The store

New private class `_CovariateStore` (frozen once the run returns). It holds two namespaces of
named columns, `"design"` (n rows) and `"companion"` (the DR-TMLE evaluation rows, when a
template declares `evaluation=`; see "What the strip covers"):

- `columns: dict[tuple[str, str], ndarray]`, keyed by namespace and covariate name: one owned,
  read-only (`setflags(write=False)`), contiguous length-n (or length-n_companion) column per
  name, in first-seen order.
- `layout: dict[tuple[str, str], _Layout]`, keyed by namespace and candidate: the candidate's
  `covariate_names` in its own order, and the prepared design's dtype and memory order.
- `add(namespace, candidate, data) -> None` records the layout. For a name not yet stored it
  copies the column (`np.array(data.covariates[:, j])`, never a view, because a view would pin
  the design). For a name already stored it compares **bytes**: `_bits(stored)` against
  `_bits(data.covariates[:, j])`, where `_bits(a) = a.view(f"u{a.itemsize}")` reinterprets
  without copying, and raises `RuntimeError` naming the candidate and column when any element
  differs. A float comparison (`np.array_equal(..., equal_nan=True)`) would accept `-0.0`
  against `0.0` and any NaN payload, so it would not guard the byte-for-byte claim. At R0 the
  check reads each design once, small next to `_prepare`.
- `design(namespace, candidate) -> ndarray` allocates
  `np.empty((rows, k), dtype=layout.dtype, order=layout.order)` and fills it column by column.
  The result is writeable, as `_prepare`'s is.
- `__setstate__(state)` restores the dictionaries and then calls `setflags(write=False)` on
  every column. Pickling does not keep the flag, and `copy.deepcopy` goes through
  `__reduce_ex__` and so through `__setstate__` too. This is the store's own contract, not
  compatibility code: it renames nothing and loads no other format.

#### The strip and the rebuild

- `_without_design(fit, store, candidate) -> TMLEResult` records the fit's design and, when
  present, its companion design in the store, and returns the fit with every design replaced by
  the shared read-only `(0, 0)` float64 array `_NO_DESIGN`. It uses `dataclasses.replace`, which
  also drops the full result's `cached_property` memos (`summary()` in the fit loop writes some,
  and each holds the full result). It then carries the full result's `assessment_cache` object
  onto the stripped fit with `object.__setattr__`, the way joblib restores it.
- `_with_design(fit, store, candidate) -> TMLEResult` is the inverse. It rebuilds each design
  once, puts it at every path the strip emptied, and carries the stripped fit's
  `assessment_cache` object (the same object, so entries persist across accesses).
- Code in the module tells a stripped `CausalData` by `covariates.shape == (0, 0)`, never by
  `is _NO_DESIGN`, because a pickle round trip gives each stripped fit its own empty array. A
  real design is never `(0, 0)`: an empty adjustment set is refused (`:996-1000`).
- A stripped `CausalData` never leaves the module.

#### What the strip covers

`p23` walked every object reachable from a kept fit at the pin (dataclass fields, dicts,
sequences, `__dict__` and `__slots__`, else `gc.get_referents`), for the six retention fixtures
(TMLE, several parameters, a fit that warns, clustered and weighted, polars, DR-TMLE),
cross-fitted TMLE, CTMLE `strategy="derivative"` with and without cross-fitting, and DR-TMLE with
an `evaluation=` companion. Findings:

- Besides `data.covariates`, the only n x k arrays are per-arm arrays whose width is the number
  of treatment levels: `fluctuations[...].absolute_score_weights`,
  `nuisance.propensity.values`, `nuisance.treatment_partner.values` (CTMLE derivative) and the
  DR-TMLE reduced regressions `gr1`, `gr2` and `qr`. They are the fit's own small arrays, not a
  design.
- `estimator=self` holds no design and no `CausalData`.
- CTMLE's `_Selector` (`ctmle.py:5152`, which holds `self.data`) never reaches a ranking:
  `rank_exposures` refuses every selector strategy and `"oat"` before the first fit, because
  they supply no p-value (`exposure_ranking.py:1093-1100`; `p23` confirms both refusals).
- **A DR-TMLE template with `evaluation=` is admitted, and each kept fit holds a second
  `CausalData`: the companion rows, with the fit's own covariate names.** It is one object,
  reachable from `repeats[r].nuisance.companion.data` and from
  `repeats[r].fluctuations[...].reduction.evaluation.data`. Its size is n_companion x
  (p_enc + m - 1) per candidate, so with a large evaluation frame it is the same quadratic
  retention again.

So the strip covers two kinds of design: `fit.data`, and the companion `CausalData` of every
repeat. The companion's columns go into the store's `"companion"` namespace under the same
byte guard. `_without_design` replaces the one companion object at both paths with one stripped
object (memoized by `id`, so the two paths still share one object), and `_with_design` rebuilds
it once and puts the same rebuilt object at both. Rebuilding a DR-TMLE fit with a companion
costs one design plus one companion design.

Any other holder that a future template adds is caught by the reference-walk test (test 2),
which fails until the strip covers it.

#### `_KeptFits`

New private read-only `Mapping` class `_KeptFits`. It holds the store, the stripped fits, and a
per-candidate cache of the records the composers read that do not depend on a call's arguments
(change 2).

- `__getitem__` returns `_with_design(...)`. `__iter__` and `__len__` read the candidate names.
- `__contains__` reads the names. `Mapping.__contains__` would call `__getitem__` and build a
  design.
- `__eq__` compares without rebuilding: for another `_KeptFits`, the stripped fits as a dict
  (the same comparison the pin applies to its `dict` of fits, with the same identity shortcut),
  and the stores by identity or else by names, layouts and column bytes. For anything else it
  returns `NotImplemented`. `Mapping.__eq__` would build `dict(self.items())`, which is m
  designs at once. `__hash__` stays `None`, as `Mapping` sets it.
- `values()` and `items()` are `Mapping`'s own views, which call `__getitem__` one key at a
  time, so they yield one rebuilt fit at a time. `get` builds the one fit it returns.
- `from_fits(fits)` builds a store and stripped fits from a mapping of full fits. It is what
  `__post_init__` uses (below).
- The docstring states the per-access cost.

#### `ExposureRankingResult`

- The field stays `kept_fits: Mapping[str, TMLEResult] = field(default_factory=dict,
  repr=False)`, compared as now. The run hands it a `_KeptFits`.
- `__post_init__` keeps its two `ValueError`s. When `keep_fits` is true and `kept_fits` is
  some other mapping of full fits, it replaces it with `_KeptFits.from_fits(kept_fits)` through
  `object.__setattr__`. So a `dataclasses.replace(result, kept_fits={...})`, as
  `tests/unit/_capability_sweep_support.py:3629-3631` does, still gives a result with one store
  and composers that find their record cache.
- `fits` returns `self.kept_fits` and refuses exactly as now on `keep_fits=False`.
- The class docstring's `kept_fits` parameter and `fits` attribute state the rebuild on read.

#### `rank_exposures`

- **One code path for both settings.** The pre-pass (`:1164-1189`) no longer stores
  `checked.data`. For each candidate it calls `store.add("design", candidate, checked.data)`,
  keeps a stripped copy of the data and the adjustment set, and drops the design.
- The fit loop (`:1197-1257`) builds each design with
  `replace(stripped, covariates=store.design("design", candidate))` and fits it. The
  `muted()` re-preparation branch (`:1199-1203`) is deleted: the stripped data still carries
  `validation_warnings`, so each fit records the same warnings, and nothing is prepared twice,
  so nothing is shown twice. After the fit it keeps `_without_design(result, store, candidate)`
  when `keep_fits`. Every other line, including the `_same_rows` check and the facts, is
  unchanged.
- On return: `kept_fits=_KeptFits(store, stripped_fits)` when `keep_fits`; otherwise the store
  is dropped and `kept_fits` stays `{}`.
- `muted` then has no caller in `src` (`git grep -n muted -- src` at the pin lists only
  `exposure_ranking.py` and its definition). Delete it from `_warnings.py` and its `__all__`,
  with `test_muted_records_and_does_not_show`.
- The `keep_fits` docstring paragraph is rewritten with the cost (see the docs section).
- `rank_exposures_plan` is unchanged. It already drops each design.

Rev 1 left the `keep_fits=False` path to the implementer; rev 2 takes the unified path. It costs
the opt-out one design (0.35 GB at R0, for 1.7 GB in total, inside the lines) and saves about
126 s of the `R0-rank100-nokeep` run's 842 s.

### 2. `src/cleverly/_exposure_ranking_assessment.py` and the ranking branches of `assessment.py`: one candidate at a time

#### What rev 1 got wrong

Rev 1 said the 14 `_facades` call sites could read cached records and only `_invoke`,
`planned_refits` and `_template` needed a live facade. The passes that depend on a call's
arguments cannot be cached ahead of time:

- `_capability_for_arguments` (`_exposure_ranking_assessment.py:154-158`), which `_run_all`
  asks of each declared operation (`assessment.py:3573`);
- `_require_call` (`:261-270`), which `_invoke` asks of every candidate before it runs any
  (`:305-311`);
- `_validated_arguments` (`:220-232`), which `assess_result` asks of both surfaces
  (`assessment.py:6542-6547`);
- `_effective_arguments`, `_bind_arguments` and `_with_default_parameter`, through `_template`;
- `_interpreted` (`assessment.py:6326-6343`), which reads `result.kept_fits[candidate]` once per
  candidate per report row.

Kept as they are, these would rebuild each candidate 3 to 5 times per operation. The cost is
also worse than the review states: `ExposureRankingResult.diagnostics` and `.sensitivity` are
plain properties (`exposure_ranking.py:468, 479`) that build a new composer on each access, so
the composer's `cached_property` maps (`_facades`, `_gated_map`, `_capability_map`) are rebuilt
on every `ranking.diagnostics` read.

#### The design

- **Records that do not depend on arguments live on `_KeptFits`**, per surface kind
  (`"diagnostics"`, `"sensitivity"`) and per candidate: the candidate facade's `_gated` and
  `capability` rows of every operation, its operation names, and its `_estimand_candidates` of
  every operation. One pass builds them for all candidates, one rebuilt fit at a time, the
  first time any composer of that kind needs them, and they last as long as the ranking. That
  matches the pin, where each kept fit's facade (`TMLEResult.diagnostics`, a `cached_property`,
  `estimators/base.py:1292-1300`) memoizes the same rows for the fit's lifetime. `_gated_map`,
  `_capability_map`, `_names` and `_estimand_candidates` compose these records and rebuild
  nothing.
- **Every composed call is two passes over the candidates, each holding one rebuilt fit at a
  time.**
  1. The gate pass. For each candidate, rebuild its fit once and ask its facade everything that
     depends on the arguments, for every operation the call will run: the argument row
     (`_capability_for_arguments`), the call's refusal (`_require_call`), and, on the first
     candidate only, the binding (`_bind_arguments`, `_effective_arguments` before the report,
     `_with_default_parameter`). `assess()` also validates its argument block here. Each
     outcome is recorded; nothing raises inside the pass. After the pass the composer composes
     each operation's row, decides skips, and raises the refusal that the pin's operation-major
     order would raise: the first operation, in declared order, that any candidate refuses,
     named after its first refusing candidate. So every refusal still comes before any refit.
  2. The execution pass. For each candidate, rebuild its fit once, run every operation the call
     still runs in declared order with the same arguments and seed, and, in a battery,
     interpret each report against this live fit (the `INTERPRETERS` call the pin makes in
     `_interpreted`). Release the fit before the next candidate. A `CapabilityError` that an
     operation raises at run time marks that operation as refused, named after the first
     candidate (in candidate order) that raised it. Later candidates skip that operation, and its
     earlier reports are dropped, so no partial report is returned, as now. In `validate()`,
     where the pin lets such an error escape, the pass finishes and then raises the first
     operation's error in declared order, as the pin's order would.
  After the passes the composer assembles each operation's `CandidateReports` and, in a
  battery, its combined row with `_combined_candidate_item`, and the effective arguments from
  the first candidate's report.
- **Where it lands.** `_CandidateFacade` gets `_gate_pass` and `_execution_pass`. `_invoke`
  (one operation) and `planned_refits` use them. `_CandidateFacade` overrides `_run_all`, inside
  the same `_cached(self._result, f"{attr}.run_all", ...)` wrapper and key. `validate_result`
  (`assessment.py:6473`) hands an exposure-ranking result to the composer's validation pass
  inside the same `_cached(result, "validate", ...)` wrapper. `_interpreted` loses its
  `CandidateReports` branch (`:6334-6346`), since the composer interprets in its own loop.
  `_exposure_ranking_replayability` (`assessment.py:2762`) changes from `kept_fits.values()` to
  `fits.values()` and so already builds one fit at a time.
- **The bound.** For a ranking of m candidates, counting calls to `_CovariateStore.design`:

  | call | rebuilds, at most |
  | --- | --- |
  | the record pass, once per surface kind per ranking | m |
  | one `ranking.diagnostics.<op>(...)` or `ranking.sensitivity.<op>(...)` | 2m |
  | `ranking.diagnostics.planned_refits()` | m |
  | `ranking.validate()` | 2m |
  | `ranking.assess()` (validation, diagnostics and sensitivity surfaces) | 6m |
  | `ranking.replayability` | m |

  The count does not depend on the number of operations. A DR-TMLE fit with a companion counts
  once per rebuild (its companion is rebuilt with it).
- **The cost at R0** (rebuild 0.10 to 0.20 s, `p25`). `R0-rank100`: `validate()` makes at most
  m + 2m = 300 rebuilds, 30 to 60 s; `assess()` makes at most 2m + 6m = 800, 80 to 160 s.
  `R0-rank20`: `assess()` makes at most 160 rebuilds of a 0.30 GB design, 15 to 25 s. These
  figures are the composer overhead: the rebuilds and the one-candidate-at-a-time visiting. The
  operations' own work (validation, diagnostics, sensitivity searches) is the same with or
  without kept fits and adds to the report wall, as it does at the pin, so the line bounds the
  overhead, not the whole report wall (restated 2026-12-10, see "Rerun cells that confirm the
  fix").
- **Rule for the implementer:** no attribute of a composer, no record and no cached report may
  hold a rebuilt `TMLEResult` or a design. Tests 2 and 4 enforce it. A per-candidate report that
  a combined report holds (`CandidateReports`) must keep only what it reads. The implementer
  greps the report dataclasses of the default `validate()` and `assess()` batteries for a
  `result` or `fit` field, and the reference walk over the ranking's own `assessment_cache`
  (test 2) catches what the grep misses. The implementer also checks `DiagnosticsFacade` and
  `SensitivityFacade` for memos that an operation reads and that are kept outside
  `assessment_cache`. A rebuilt fit gets a fresh facade, so such a memo is recomputed on each
  access: either move it under `assessment_cache` or show with the timing cells that
  recomputing it is cheap.

### 3. Other `kept_fits` readers

`git grep kept_fits` at the pin lists `assessment.py:2762` and `:6337`, handled in change 2,
`_exposure_ranking_assessment.py:124`, which the record cache replaces, and these tests:
`_capability_sweep_support.py:3629-3631` (kept working by `__post_init__`) and
`test_refute_sampled.py:928` (reads the mapping). The field keeps its name, so neither changes.
The other test hits (`test_keep_learners*.py`, `test_underflow_rerun.py`) are the words "kept
fits" in test names, not the field.

## Tests

The new tests go in `tests/unit/test_rank_exposures_retention.py`, which already holds the
`tracemalloc` and weak-reference machinery (`_tracked`, `retained`). Linear learners, no
cross-fitting unless stated, as the existing tests use.

A shared helper `_same_fit(a, b)` compares two `TMLEResult`s field by field: arrays by dtype,
shape, flags and bytes, dataclasses and mappings recursively, and `assessment_cache` by
identity. The dataclass `==` cannot be used on a `TMLEResult`: the arrays inside `estimates` and
`repeats` make it ambiguous, and `assessment_cache` is a compared field.

1. **Memory grows at most linearly in m (the regression test).** Use the existing
   `test_without_kept_fits_the_result_holds_little` frame: n = 5,000, base covariate `W`, binary
   candidates. A module-scoped fixture warms up once and measures, each with `tracemalloc`:
   R(m), the bytes retained with the result alive after `gc.collect()`, and P(m), the peak
   during the call, both net of the influence curves, for `keep_fits=True` at m = 8 and 32, and
   R_nokeep(32). Assert:
   - R(32)/R(8) <= 5 and P(32)/P(8) <= 5. Any cost linear in m with a non-negative intercept
     gives at most 4. After the fix, R is the store (m + 1 columns) plus m x c vectors, with c
     the per-candidate overhead: at c = 14, (33 + 448)/(9 + 112) = 4.0.
   - A fixed absolute bound: R(32) - R_nokeep(32) <= store bytes + 32 x 30 x 8n, where store
     bytes are 8n x 33. The 30 vectors per candidate are a constant, not read from the result.
     At the pin `p24` measured R(32) = 60.1 MB at n = 5,000, of which 32 designs of 32 columns
     are 41 MB and the curves 1.3 MB. That leaves c of about 14 vectors per candidate, so the
     bound has twice the measured overhead, and a design leaked into each kept fit (32 more
     vectors per candidate) exceeds it.
2. **The strip is complete (reference walk).** A recursive walker over dataclass fields, dicts,
   tuples, lists, `__dict__`, `__slots__` and else `gc.get_referents`, as `p23` does. Run it
   over every stripped fit (the objects inside `_KeptFits`) for each `FIXTURES` template, plus
   cross-fitted TMLE (with `q_bounds`), CTMLE `strategy="derivative"` with and without
   cross-fitting, and DR-TMLE with an `evaluation=` companion. Assert:
   - no reachable ndarray has `ndim >= 2`, `shape[0]` equal to n or to the companion's row
     count, and `shape[1]` greater than the number of treatment levels, except an allow-list
     named by attribute (`absolute_score_weights`, `propensity.values`,
     `treatment_partner.values`, `gr1`, `gr2`, `qr`), each checked to have exactly as many
     columns as treatment levels;
   - no reachable ndarray shares memory with a store column (`np.shares_memory`);
   - every reachable `CausalData` has `covariates.shape == (0, 0)`;
   - the walk visits the companion (a nonzero witness that it reaches the deep paths: on the
     DR-TMLE companion fixture it must find exactly one stripped companion `CausalData`, at both
     paths).
   Then run `ranking.validate()`, `ranking.assess()` and `ranking.sensitivity.bound(...)`, and run
   the walk again over every stripped fit's `assessment_cache` and over the ranking's own
   `assessment_cache`. No reachable `TMLEResult` may have a non-empty design either.
   Deliberate-mutation control: monkeypatch `_without_design` so that it leaves the companion
   alone, and assert that the walk on the companion fixture fails.
3. **Deliberate-mutation controls for test 1.** Each reuses the fixture's baseline, and each
   wraps its patch in `try`/`finally`, so that it is undone before the next test.
   - The fix reverted: monkeypatch `_without_design` to the identity, so that every kept fit
     keeps its own design. Measure R at m = 8 and 32 and assert that R(32)/R(8) > 5 (expected
     about 7.8, as `p24` measured 8.1 at the pin) and that the absolute bound fails.
   - The pre-pass retention restored: wrap `_CovariateStore.add` so that it also appends each
     prepared design to a module-level list, cleared in the `finally` block. Measure P at
     m = 8 and 32 and assert that P(32)/P(8) > 5, and that `_tracked(keep_fits=True)` sees
     prepared data alive at the first fit.
4. **No design outlives its use.** Extend `_tracked` with a `keep_fits=True` mode that also
   records weak references to every array `_CovariateStore.design` returns. Assert that, with
   the result alive, no prepared or rebuilt design is alive after the call; that after
   `ranking.validate()`, `ranking.diagnostics.score_equations()`, one sensitivity analysis and
   `ranking.assess()`, none is alive while the returned reports are held; and that at each fit
   at most the design handed to it is alive. Each candidate's data is prepared exactly once
   under both settings (count `TMLE._prepare` calls: m, not 2m). The existing control
   (`test_holding_a_dataset_or_a_fit_is_caught`) gains a `keep_fits=True` case in which a
   composer keeps its rebuilt facades, and that case must fail.
5. **The rebuild bound (change 2).** Count calls to `_CovariateStore.design` on the `"plain"`
   fixture (m = 3) and on a 5-candidate frame, on a fresh ranking. Assert each row of the bound
   table: a first `ranking.diagnostics.score_equations()` at most m + 2m, a second one at most 2m,
   `ranking.validate()` at most 2m once the records exist, `ranking.assess()` at most 6m, and
   `ranking.diagnostics.planned_refits()` at most m. Then:
   - Equivalence: monkeypatch `_CandidateFacade._run_all` and the validation pass back to the
     operation-major base implementation (the pin's order, with an `_interpreted` that rebuilds
     per candidate) and assert that `assess()` returns the same rows: status, detail,
     arguments, refusal and the packed report bytes.
   - Deliberate-mutation control: under that same patch, assert that the count of `assess()`
     exceeds 6m. If it does not, the count cannot see an operation-major regression.
   - Refusal order witness: patch two candidates' facades so that the second candidate refuses
     operation B and the third refuses operation A, with A declared before B. Assert that the
     composed call raises A's refusal naming the third candidate, as the pin does, and that no
     operation ran on any candidate when the refusal comes from the gate pass.
6. **Bit-identity.**
   - `test_both_settings_report_the_same_thing` already compares the entry bytes, the influence
     curves, the frame and the summary between the two settings over the six fixtures. Keep it.
   - Add `test_a_kept_fit_is_the_fit_of_its_prepared_data`. For each fixture and candidate,
     build the reference with `TMLE._prepare(...)` and a fresh engine's `fit(...)`, outside
     `rank_exposures`. Assert `_same_fit(ranking.fits[c], reference)`, except
     `assessment_cache`, which in particular asserts that `data.covariates` matches the
     reference design byte for byte, in dtype, shape and contiguity flags, with the same
     `covariate_names`, and that `provenance.data_fingerprint` is equal.
   - A nonzero witness for the byte guard: monkeypatch `TMLE._prepare` to flip the sign of one
     zero in one shared column for one candidate (`0.0` to `-0.0`, which a float comparison would
     accept), and assert that `rank_exposures` raises the guard's `RuntimeError`. A second case
     changes a NaN payload in a frame whose covariate encodes missing values as NaN, if
     `_prepare` lets such a value through; otherwise the sign case alone is the witness.
   - One-off, recorded in the PR body and not as a test: run the six fixtures and
     `p08_many_candidates.py 20000 20 25 50` on `6547af18` and on the branch, and compare the
     `_entries` bytes. They must be equal.
7. **Read semantics.** `_same_fit(ranking.fits[c], ranking.fits[c])` holds, and
   `ranking.fits[c] is not ranking.fits[c]`. Writing to `ranking.fits[c].data.covariates` does
   not change the next access, so the store cannot be corrupted through a rebuilt design.
   `list(ranking.fits)`, `len`, `in`, `keys()`, `ranking.fits == ranking.fits` and
   `ranking == dataclasses.replace(ranking)` make no call to `_CovariateStore.design`. The
   assessment cache persists across accesses: a second
   `ranking.fits[c].diagnostics.score_equations()` is a cache hit. `dataclasses.replace(ranking,
   kept_fits={name: full fit, ...})` gives a `_KeptFits`. The `keep_fits=False` refusal tests are
   unchanged.
8. **Pickling.** `pickle.loads(pickle.dumps(ranking))` and `copy.deepcopy(ranking)` each give a
   ranking whose store columns are read-only and whose `fits[c]` passes `_same_fit` against the
   original's `fits[c]`, except `assessment_cache`. The pickle is smaller than the store plus
   m x 30 x 8n bytes, which a pickle that wrote one design per candidate would exceed.
9. **Warnings.** `test_the_user_sees_each_warning_as_often_under_both_settings` and
   `test_the_fits_recorded_warnings_are_unchanged` stay. Delete
   `test_a_second_preparation_that_shows_its_warnings_is_caught`: it monkeypatches `muted`,
   which no longer exists, and test 4's preparation count (m, not 2m) now catches a second
   preparation directly.
10. Update the existing tests that build `ExposureRankingResult(..., kept_fits=...)` directly
    (`git grep -n kept_fits tests`) only where they relied on the mapping being a plain `dict`.

**Run time.** `p24` timed `tracemalloc` runs at n = 5,000: 0.74 s at m = 8 and 4.0 s at m = 32
(about 0.3 and 1.3 s without `tracemalloc`). The fixture of test 1 (m = 8, 32 and
R_nokeep(32)) takes about 9 s, the two controls about 4.7 s each, tests 2 and 4 to 9 about 10 s
at n = 160 to 400, and test 5 about 5 s. That is about 35 s in all, against rev 1's optimistic
20 s. Mark the module `pytestmark = pytest.mark.xdist_group("rank-exposures-retention")`, so that
under `--dist loadgroup` the fixture is computed once and the controls share it. Record the new
durations in `tests/ci-durations.json` from the run, and check the module's group against
`tests/ci-budget.json` (`unit_seconds` 1500). The module imports no study code, so it joins no
tier list.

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
  one candidate's covariates while it is in use; `validate()` and `assess()` hold one candidate
  at a time. Give the R0 figure (100,000 rows, 100 covariates and 100 candidates: about 2 to
  2.6 GB above the data by default, about 1 GB with `keep_fits=False`) once the rerun has
  measured it. Keep the `keep_fits=False` paragraph and delete "prepared a second time".
- `docs/user-guide/run-time-and-memory.md`, "Kept fits" (`:85-88`): the same cost in one
  sentence, with a link.
- `docs/technical-reference/validation-methods.md`, exposure ranking (`:5650-5660, 5668-5679`):
  the store, the byte guard, the rebuild on read (with the companion), the bit-identity
  guarantee and its test, the per-candidate assessment cache, and the two-pass composition with
  its rebuild bound. Delete "Each candidate's data is prepared a second time".
- `docs/architecture-invariants.md` (`:687-693`): add the cross-module constraint. An
  exposure-ranking composer holds one candidate's fit at a time, caches only records, never a
  facade or a fit, and rebuilds each candidate at most twice per composed call (once to gate,
  once to run), plus once per ranking for the records. No report a candidate operation returns
  may hold that candidate's fit. Name tests 2, 4 and 5.
- `docs/technical-reference/scope-and-refusals.md` (`:693-696`): check the wording. The refusal
  itself is unchanged.
- Docstrings: `rank_exposures` (`keep_fits`), `ExposureRankingResult` (`kept_fits`, `fits`),
  `_KeptFits`. Follow `.claude/rules/docstrings.md`.
- No `docs/api/` page and no `tests/docs_map.py` entry: no public name and no module is added.
- A release-notes entry: the bug fix, and the one behavior change (`fits[c]` returns a new
  object on each access). No API section entry.
- Before the PR: `python -m tests.docs_impact --worktree --body-file <draft body>`, then
  `nox -s docs`.

## Rerun cells that confirm the fix

Run from the harness directory on the PR branch: `python -m harness cell
../../rows/X160/probes/scale/<cell>.json --out <scratch>`, under the section 4 environment rules.
Add a route option `report: "validate" | "assess"` to `x160_routes.py:rank`, which calls
`ranking.validate()` or `ranking.assess()` in the report stage, and record the report-stage
wall time and peak.

**Standalone wall** (added 2026-12-10). The report wall includes each operation's own work,
which kept fits do not change. To separate it, the route's `measure` stage rebuilds the
candidates at positions 0, m/4, m/2, 3m/4 and m - 1 and times `fit.validate()` (or
`fit.assess(include_refits=False)`) on each one alone; the mean of the five is the standalone
wall. Composer overhead = report wall - m x standalone wall. The route also counts the designs
built in the report stage (`report_design_builds`), and the harness records the RSS at the start
of the report stage (`report_start_rss`, the fit's retained level). The report wall is still shown
against the old line `report wall < max(60 s, 0.5 x fit wall)` as information only.

| cell | before (pin) | expected after | confirms |
| --- | --- | --- | --- |
| `R0-rank100` (default) | memory_budget stop at 13.98 GB | completes; peak 2.7 to 3.3 GB RSS; judged by the section 4 lines: at most 3 GB and at most 8 designs (2.78 GB) above the data; `to_frame` bytes equal to `R0-rank100-nokeep`'s | the blocker is gone |
| `R0-rank20` (default) | 6.57 GB, 20.9 designs | about 1.6 to 1.9 GB (frame 0.70 + store 0.30 + live design and transient 0.27 + 20 x about 11 MB + 0.1) | the 20-candidate major is gone |
| `R0-rank100-nokeep` | 1.34 GB, 842 s | about 1.7 GB; fit wall down by about 100 to 130 s | no regression of the opt-out |
| `R0-rank20-nokeep` | 0.97 GB | about 1.25 GB | same |
| `R0-rank20-validate` (new) | 96.7 s report wall vs old line 84.6 s; peak 1.33 GB (on #1114) | composer overhead < max(60 s, 0.5 x fit wall), where composer overhead = report wall - m x standalone wall; at most 3m design builds in the report stage (m records + 2m visits); report-stage peak at most the fit's retained level + 2 designs | the composers visit one candidate at a time |
| `R0-rank100-validate` (new) | 530 s vs old line 564 s; peak 2.64 GB (on #1114) | composer overhead < max(60 s, 0.5 x fit wall), expected 30 to 60 s; at most 3m design builds; peak as above | same, at m = 100 |
| `R0-rank100-assess` (new, `include_refits=False`) | 624 s vs old line 587 s; peak 5.61 GB vs about 3.40 GB (on #1114) | composer overhead < max(60 s, 0.5 x fit wall), expected 80 to 160 s; at most 8m design builds (2m records + 6m visits); peak as above | the 6m bound holds at R0 |
| `R0-rank20-assess` (new in pass 3) | probe on #1127: report 102 s, peak 1.29 GB | as `R0-rank100-assess` (at most 8m builds; overhead row; memory rows M1 to M3) | the m-scaling witness for assess (M3) |
| `R1-rank20` (default) | not yet run | peak above data at most 3 GB; estimates equal to `R1-rank20-nokeep` | the same at R1 (CatBoost) |
| `R1-rank100` (new: `R1-rank100-nokeep` with `keep_fits` left at the default) | not run | completes under 12 GB; above data at most 3 GB | the row's many-candidates focus at R1 |

`R1-rank100` runs 100 CatBoost fits and may pass the session limits. If it cannot run, report it
as extrapolated from `R1-rank20` and `R0-rank100` under the README section 4 rule, and say so in
the PR body.

Also rerun `p08_many_candidates.py 20000 20 25 50 100`. Expected: keep_fits=True peak above base
at about keep_fits=False + a store of about 19 MB + m x 1.8 MB, which is about 0.3 GB at m = 100
instead of 2.2 GB. The doubling factor should fall from 2.7 to 3.1 to about 2.

## Decision for Eric

**What should `ranking.fits` be, and what should `keep_fits` default to, once kept fits share one
covariate store?** This plan implements A; the notes say what changes under B or C.

- **A (recommended, and what this plan builds).** `keep_fits=True` stays the default, and `fits`
  stays a read-only mapping that rebuilds a candidate's fit on each access (a new object each
  time, one design while it is held; iterating the names is free). Every candidate's checks
  remain available by default, at about 3 GB at R0 with 100 candidates, and the docs and
  notebook code that reads `ranking.fits[name]` keeps working.
- **B.** `keep_fits=True` stays the default, but the `fits` property is replaced by a method,
  `ranking.fit(candidate)`. The call makes the rebuild explicit and discourages
  `list(ranking.fits.values())`, which costs m designs. *What changes against this plan:* the
  store, the strip, `_KeptFits`, the `kept_fits` field, the composers and tests 1 to 6 and 8 are
  unchanged, since they read `kept_fits` directly. Test 7 tests `fit(c)` instead of
  `fits[c]` and `fits` membership. Every docs page and notebook that reads `fits[...]` changes,
  and so do the strings that name it: `_summary/vocabulary.py:4276`, the redirect alternatives
  at `_exposure_ranking_assessment.py:511, 520`, the class docstrings that say
  `result.fits[candidate]`, and the `KEEP_FITS_REFUSAL` wording. The release notes gain an API
  entry for the removed property, with no alias, per `CLAUDE.md`.
- **C.** Default `keep_fits=False`, with the store for the opt-in. This gives the smallest
  default memory (about 1.7 GB at R0 on the unified path), but a default run then has no
  diagnostics, sensitivity, `validate()` or `assess()` on its candidates. *What changes against
  this plan:* the storage fix, the composers and every test above are still needed for the
  opt-in; tests that rely on the default pass `keep_fits=True` explicitly. The `R0-rank100`
  and `R0-rank20` cells then measure the opt-out, so the opt-in cells are renamed and added as
  `-keep`. The docs and the `ranking-exposures` notebook pass `keep_fits=True` wherever they read
  `fits`. The release notes gain an entry for the changed default.

Recommendation: A. It keeps the checks by default at a linear cost inside section 4, and the
cost of holding every fit at once is stated where `fits` is documented.

## Review-1 dispositions

All eleven items are accepted. None is rebutted; two are extended past the review's ask.

| item | disposition | change in rev 2 |
| --- | --- | --- |
| M1 rebuild count in composed operations | accepted, extended | Change 2 rewritten: a gate pass and an execution pass over the candidates, one rebuilt fit at a time, with interpretation inside the execution pass; argument-independent records on `_KeptFits`, since `ranking.diagnostics` builds a new composer on each access (`exposure_ranking.py:468, 479`), which the review did not note. Bound table: 2m per composed call, 6m per `assess()`, whatever the number of operations, which is tighter than the review's 2m per operation. Test 5 counts rebuilds, with an equivalence check, an operation-major control and a refusal-order witness. Cells `R0-rank20-validate`, `R0-rank100-validate` and `R0-rank100-assess` added. The zero-stride gate fallback is rejected unless `R0-rank100-assess` fails. |
| M2 strip completeness and circular bound | accepted, extended | `p23` walked kept fits for every fixture, cross-fitted TMLE, CTMLE derivative (with and without cross-fitting) and DR-TMLE with a companion. `estimator`, CTMLE derivative and cross-fitting hold no second design; CTMLE `_Selector` never reaches a ranking (selector strategies and `"oat"` are refused). The DR-TMLE `evaluation=` companion is a real second per-candidate design, so the strip and the store now cover it (change 1, "What the strip covers"). Test 2 is the reference walk, also over the assessment caches, with a companion-mutation control. Test 1's absolute bound uses a fixed 30 vectors per candidate. |
| m1 byte equality guard | accepted | `add` compares unsigned-integer views of the bytes; test 6's witness flips `0.0` to `-0.0`. |
| m2 learner transient in the peak | accepted | The 0.64 GB transient is counted: 2.0 to 2.6 GB above the data, 2.7 to 3.3 GB RSS; `R0-rank100` is judged by the 3 GB and 8-design lines. |
| m3 unified `keep_fits=False` path | accepted | One code path; the `muted()` branch, `muted` itself and `test_muted_records_and_does_not_show` deleted; `test_a_second_preparation_that_shows_its_warnings_is_caught` deleted, replaced by test 4's preparation count; the docs sentence deleted. |
| m4 private mapping, keep `kept_fits` | accepted | `kept_fits` keeps its name, type and comparison; `_KeptFits` is private; `__post_init__` turns a plain mapping into a `_KeptFits`, so `_capability_sweep_support.py:3629-3631` keeps working. No public-name list, `docs/api/` or API release-notes edit. |
| m5 `Mapping.__eq__` and other rebuild-all methods | accepted | `_KeptFits` overrides `__eq__` and `__contains__`; test 7 counts `design` calls for iteration, `len`, `in`, `keys()` and `==`. |
| m6 equality in the read test | accepted | `_same_fit` compares field by field by bytes, with `assessment_cache` by identity; tests 6 to 8 use it. |
| m7 control margin, n and test time | accepted | n = 5,000 (`p24`: pin ratio 8.1, against at most 4.0 after the fix); module fixture shared by the controls under one `xdist_group`; `finally` cleanup; time re-estimated at about 35 s from `p24`. |
| m8 pickle round trip | accepted | `_CovariateStore.__setstate__` re-freezes the columns; test 8 covers `pickle` and `deepcopy`, with bit identity and a size bound. |
| m9 docs | accepted | No public `KeptFits`, so no `docs/api/` or `docs_map` entry; the invariants paragraph states the rebuild bound; `R1-rank100` may be reported as extrapolated; the notebook's slow test stays in the run list. |

Also corrected in rev 2: the `kept_fits` read in `assessment.py` is in `_interpreted` at `:6337`,
not `_combined_item` at `:6357`.

Left open: Eric's decision (A, B or C). The rebuild cost per access (0.10 to 0.20 s at R0) is
measured on a synthetic gather (`p25`), not inside a run. The report-stage cells measure it in
place, through the standalone wall and the design-build count, and the zero-stride gate fallback
stays in reserve if `R0-rank100-assess` misses its composer-overhead line.

## Rev 3 (2026-12-10): first reruns and the restated report line

The first confirmation reruns on #1114 (plans #1535, `records/F2-table.md`) passed every memory
and completion line except two report-stage rows, and failed the old report-wall line twice:

- `R0-rank20-validate`: report wall 96.7 s against max(60 s, 0.5 x 169.2 s) = 84.6 s. FAIL as
  recorded.
- `R0-rank100-assess`: report wall 624 s against 0.5 x 1,173 s = 587 s, FAIL as recorded; and
  report-stage peak 5.61 GB against the fit's retained level (2.83 GB) + 2 designs, about
  3.40 GB, FAIL as recorded.
- `R0-rank100-validate` passed (530 s against 564 s; peak 2.64 GB).

The peak was a real defect: freeing each rebuilt design (at most 32 MB each, so mmapped) raised
glibc's mmap threshold, later arrays came from the heap, and the retained reports pinned the
freed pages. Two reference cycles (scipy's `brentq` wrapper in `_robustness_values` and
`tipping_gamma`'s recursive `refine`) also kept a fit alive until the cycle collector ran.
cleverly-tmle #1127 fixes both (trims the heap after each visit, collects a cycle-held fit
first, and passes the fit to `brentq` by argument). A probe on #1127 gives `R0-rank20-assess` a
report peak of 1.29 GB (2.19 GB before) and report wall 102 s (120 s before).

The wall rows failed for a different reason: the old line compares the whole report wall,
including each operation's own work, with half the fit wall, and the operations' own work is the
same with or without kept fits. Review 3 (Opus, 2026-12-10) restated the three report rows as
composer overhead with design-build counts, keeping the memory line. This restatement was made
after the results above were seen; those FAIL rows stay recorded as they are, and the rerun on
#1127 is judged on the restated rows, with the old wall line shown as information.

## Rev 4 (2026-12-10): pass 2, the cache-read standalone, and the memory rows

Pass 2 on #1127 (plans #1546, `records/F2b-table.md`), recorded as run:

| cell | report wall | report peak | report_start_rss | builds | standalone mean (invalid) | fit wall |
| --- | --- | --- | --- | --- | --- | --- |
| `R0-rank20-validate` | 94.1 s | 1.336 GB | 1.002 GB | 60 (3m) | 0.0042 s | 153.5 s |
| `R0-rank100-validate` | 474.8 s | 2.590 GB | 2.195 GB | 300 (3m) | 0.0048 s | 944.8 s |
| `R0-rank100-assess` | 547.9 s | 2.901 GB | 2.196 GB | 800 (8m) | 0.0123 s | 974.0 s |

Design builds pass in all three. Memory (+2 designs = 0.57 GB) passes for the two validate cells
and FAILS as recorded for `R0-rank100-assess` (0.705 GB above report_start, 0.135 GB over).

**The standalone wall could not be judged.** Each rebuilt fit shares its kept fit's
`assessment_cache` (`exposure_ranking.py` `_map_designs`), which the report had just filled, so
the timed call read the cache. A probe at n = 20,000, m = 4: the operation on a rebuilt fit took
0.80 s before any report and 0.84 to 0.86 s on a fresh, empty cache after it, against 0.0006 s
from the filled cache. A profile at n = 20,000, m = 20 put 18.7 s of a 20.65 s report in the
nuisance weight-calibration draws (the operation's own work), 1.1 s in design rebuilds and 0.5 s
in records. The route now gives each standalone pick a fresh cache (review 4, Opus, 2026-12-10).
The composer-overhead row is unchanged and is judged on pass 3.

**What assess holds across candidates.** Review 4 found that after `ranking.assess()` each kept
fit's cache holds that candidate's `sensitivity.elements` (about 4 n-vectors; about 6 to 10
n-vectors per candidate in all, against 0.35 for validate). The cache has no default budget and
lives with the ranking: about 0.3 GB at R0 (n = 100,000, m = 100), which is why assess exceeded
"+2 designs" and validate did not. It is neither a fit nor a design, so the rule for the
implementer holds, but the +2 designs row did not count it. The row is restated with that term
stated and bounded, not dropped (review 4 rejected "standalone peak + 1 design + margin" as
hiding a term that grows with m):

- **M1, one candidate at a time:** `stage_peaks.report - report_start_rss <= max(rss_deltas) +
  design_bytes + R_end + 0.10 GB`, with `R_end = report_end_rss - report_start_rss`.
- **M2, only per-candidate answers are kept:** `R_end <= cache_bytes + 0.05 GB`;
  `cache_bytes / m <= k x 8n` bytes, k = 1 for validate and k = 6 for assess (review 4's bounds). The n =
  10,000, m = 4 smoke of the route gave 491 KB per candidate for assess, 6.1 n-vectors, which
  includes the answers' fixed-size parts; the row is judged at R0 (n = 100,000) as written, and
  is not adjusted after pass 3. `cache_fits = 0` and `cache_designs = 0`.
- **M3, slope in m:** `(stage_peaks.report - report_start_rss)` at m = 100 minus the same at
  m = 20 `<= 80 x cache_bytes(m = 100) / 100 + 0.10 GB`, per operation (validate and assess).

`live_peaks` (tracemalloc, Python allocations only) is shown beside `rss_deltas` as information.
Pass 2's measure-stage RSS peaks (up to 3.23 GB) sit above its report peaks because the measure
stage starts from the RSS the report leaves plus one rebuilt design; `report_end_rss` checks
this. Whether an unbudgeted per-candidate cache of assess answers is accepted is a decision for
Eric (card from the X160 thread); if it is not, the change goes in the composer (file those
answers evictable, or under a budget), not in these rows. These rows were written after pass 2
was seen; the pass 2 FAIL stays recorded as it is.

## Pass 3 verdict (2026-12-10, plans #1551)

All four cells pass every Rev 4 line (n = 100,000, design 0.285 GB):

| cell | builds (limit) | overhead s (limit) | M1 GB (limit) | R_end GB (limit) | cache per candidate (limit) |
|---|---|---|---|---|---|
| rank20-validate | 60 (60) | 21.6 (91.6) | 0.334 (0.436) | -0.056 (0.051) | 33 KB (0.8 MB) |
| rank20-assess | 160 (160) | 23.7 (80.8) | 0.337 (0.523) | 0.034 (0.132) | 4.09 MB (4.8 MB) |
| rank100-validate | 300 (300) | 30.9 (479.3) | 0.393 (0.433) | -0.076 (0.053) | 33 KB (0.8 MB) |
| rank100-assess | 800 (800) | 61.3 (462.0) | 0.696 (0.844) | 0.336 (0.459) | 4.09 MB (4.8 MB) |

`cache_fits = 0` and `cache_designs = 0` in every cell. M3 (slope in m): validate 0.059 GB
(limit 0.103), assess 0.358 GB (limit 0.427). Standalone fresh-cache walls 4.19 to 4.29 s per
candidate. Eric (2026-12-10) kept the unbudgeted per-candidate cache and asked for its cost to be
documented: cleverly-tmle #1131 states it in the ranking guide (about 4.1 MB per candidate after
`assess()` at n = 100,000, 0.41 GB at 100 candidates; the per-candidate `max_bytes` budget drops
recomputable answers without changing a result). Fix row 1i is removed and X160 closes.
