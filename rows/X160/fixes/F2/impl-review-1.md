# X160-F2 implementation review 1

Branch `claude/x160-f2-keep-fits`, reviewed in the `/tmp/x160f2w` worktree against origin/main 6547af18.
This is an independent review. No code was changed.

**Verdict: ready once the minors are addressed.** There are no blockers and no majors. The fix
does what the finding asks: a kept ranking now holds one store of shared covariate columns plus
the stripped fits, and grows by about one per-row set per candidate rather than one n×(p+m)
design per candidate.

## What I verified

- **Targeted tests.** `tests/unit/test_rank_exposures_retention.py`, the edited tests in
  `test_rank_exposures.py` and the exposure-ranking rows of `test_capability_row_sweep.py`:
  54 passed in 40.5 s. The slowest setup is the memory fixture, at 12.2 s.
- **Bit-identity against the pin.** A digest script compared three configurations on the pin and
  on the branch: a plain ranking; a clustered and weighted one; and DR-TMLE with W, a categorical
  C, a constant column K and a duplicate column W2. Everything matched, 30 of 30 lines in each
  configuration. The comparison covered:
  - per-candidate covariate bytes, column names and F-order;
  - the outcome, treatment, weight and cluster digests;
  - data fingerprints, psi and influence curves;
  - `validate().to_frame()` and `assess(random_state=3, include_refits=False)`;
  - `to_frame()` and the summary.
- **No other path keeps a design.** A tracemalloc sweep at n = 5000, from m = 8 to m = 32 (ratios
  are the m = 32 value over the m = 8 value):

  | configuration | kept R (MB) | R ratio | P ratio | verdict |
  | --- | --- | --- | --- | --- |
  | branch | 4.78 → 18.98 | 3.97 | 3.93 | linear, under the bound (without = 0.28 MB, bound = 40 MB) |
  | revert A: `fits[candidate] = result` | 7.36 → 59.99 | 8.15 | 7.18 | fails |
  | revert B: the pre-pass keeps `checked.data` | — | 3.96 | 7.18 (9.50 → 68.21 MB) | fails |

  For kept results at m = 32, the pin holds 59.9 MB and the branch 20.2 MB.
- **The mutation controls fail as claimed.** I reverted both changes by hand, in scratch copies.
  - Revert A gave 16 failures. They include linear growth, no-design-outlives, and every walk,
    read, pickle and equivalence test.
  - Revert B gave 3 failures: nothing-outlives (`keep_fits=False`), no-design-outlives
    (`keep_fits=True`) and linear growth.
- **The memory test is sound in CI.**
  - It is deterministic.
  - Linear growth caps the m = 32/m = 8 ratio at 4, so the threshold of 5 leaves a real margin,
    and both reverts land at 7 or more.
  - The module is in `xdist_group("rank-exposures-retention")`, which is recorded at 80 s in
    `tests/ci-durations.json`, well under the 1500 s `unit_seconds` budget.
  - It imports no study code, so it needs no tier entry.
- **Each surface on kept and on `keep_fits=False` results.** Rebuild counts at m = 5:
  - Records-only surfaces rebuild m times.
  - Every composed diagnostic and sensitivity call rebuilds 2m times. That covers
    `omitted_confounding`, `evalue`, `support`, `learners(plan_only)`, `truncation_curve`,
    `refute` and both `run_all`s.
  - `capability`, `summary`, `summary(full)`, `to_frame`, `repr`, `==` and `pickle.dumps` rebuild
    nothing.

  These counts are within the bounds in `test_rank_exposures_retention.py:1198`. A
  `keep_fits=False` result refuses fit-backed surfaces exactly as on the pin.
- **Aliasing.**
  - A rebuilt design is a new writeable array on every read. Writing to it leaves later rebuilds
    clean; I checked this.
  - The outcome is read-only.
  - The treatment and the influence curve are shared with the stored stripped fit, as they were
    on the pin, so this is no regression.
- **Thread safety.** Four threads each made 20 rounds of `fits[...]` and `validate()` with no
  errors. The `_records` race is benign, because both writers compute the same value.
- **Pickling.** The store and the stripped fits round-trip, and `_records` is dropped and
  recomputed. This is correct.
- **Shared-test edits.**
  - Moving `test_capability_row_sweep.py` from data identity to treatment identity is the right
    weakening.
  - The `test_rank_exposures.py` refusal tests now find X2 by `treatment_name`, which is sound.
    The PR body describes these edits inaccurately; see m5.

## Findings

### m1 (minor): `keep_fits=False` peak memory rose by about 40 percent

`src/cleverly/exposure_ranking.py:1496-1500`

- **Problem.** `prepared` keeps every candidate's stripped `CausalData` until the loop ends, as
  well as the shared store. `del stripped` drops only the local name. The peak at
  `keep_fits=False` rose from 9.91 MB on the pin to 13.95 MB on the branch at m = 32, and from
  2.55 MB to 3.61 MB at m = 8. The extra is the store plus about two length-n vectors per
  candidate. At R0 scale that is roughly 160 MB.
- **Fix.** Write `for candidate in list(prepared): adjustment_set, stripped = prepared.pop(candidate)`.
  When `keep_fits=False`, also drop the store's columns once each candidate is fitted. Add a
  `keep_fits=False` peak assertion next to the nothing-outlives test, so that a regression is
  caught.

### m2 (minor): a repeated, cached composed call still costs 2m rebuilds

`src/cleverly/_exposure_ranking_assessment.py:395` (`_invoke`)

- **Problem.** On the pin, a second identical
  `ranking.sensitivity.omitted_confounding(...)` was free, because each kept fit's
  `assessment_cache` answered it. On the branch it still rebuilds every candidate twice, once in
  the gate pass and once in the run pass, before the cache answers. At R0 that is about 20-40 s
  for each repeat.
- **Fix.** In `_invoke`, cache the composed `CandidateReports` on the ranking's
  `assessment_cache`, keyed like the per-candidate caches. If that is not done here, state the
  cost in `docs/user-guide/run-time-and-memory.md`, and add a rebuild-count assertion that pins
  the chosen behaviour.

### m3 (minor): the docs omit the `keep_learners=True` caveat

`docs/user-guide/rank-exposures.md:187-198` and `docs/user-guide/run-time-and-memory.md`

- **Problem.** A learner that stores its training X, such as KNN or a Gaussian process, keeps a
  design per candidate through `keep_learners=True`. In that case the linear-growth claim does
  not hold.
- **Fix.** Add one sentence: the per-candidate figure assumes learners that do not store their
  training data, and `keep_learners=True` with such a learner keeps a design per candidate.

### m4 (minor): the rebuild bound in the invariants omits the extra visit for an arguments block

`docs/architecture-invariants.md:699`

- **Problem.** The page says "at most twice per composed call … plus once per ranking". But
  `assess` with an arguments block makes one more visit per candidate, which the technical
  reference and the `<=7m` bound in the test both account for. The R0 memory figure that the
  plan promised for `rank-exposures.md` is also still missing.
- **Fix.** Name the extra visit for an arguments block. Fill in the R0 figure, or remove the
  promise from the PR body.

### m5 (minor): the PR body misdescribes the `test_rank_exposures.py` edits

`/tmp/x160-f2-body.md:65-66`

- **Problem.** The body says the two tests "asserted that `fits[c]` returns the same object on
  every read. They now compare values." In fact they are refusal tests. They used to select the
  target fit by identity with `clean.fits["X2"]`, and they now select it by
  `data.treatment_name == "X2"`. Reviewers are being told that a weaker assertion replaced a
  stronger one, which is not what happened.
- **Fix.** Reword: "two refusal tests selected the target fit by object identity with
  `clean.fits['X2']`; a rebuilt fit is new on each read, so they now select it by treatment
  name."

### n1 (nit): two added doc lines run over 100 characters

`docs/user-guide/rank-exposures.md:191` and `docs/technical-reference/validation-methods.md:5693`

- **Fix.** Rewrap both lines.

### n2 (nit): a dead comparison in the equivalence test

`tests/unit/test_rank_exposures_retention.py:1238-1239`

- **Problem.** `lambda: _rows_of(pinned.assess()) == expected` throws the comparison away, so
  only the rebuild count is checked. The second `pinned.assess()` is then probably a cache hit,
  so line 1239 does not exercise a cold run.
- **Fix.** Capture the rows inside the lambda and assert them, or drop `== expected` from the
  lambda.

### n3 (nit): the `_KeptFits` docstring overclaims

`src/cleverly/exposure_ranking.py:549`

- **Problem.** The docstring says "writing to its design changes nothing stored". But
  `assessment_cache` is carried across to each rebuild. A user who writes to a rebuilt design and
  then runs a diagnostic stores a stale answer, and later clean rebuilds are served that answer.
- **Fix.** Write "changes no stored column; diagnostics cached on the fit are shared across
  rebuilds".

### n4 (nit): "about fifteen" columns

`docs/user-guide/rank-exposures.md:190`

- **Problem.** I measured about 14 for a TMLE fit without cross-fitting.
- **Fix.** Write "about fourteen", or keep the figure loose ("a dozen or so").

### n5 (nit): `_detached` strips inner tracebacks

`src/cleverly/_exposure_ranking_assessment.py:152`

- **Problem.** This is a deliberate trade-off, made so that an error does not pin a rebuilt fit.
  But a user debugging a per-candidate failure loses the frame where it happened.
- **Fix.** Keep the formatted traceback text in the error's notes (`add_note`) before clearing
  `__traceback__`.

### n6 (nit): the byte guard runs twice per candidate

`src/cleverly/exposure_ranking.py`: in the pre-pass `store.add`, and again in `_without_design`

- **Problem.** The guard compares the same design twice. It is cheap, but redundant.
- **Fix.** Optional: pass a flag so that `_without_design` skips a guard the pre-pass already
  passed.

## Over-engineering

Over-engineering is modest.

- The `CandidateDiagnostics.learners` override and the two-pass `_compose_report` exist so that
  the gate is resolved before any run and memory stays at one fit. Both are justified.
- Removing the `_bind_arguments` overrides in favour of `_default_candidates` is a net
  simplification.
- `_KeptFits.__eq__`, `__contains__` and `__repr__` avoiding rebuilds is worth the few lines it
  costs.

## Remediation

Branch `claude/x160-f2-keep-fits`, commits `0cf66290` (code and tests) and `f2b957f6` (docs).
The PR body `/tmp/x160-f2-body.md` was updated alongside.

| finding | fix | commit |
| --- | --- | --- |
| m1 | Under `keep_fits=False` the pre-pass keeps no store; each candidate's data is prepared a second time for its fit. Peak at m = 32 is 8.63 MB, equal to the pin (12.67 MB before). New test bounds the peak to one fit at a time; a mutation control holding the checks' data fails it. | `0cf66290`, docs `f2b957f6` |
| m2 | `_invoke` checks the run's assessment cache first and returns through `_cached`, so a repeated composed call rebuilds nothing. Test parametrized over the four composed operations: repeat costs 0 rebuilds, equal pickles, distinct copy. | `0cf66290`, docs `f2b957f6` |
| m3 | Premise does not hold: `rank_exposures` refuses `keep_learners=True`, so no fitted learner keeps a covariate copy. The docs now say so. | `f2b957f6` |
| m4 | Invariants name the extra gate visit for an arguments block and the cached repeat; the PR body drops the unbacked "Large runs" figure. | `f2b957f6`, PR body |
| m5 | PR body describes the refusal-test edits correctly. | PR body |
| n1 | Long doc lines rewrapped. | `f2b957f6` |
| n2 | Equivalence test captures the gate rows and asserts them. | `0cf66290` |
| n3 | `_KeptFits` docstring narrowed to the stored columns. | `0cf66290` |
| n4 | "about fourteen" columns. | `f2b957f6` |
| n5 | `_detached` adds the candidate's traceback as a note before clearing it; the gate-order test asserts the note. | `0cf66290` |
| n6 | `_without_design` takes `recorded=` and skips the second guard for slot 0. | `0cf66290` |

Bit-identity against the pin was rechecked (plain, clustered and weighted, DR-TMLE; both
`keep_fits` values). Retention module: 58 passed; ranking modules 164 passed; ruff, mypy and
`docs_impact` pass.
