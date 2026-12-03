# X139 implementation review A2: the remediation commit d6cbd7b2

Reviewer: narrow re-review (Opus), 2026-12-03. Scope: `git diff d9776400 d6cbd7b2` on
`claude/project-thread-fq426a` of cleverly-tmle, checked against `impl-review-A.md` (12 findings
and the "Docs that will go stale" list), plan rev 2.2 and `evidence/pilot.txt`.

Checks run:
- Targeted tests: the nuisance tests in `test_continuous_survival_memory.py` (6 passed). The
  nuisance, overlap and BLAS tests in `test_continuous_survival_blocks.py` (5 passed). The
  formerly failing phase cell `three causes, restricted mean, cross-fitted, no block kept`, alone
  in a fresh process (passed).
- Tooling: `ruff check`, `ruff format --check` over the tree, and `mypy` (CI configuration),
  all clean.
- Scratch scripts, kept in the session scratchpad and not committed:
  - tracemalloc attribution of the nuisance window, split into before the fits, during the fits,
    and the `HazardSource.add` loop;
  - the same at the library's default `n_folds=10` with 1 to 3 causes, run against `628f4134`,
    `d9776400` and `d6cbd7b2`;
  - the `_tail_rows` block slope;
  - the q = 1 score across block sizes;
  - mutation runs of both new thread tests;
  - the doc figures, recomputed with `peak_bytes` and `_memory_shape`.

**Verdict: FIXES NEEDED.** Most findings are resolved correctly: 2, 4, 5, 7, 8, 9, 10, 11 and 12.
Finding 2 has no regression witness, which A2-5 covers. The learner lock is sound, keeps the
results bitwise, and both new thread tests have demonstrated power. The warm-up does not weaken
any assertion. The doc figures are right. Three problems remain:

- **Finding 1 is resolved only for the cells the test runs.** At the library's default
  `n_folds=10` with two or more causes, what the nuisance window adds is 1.5x to 1.9x the
  nuisance term. The new docs sentence ("bounds what a fit adds ... with one to sixty
  covariates") is therefore false at the default settings.
- **Finding 3 is not addressed at all**, though `progress.md` says that all 12 findings were.
- **The narrow cells have no tightness or mutation control.** As a result, the per-row term the
  remediation doubled has no witness.

## Resolution of the impl-review A findings

| # | finding | status |
| --- | --- | --- |
| 1 | nuisance term not an upper bound (major) | partly: holds on the tested cells, fails at default folds with several causes (A2-1). No tightness or mutation control below 20 covariates (A2-3) |
| 2 | `_tail_rows` holds three blocks | resolved: measured slope 2.0 blocks for `_tail_rows` and for `_loglik_parts` with entry (n 40,000, q 40, 1 to 8 MiB blocks). No regression test (A2-5) |
| 3 | q = 1 score not bitwise across blocks | **not addressed** (A2-2) |
| 4 | entry > time silently changes the information | resolved in `CoxHazard.fit`, and no caller in `src/` passes such rows (see below). `StratifiedNelsonAalen` still accepts them (A2-8) |
| 5 | ruff E501 | resolved: ruff check and format are clean |
| 6 | pilot not recorded | resolved: `evidence/pilot.txt`. The tolerance justification is acceptable with caveats (A2-6) |
| 7 | plan 4.6 partly tested | resolved: warnings in job order at `n_jobs` 1 and 3, with records bitwise. A mutation that drops the per-job recorder fails it 3 of 3 times. Inner labels are not compared directly (nit inside A2-7) |
| 8 | user learners run concurrently | resolved: user jobs hold `_LEARNER_LOCK`, and the docs and docstring were updated. The treatment branch is untested (A2-4) |
| 9 | ties fixture | resolved: the shift now applies in `_entry_sets` only |
| 10 | stale docstrings and comments | resolved, though one stale docstring remains (A2-7) |
| 11 | witness assumes a BLAS pool | resolved: skips when `blas()` is empty |
| 12 | no fit-level calendar-entry assertion | resolved: `CASES["calendar entry"]` compares hazards, coefficients and jumps at both block settings |

### Point checks requested

**1. Nuisance measurement.** `grown = peaks["nuisance"] - inputs` is sound in the direction the
upper-bound assertion needs:
- the window's peak covers everything from `_initial` to `InitialHazards`;
- `inputs` is the *current* traced size at the first `engine.for_blocks` call, which the engine
  makes only once (`engine.py:1600`).

So `grown` can only over-state what the fits and the `add` loop allocate, and `grown <= term` is
not gamed. `peak <= predicted` on the whole phase is still asserted, so `inputs` is covered by
`fixed`. Two small accounting points:
- `kept` (`_memory.py:395`) re-counts each hazard's `(2, n)` scales and the propensities and fold
  labels, which `fixed` already counts (`_memory.py:514`). That double count is harmless
  over-refusal of about `16 (J + 1) n + 32 n` bytes.
- The per-row comment at `_memory.py:384-389` names entries, entry orders and positions, which the
  continuous-survival engine never has. That is slack, not a defect.

At the test's cells, the measured fit growth over the term is:

| p | terms | cross-fit | fits / term | `add` loop / term |
| --- | --- | --- | --- | --- |
| 1 | treatment | no | 0.51 | 0.29 |
| 1 | main | no | 0.54 | 0.26 |
| 8 | interaction | no | 0.72 | 0.10 |
| 60 | interaction | no | 0.82 | 0.02 |
| 20 | interaction | 3 folds | 0.83 | 0.12 |

Most of impl-review A's narrow-cell shortfall was the first fit's one-time allocations, which the
warm-up now removes. The rest of the bound comes from doubling the per-row term from 12 to 24
vectors. The mutation controls are real at p 20 and 60: dropping `COX_FIT n d` falls below
`grown`. Below 20 there is none, which is A2-3.

**2. `_LEARNER_LOCK` in the nuisance jobs** (`engine.py:1576-1593`):
- **Classification.** It matches the walk's: exact `CoxHazard` and `StratifiedNelsonAalen` are
  shipped, and anything else, including a user subclass, is foreign. A subclass is locked
  needlessly, because `cox._clone` turns it back into the base class. That costs speed, not
  correctness. `seed_unset` keeps the type (checked). Every user `treatment_learner` is locked,
  and the default logistic selection is not.
- **Deadlock.** None in the shipped paths. The RLock is held only around one job, and nothing
  inside a job waits on another thread that takes the lock. The one way to deadlock is a user
  learner whose `fit` runs a nested `ContinuousSurvivalTMLE(n_jobs > 1)` with a foreign learner:
  the nested worker threads would wait on the outer holder. That case is exotic, and the walk's
  existing lock has the same property (nit in A2-7).
- **Determinism.** The lock only serializes. Results are committed by job index, and the test
  checks `n_jobs` 3 against 1 bitwise.
- **Test power.** The `locked=False` parametrization is a real mutation control: it observed an
  overlap 12 times out of 12 under 6-way pytest-xdist load. Swapping the classification for one
  library fails it. The warnings test fails 3 times out of 3 when `_chunked.recording` is replaced
  by a no-op, which sends job warnings to the caller in completion order. Completion order does
  differ from job order in that fixture.

**3. `CoxHazard.fit` refusal.** The callers that pass entry are `select_hazard`, called from
`_longitudinal_nuisance.fit_hazard`, and the private weight seam. The container enforces
`stops >= starts`, and only a unit's last row may have zero length. A visit tied with a death is
dropped (`_longitudinal_data.py:234-299`), so `seg.stop >= seg.entry`. The shifted cases are
safe:
- **Visit model** (`longitudinal.py:1023`): `stop - delta` applies only to death rows, which
  have `stop > entry`. Both are observed times, so `stop - entry >= 2 delta`.
- **Censoring model** (`longitudinal.py:1038-1044`): it shifts the entry by the same `delta`.

No legitimate row is refused. The survival engine passes no entry.

**4. The warm-up in `_measure`** fits about 400 rows on the same estimator before tracing starts.
The estimator keeps no state from a fit: `engine.py` stores nothing on `self`, and `src` has no
`lru_cache`. So the warm-up hides only process-level one-time allocations, such as lazy imports
and module caches. Those belong to no phase. The warm-up's result is dropped before `base` is
read. No memory assertion is weakened. The warm-up is skipped on a `CleverlyError` from the
slice, which would only bring back the old first-in-process flakiness, not hide a fit's arrays.

**5. Docs figures.** Recomputed with `ContinuousSurvivalTMLE([1.0])._memory_shape(20_000, 1,
10_000, ...)` (10 folds, train 18,000, `d` 201):
- the nuisance phase is 0.196 GiB;
- the whole fit is 0.718 GiB (off-grid phase);
- the earlier `3 x 8 n q^2` term gives 16.31 GiB.

The doc's 0.2, 0.7 and 16 GiB are right. Without cross-fitting the figures are 0.212, 0.718 and
18.1 GiB. The user guide's "about 0.2 GB" is right too. The longitudinal paragraph matches
`longitudinal_peak_bytes` and `test_continuous_longitudinal.py:967` (2 and 50 covariates). The
sentence problems are in A2-1 and A2-9.

**6. Pilot tolerance** (1e-13): acceptable. See A2-6 for the caveats to record.

## Findings

### A2-1. major: the nuisance term is not an upper bound at the default fold count with several causes

Locations: `src/cleverly/survival/_memory.py:378-396` (`nuisance_bytes`) and `:509-525` (`fixed`),
`tests/unit/test_continuous_survival_memory.py:372-381` (the parametrized cells), and
`docs/technical-reference/continuous-time-survival.md:704-706`.

The test runs one cause, with no cross-fitting or with `n_folds=3`. The library defaults are
`cross_fit=True, n_folds=10`. With the test's own `_measure`, `CoxHazard("treatment")` as the
hazard and the censoring, and p 1, `grown / term` is:

| causes J | folds V | n | `grown / term` |
| --- | --- | --- | --- |
| 1 | 3 | 2,000 | 0.77 |
| 3 | 10 | 2,000 | **1.89** |
| 2 | 10 | 4,000 | **1.54** |
| 3 | 10 | 4,000 (`"main"`) | **1.59** |

A snapshot diff between the first `for_blocks` call and `InitialHazards` attributes the excess to
arrays that persist from then on and that nothing in the prediction counts:
- each fold's Cox baseline on the grid, `HazardSource.add`, then `hazard_factors`:
  `cox.py:618`, `V (J + 1) M` floats;
- each fitted model's `baseline_times_` and `baseline_jumps_` (`cox.py:556-557`).

Together that is `F8 V (J + 1) (M + 2 events)`: 1.1 MB held against a 0.65 MB term in the
J 3, V 10 cell.

The whole nuisance prediction still holds, at 0.45 to 0.48 of its value, because `fixed` has
slack at small p. But the same arrays sit under every later phase. At these default cells the
walk, final and estimates windows exceed their predictions:

| window | peak / prediction |
| --- | --- |
| walk | 1.01 to 1.025 |
| final | 1.00 to 1.006 |
| estimates | 1.02 to 1.13 |

Each excess (0.2 to 1.25 MB) is below the missing `F8 V (J + 1) (M + 2 events)` (0.8 to 1.3 MB).
That later-phase overshoot is **pre-existing**: it is the same at `628f4134` and `d9776400`.
X139 did not cause it, but the remediation's doc sentence now states a bound that fails at the
defaults.

The arrays are linear in n, so this is not an OOM risk at the 0.2 GiB scale the docs cite.
It is a guard honesty defect at default settings, and it is the same kind of claim finding 1 was
about.

Fix:
- Add `F8 * folds * (J + 1) * (M + 2 * train_size)` to `fixed` in `peak_bytes`, with a comment
  naming `HazardSource.add` and `CoxHazard.baseline_*_`. They persist through every phase, so
  they belong in `fixed`, not in the nuisance term. An upper bound on the events is
  `train_size`. With no Cox member, count the stratified tables already there instead.
- In the nuisance test, add a cell at `cross_fit=True, n_folds=10`, J 3, p 1. Subtract the
  persistent arrays from `grown` explicitly, or measure `grown` as the peak during `for_blocks`
  plus the `add` loop's transient. Do not leave them in `grown` with the term not counting them.
- Add a `"three causes, ten folds, no block kept"` fixture to `FIXTURES`, so
  `test_each_phase_stays_below_its_prediction` covers the default fold count.
- Narrow the doc sentence to what the test asserts, or keep it once the default-folds cell
  passes.

### A2-2. minor: finding 3 (q = 1 score across block sizes) is not addressed

Locations: `src/cleverly/survival/cox.py:262-270`, `tests/unit/test_cox_blocks.py:250-266`, and
`rows/X139/progress.md`, which says "all 12 findings addressed".

Neither the code, the claim nor the test changed. The test comment at `test_cox_blocks.py:264`
still says "bit for bit, at any block size". With a continuous, standardized one-column design
(n 3,000, 10 seeds), the score differs from the one-block score by up to **1.1e-13** at
`_BLOCK_BYTES` of 8, 16 or 800. NumPy's pairwise sum of the `(M, 1)` column differs from
sequential addition by 8.9e-14.

The pilot's "treatment ... loglik+score bitwise True" lines are blind to this, for the same reason
as the test: the first column is 0/1, and sums of 0/1 are exact. The production impact is nil,
because a second block appears only past about 4M event rows at q = 1.

Fix: either compute `Z[event_sum_rows, 0].sum()` in one call when `q == 1`, which gives the
reference's gather and reduction, or state the bitwise claim for q >= 2 in the test comment and
the plan. In both cases, give the `"treatment"` cell of `test_the_information_is_the_breslow_sum`
a continuous first column, for example `_design(X[:, 1:], "treatment")`, so the test can see the
difference. Correct `progress.md` as well.

### A2-3. minor: no tightness and no mutation control below 20 covariates

Location: `tests/unit/test_continuous_survival_memory.py:406-418`.

At p 1 and 8, the only assertion is `grown <= term`, and `grown` is 0.51 to 0.72 of the term.
The remediation doubled the per-row term from `12 F8 n` to `24 F8 n` (`_memory.py:389`). With no
witness on it:
- a regression that doubles what a narrow fit holds passes;
- a later edit that drops the per-row term entirely also passes at p 8 (0.72 against 0.80 of the
  term without it).

At p 1, dropping it would fail (`640,000 - 384,000 = 256,000 < 326,000`), but nothing asserts
it. Impl-review A's fix list asked for a non-vacuous drop-a-term control at every cell. The plan
(A3) says `peak <= predicted <= 1.25 peak`, and the narrowed claim is not recorded in the plan.

Fix:
- At the narrow cells, assert `term - 24 * 8 * shape["train_size"] < grown`. This is a per-row
  mutation control that holds today.
- Assert a loose tightness there too, for example `term <= 2.25 * grown`.
- Amend plan A3 to say where the 25% tightness is claimed (p >= 20) and why.

### A2-4. minor: the treatment learner's lock has no test

Location: `src/cleverly/survival/engine.py:1583` and
`tests/unit/test_continuous_survival_blocks.py:671-686`.

The overlap test uses user hazard and censoring learners only. A mutation that sets
`"treatment": False` keeps every test passing. A user `treatment_learner` would then run
alongside a user hazard learner, which breaks the promise in the `n_jobs` docstring and the docs.

Fix: add a parametrization with a `treatment_learner` whose `fit` uses the same class-level
counter as `ExclusiveFit` (shared state), beside `hazard_library=[ExclusiveFit()]`. Assert no
overlap when locked and overlap under the `nullcontext` mutation.

### A2-5. nit: finding 2's fix has no regression witness

Location: `src/cleverly/survival/cox.py:186-193`.

The `del product` and `del running` lines bring `_tail_rows` and `_loglik_parts` down to 2.0
blocks, measured. That matches `COX_BLOCKS = 2`. But the only tracemalloc bound is still the loose
`3*8*n*q + 4 MiB` (`test_cox_blocks.py`), so dropping either `del` passes. Impl-review A asked for
a test.

Fix: add a test that runs `_tail_rows` at two `_BLOCK_BYTES` values (1 and 4 MiB, n 40,000,
q 40) and asserts that the traced peak grows by at most `2.2x` the block size difference.
Removing `del product` gives about 3.0x.

### A2-6. nit: record the tolerance deviation in the plan, and note where the slack is uneven

Locations: `rows/X139/evidence/pilot.txt` and plan 4.0.

The 1e-13 information tolerance is justified. Every non-calendar case reaches at most 2.4e-15,
so 1e-13 is about 40x. Calendar entry reaches 2.7e-14, but the long-double test shows that this
is the reference's own error: the candidate's error is at most 2x the reference's. A 100x
tolerance (2.4e-13) would add nothing.

Three things to record:
- The deviation from plan 4.0's 100x rule is written only in `pilot.txt`. Amend plan 4.0 with
  the same sentence.
- Calendar entry has only 3.6x headroom, with `dsyrk` on OpenBLAS. CI is Linux-only, so the risk
  is an OpenBLAS kernel change. Say that the long-double test, not this tolerance, is the precise
  check for calendar entry.
- The fit-level tolerances are much looser: rtol 1e-10, against pilot maxima of 2.9e-14 for the
  hazards (about 3,400x) and 3.1e-13 for the coefficients (about 320x). The "extra slack would
  only hide a real change" argument used for the information applies here too. Either tighten to
  about 1e-12, or state why the Newton path needs more room. Also, the pilot measured only
  production blocks, but the test runs one-row blocks as well. Add those to the pilot.

### A2-7. nit: remaining stale text and small test issues

- `src/cleverly/survival/_memory.py:474-475`: `peak_bytes`'s `n_jobs` entry still says "The
  walk's threads". It now also sets the concurrent nuisance jobs (`:525-528`).
- `tests/unit/test_continuous_survival_memory.py:440-447`: the "old" mutation control subtracts
  `nuisance_bytes(...)` without `units=n, causes=1`. It therefore subtracts a different term from
  the one `peak_bytes` added. The residual is a few hundred kB, and the assertion still holds by
  a wide margin. Pass the same keywords.
- `tests/unit/test_continuous_survival_blocks.py:725-727`: ruff's formatter split the
  assertion's message onto its own lines, which leaves the trailing comment hanging. Move the
  comment above the `assert`.
- Plan 4.6 lists the inner labels among what `n_jobs` 1 and 3 must share. The new tests compare
  records, psi and influence bitwise, which implies equal labels, but no test compares the labels
  themselves. Comparing `result.record`'s fold plan, if it is stored, would close this.
- Lock reentrancy: the `_LEARNER_LOCK` comment (`_chunked.py:71-74`) should say that the lock is
  now held across a whole user fit. A user learner that itself runs a threaded continuous-time fit
  with a foreign learner would deadlock. One sentence is enough. No code change is needed.

### A2-8. nit: the shipped `StratifiedNelsonAalen` still accepts entry > time

Location: `src/cleverly/survival/cox.py:695-742`.

`CoxHazard.fit` now refuses an entry after the follow-up time, but `StratifiedNelsonAalen.fit`
subtracts such a row from risk sets it never entered. That can give an `at_risk` of 0 or below,
and so infinite or negative jumps. `select_hazard` with a one-member stratified library passes
the row straight through. No caller in `src/` produces such rows, so this is about consistency
only.

Fix: the same `DataError` check in `StratifiedNelsonAalen.fit`, or one check in `select_hazard`
before any member fit, plus one test.

### A2-9. nit: the wording of the new Memory paragraph

Location: `docs/technical-reference/continuous-time-survival.md:638` and `:704-707`.

- `:704`: "The nuisance phase's bounds what a fit adds" is missing "prediction".
- `:706-707`: "Dropping one term from a phase's prediction falls below its peak" is not true of
  the nuisance phase below 20 covariates (A2-3). For the nuisance phase it holds only against
  `grown`, not against the peak.
- `:638`: "holds its standardized design and one row block of fixed size" does not match the
  guard and the code, which hold two `(n, q)` arrays and `COX_BLOCKS = 2` blocks. Say "two
  arrays of the design's shape and two row blocks of fixed size".
- `:706` reaches 150 characters, against the 100-column wrap of the surrounding new text. Rewrap
  it.

## Docs that were to go stale (impl-review A list)

- `continuous-time-survival.md`:
  - `:639-643`, threads, user learners and BLAS: updated and true.
  - `:686-690`, the "within 25%" sentence: rewritten, but see A2-1, A2-3 and A2-9.
  - `:741`, the `n_jobs` row: updated.
- `docs/user-guide/settings.md:157-161`: unchanged, and still true. The row says "the most
  parallel jobs the fit starts", and the sentence says that `n_jobs` does not set a model's
  inner threads. No change is needed.
- `ContinuousLongitudinalTMLE` docstrings: PR A does not thread the longitudinal nuisance fits,
  so the `n_jobs` text ("each node walk runs its row blocks") is still true. The new guard
  paragraph in `continuous-time-longitudinal.md:252-257` is accurate. Separately, the
  `longitudinal_peak_bytes` docstring (`_memory.py:736-737`) has an unreflowed break before
  "Every unit's".
- `docs/technical-reference/index.md` and `evidence.md` do not cite the replaced byte-identical
  Cox tests, so they need no change.
