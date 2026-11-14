# X106 part C1 comparison plan: continuous-time survival memory guard

Rev 2.2, 2026-11-14: the 1k wall-time nonregression is REVISE by section 6's own rule (two
pilots of 5 pairs, log-ratio SD 0.177 beside a review process and 0.097 alone, each needing more
than 30 pairs). Both pilots are kept in `evidence/2026-11-14/`. The claim is replaced, after those
pilots and before any further run, by a direct measure of the work the change adds: the
in-process time of the check (`check_cost.py`, 2,000 calls) against the 0.05 s absolute floor of
the same limit. The incremental-RSS limit keeps its paired form. See [acceptance.md](acceptance.md).

Rev 2.1, 2026-11-14 (cloud thread "Guard continuous-survival memory use"). Rev 2.1 adds the
re-review's minors R1 to R4 (design-review.md, "Re-review of rev 2": READY). Rev 2 adopts every
finding of [design review 1](design-review.md) (REVISE: 4 majors, 6 minors, 3 nits); finding ids
(DR1 to DR13) are cited where each change lands. Rev 1 was not committed; the design review quotes what it changed. Mode **G** (guard) under
[X106 plan](../plan.md) rev 3 section 2.1, part C1 (section 3.3). Fields follow the
[review procedure](../../../external-review/scaling-assessment-2026-11-14/review-procedure.md),
"Review the plan before implementation". An Opus medium design review
(`design-review.md`, this folder) checks this file before any implementation or acceptance run.

## 1. Entry points, configurations, baseline, bottleneck

**Public entry points covered.** Every path that builds the engine's dense arrays goes through
`ContinuousSurvivalTMLE._initial` (`survival/engine.py:657`), so the guard sits there:

| entry point | reaches `_initial` through |
| --- | --- |
| `ContinuousSurvivalTMLE.fit`, `.fit_data` | `_fit_data` (`engine.py:610`) |
| `CausalStudy` with `TimeToEvent(grid="continuous")` and `TMLEMethod` | `study.py:6825` `_estimate_continuous` -> `fit_data` |
| `ContinuousSurvivalTMLE.refit`, so every refuter and assessment replay of a continuous fit (`validation/_continuous_survival_refute.py`, X101/X105 replays) | `refit` -> `_fit_data` |
| `continuous_truncation_curve` (`survival/diagnostics.py:472`) | `_initial` directly, then `_target(..., consume=False)` repeatedly |

**Configurations.** Binary baseline treatment, `J >= 1` causes, `K >= 1` target times,
`R >= 0` restricted horizons (`Q = K + R` weight rows, `P = 2JQ` targets), cross-fitted or not,
`variance` as it stands on main at implementation time (see section 7 for X6 PR A), bands on or
off, default or user hazard libraries.

**Baseline revision.** cleverly-tmle main at the commit the C1 branch starts from, which is after
release PR #673 merges (main is frozen until then). Currently `ace81996`; the acceptance packet
records the actual commit, and source locators are re-read there.

**Diagnosed bottleneck.** With `M` the distinct observed times up to the last target time or
restricted horizon (`engine.py:702`), the engine allocates `dlam (2,J,n,M)` and `dgam (2,n,M)`
(`engine.py:732-733`), then products, retention, the walk's `Problem.weight (2,n,M)`, boolean
`at_risk (n,M)` and `events (J,n,M)`, and inside each walk step a direction
(`_targeting.py:240`), a candidate and a trial evaluation, each `(2,J,n,M)`. The assessment's
fixture has `M = 59,980` at `n = 100k` and `600,380` at `1m`; `dlam` and `dgam` alone need
178.75 GiB and 17.47 TiB there (assessment, "Allocations that block routine million-row use").
Today such a request is not refused: it runs the nuisance fits and then fails with a NumPy
`MemoryError` or is killed by the OOM killer or swaps, with no message that names the cause.

**Pilot measurement (this thread, `ace81996`, no code change).** `tracemalloc` peaks of
`ContinuousSurvivalTMLE((1, 2), simultaneous=False, cross_fit=False)` on the assessment's
exponential law with `J` independent causes, divided by `n*M` bytes:

| n | J | M | whole-fit peak / nM | `_initial` peak / nM | walk peak above its start / nM |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | 1 | 601 | 188.3 | 96.6 | 152.2 |
| 2,000 | 1 | 1,180 | 170.6 | 96.3 | 136.1 |
| 1,000 | 2 | 774 | 244.7 | 112.5 | 192.4 |
| 2,000 | 2 | 1,532 | 275.6 | 112.2 | 224.2 |
| 2,000 | 3 | 1,727 | 372.6 | 128.2 | 304.3 |

So the whole-fit peak is about `(100J + 72) n M` bytes: about 1.0 TB at the 100k fixture
(`J = 1`). The fall of the walk column from 152 to 136 at `J = 1` is not fixed costs (DR1): `_target`
keeps the initial `(2,J,n,M)` jumps alive through its local `jumps` (`engine.py:875`), so every
trial after an accepted step pays `16 J n M` more bytes; the 1k fit took 3 steps, the 2k fit 1.
The review's control without that reference reads 170.6 nM at both 1 and 2 steps. The probe
(this thread's draw differs from the review's: `M = 601` against 599 at 1k, DR11) and both
outputs go in the evidence directory with its seed.

## 2. Proposed change and what stays expensive

1. A new module `survival/_memory.py` (its own file, so X6's edits to `engine.py` and
   `_targeting.py` do not collide) with:
   - `peak_bytes(n, J, M, Q, *, folds, retained, ...) -> PeakEstimate`: the predicted peak of
     traced allocations, computed as the maximum over phases of the bytes live at that phase's
     peak, each phase written as an explicit sum of the arrays the code allocates there
     (shape times itemsize), so a reviewer can check each term against a line of code. Phases:
     (a) nuisance prediction (`dlam`, `dgam`, the learner's `(n_fold, M)` cumulative hazard and
     its `_jumps` copies); (b) survival, retention and product construction in `_initial`;
     (c) the indicators and `_Initial` hand-over; (d) the walk: held `Problem`, `current`,
     `evaluation`, then the larger of the direction-plus-tilt and the trial-evaluation peaks,
     with `evaluate`'s per-arm `(J,n,M)` and `(n,M)` temporaries; (e) the off-grid evaluation
     and `build_estimates`, with the `n x P` influence arrays; (f) for the truncation curve,
     the initial jumps and product retained through every walk (`retained=True`). Terms in
     `n*P`, `P*P`, `n*p` and the band's 32 MiB multiplier buffer are included, so the
     prediction stays an upper bound at small `n`.
     **Scope (DR8).** The prediction covers the engine's arrays and the shipped learners'
     prediction outputs, including a worst-case `(n_fold, M)` cache term for
     `StratifiedNelsonAalen` (`cox.py:376-388`) when it is in a library, and the extra
     `(2,J,n,M)` of `tilt="factual"` (`_targeting.py:440-441`). A user learner's internal
     allocations are not covered; the refusal text and the docs say so. Missing them can only
     miss a refusal, never cause a false one.
   - `check_memory(estimate, max_memory_bytes)`: budget is `max_memory_bytes` when given,
     else `utils.memory.available_memory()`; no check where that returns `None`; refuses only
     when the prediction exceeds the budget.
2. `ContinuousSurvivalTMLE(max_memory_bytes: int | None = None)`, validated as a positive
   integer or `None`, stored on the estimator and therefore on the stored estimator of every
   result (`_copy` carries it), so `refit`, refuters, assessment replays and the truncation
   curve use the fitted value.
3. **Release the caller's reference to the initial jumps (DR1, E, bitwise).** `_target` passes
   `initial.jumps.pop()` straight to `walk` when consuming, so the walk peak no longer depends on
   the step count and every fit's peak falls by `16 J n M` bytes once the walk accepts a step.
   The non-consuming truncation curve keeps `initial.jumps[0]` by design; its Notes
   (`diagnostics.py`, "one extra `(2, J, n, M)` array over the fit's peak") are corrected to the
   measured retained arrays, and `retained=True` does not count that array twice. Witness: the
   bitwise "no result change" test of section 3 at a fixture with `steps >= 2`.
4. `_initial` calls the check right after `grid` is known (`engine.py:702`) and **before any
   nuisance fit**, so a refusal costs one `np.unique` and no learner time. `_initial` gains a
   keyword `retained: bool = False`; `continuous_truncation_curve` passes `True`.
5. The refusal is `MethodConfigurationError` (as the binned density's guard,
   `learners/density.py:211-216`), names no roadmap id (plan R3), and states: predicted GiB,
   the budget and whether it is `available_memory()` or `max_memory_bytes`, `n`, `J`, `M`,
   `Q`, the phase that peaks, that `M` counts every distinct observed time up to the last
   target time or restricted horizon (so an earlier last time shrinks it), that the
   prediction can exceed the true peak by up to the declared factor and the reading is a
   point in time, and that `max_memory_bytes=` overrides the budget in both directions. If
   part B has merged a resource `RefusalReason` by then, C1 uses it instead and says so in
   the PR (plan 2.1).

**What remains expensive.** Nothing gets cheaper: the guard turns an unbounded failure late in
the fit into an immediate refusal. Work and memory stay `O(J n M)` per walk step; part C2 owns
any exact bounded-memory engine. No default, grid, learner or fold changes.

**Study facade (D1, DR7).** `TimeToEvent(grid="continuous")` gets the guard at the default
budget, with no `max_memory_bytes`: a shared method-level field needs every estimator path to
honour or refuse it, which is an X106-wide decision for parts B, D3 and J, sent to the X106
thread. On the facade path the refusal spells the equivalent direct call with the method's own
settings: `ContinuousSurvivalTMLE(horizons, arms=..., reference=..., **continuous_kwargs(method),
max_memory_bytes=...).fit_data(study.data)` written out with its values, including
`simultaneous=True` (the facade's band default, while the engine defaults to `False`,
`engine.py:373`), the band settings, folds, `g_bounds` and the seed. The facade adds the text: the
engine raises a dedicated subclass of `MethodConfigurationError`, and `_estimate_continuous`
(`study.py:6818-6830`) wraps only `engine.fit_data` in a catch of that subclass and re-raises
`from` the original with the spelled call appended, so `continuous_kwargs`'s own refusals
(`data.py:258, 270`) keep their text (re-review R1; witness below). A witness checks that the spelled call at a huge
budget reproduces the facade's estimates and band bitwise.

## 3. Mode

G, guard. No estimate, interval, warning, record field, RNG draw or status of a request that
passes the check changes. The only behaviour change is a refusal of requests whose prediction
exceeds the budget. Witness for "no change": the existing continuous-survival unit tests pass
unchanged, and a fixed-seed fit with `max_memory_bytes=None` and with a huge explicit value
returns bitwise-identical estimates and records.

## 4. Library alternatives

None needed. `utils.memory.available_memory()` (cgroup-aware, Windows and POSIX) already
exists. The prediction is arithmetic. No dependency, no native code.

## 5. Witnesses and CI guards (fast tier)

The 2.1 witnesses, with the factor declared here:

| witness | fixture | pass condition |
| --- | --- | --- |
| upper bound | assessment law at `n = 2,000`, `J` in {1, 2, 3}, consuming fit, cross-fitted and not; one restricted horizon; `tilt="factual"`; truncation curve (`retained=True`) over three floors. Every fixture asserts `record.steps >= 2` (DR1) | measured `<=` predicted, where measured is the `tracemalloc` peak minus the traced size at start, in a window opened immediately before `fit_data(data)` (data built outside it) or `continuous_truncation_curve(result)` and spanning every floor (DR5) |
| tightness, **k = 1.10** | same fixtures | `predicted <= 1.10 x` measured. If exact accounting cannot reach 1.10 for a structural reason, this plan is revised with the reason before acceptance (procedure: revisions are recorded, not silent) |
| per-phase upper bounds (D2, DR6) | the `J = 2`, one-restricted-horizon fixture with a band | the test wraps `_initial`, `walk`, `_off_grid_share`, `build_estimates` and `simultaneous_bands` with `reset_peak()` and a read-back; each phase's measured peak is at most its own predicted sum. The `walk` wrapper forwards its array without keeping a reference, so it does not reintroduce what DR1 releases (R3) |
| mutation controls | `J = 3` fixture | (i) dropping one `(2,J,n,M)` float64 term from the binding phase fails the whole-fit upper bound (implied by tightness, kept to show the test can fail); (ii) dropping `dgam` from every sub-phase of the `_initial` window (a), (b), (c) fails that window's per-phase bound (R3: dropping it from (a) alone may not, since (b) can bind). Both run as tests that assert the failure |
| refusal edges | small fit | `max_memory_bytes = predicted - 1` refuses with the message fields of section 2.5; `predicted` and `predicted + 1` complete (DR13) |
| no nuisance work on refusal | spy hazard learner | the learner's `fit` is never called when the check refuses |
| default budget | `available_memory` monkeypatched to a small value, then to `None` | refuses, then runs with no check |
| override both ways | `available_memory` small, explicit large `max_memory_bytes` | completes; explicit small value with large available refuses |
| facade route (DR7, R1) | small study fit | the facade's refusal text holds the spelled call; that call with `max_memory_bytes=2**62` reproduces the facade's estimates and band bitwise; an unrelated facade refusal (an unread setting) keeps its text unchanged |
| replay reuses override | capability-sweep support (`tests/unit/_capability_sweep_support.py` `continuous_survival` kinds) | a stored `max_memory_bytes` reaches `refit` and the truncation curve; a refuter replay with a too-small stored value refuses with the guard's message |
| no result change | fixed seed | bitwise-equal estimates and record with `None` and with `2**62` |

CI holds no wall-clock threshold. The upper-bound and tightness witnesses use `tracemalloc` at
`n = 2,000` (about 3 to 10 s per fixture by the pilot; the J = 3 one is the slowest), and are the
deterministic allocation guard of 2.2. Their total time is reported in the PR; if it exceeds
about 60 s the fixtures drop to `n = 1,500`.

## 6. Benchmark (evidence, cloud 4-core, cgroup limit 14.34 GB, `available_memory()` 13.13 GiB, thread variables 1)

Primary benefit: a request that cannot fit is refused at the preflight, before nuisance fitting,
with a message that names its cause and its override. Minimum useful size: refusal within 5 s of
the call at 100k and 1m, and peak RSS of the refusing process under 1 GiB.

| cell | baseline | candidate | status recorded |
| --- | --- | --- | --- |
| 100k, 1m (assessment fixture, `J = 1`, horizons 1 and 2, default libraries, 3/3 folds) | unsafe: source bound retained (the assessment's guard), not run | run: time to refusal, peak RSS, message | candidate `memory-guarded`; baseline `source-bound only` |
| 2k, 4k, 8k (same law; 8k about 6.6 GB after DR1's release) | run | run, default budget; **must complete** (a refusal is a false refusal and fails the row) | completed both; limits below |
| 1k (small-data control) | run | run | wall and incremental RSS nonregression |

**Completion-cell limits (DR4), fixed before runs.** For each of 2k, 4k and 8k, on the candidate:
(1) traced peak in a separate `tracemalloc` run (tracing perturbs timing), same window as the
witnesses: `predicted >= traced` (hard) and `predicted / traced <= 1.10`; (2) in an untraced
run, whole-process `ru_maxrss` and incremental RSS, the latter the maximum of `/proc/self/status`
`VmRSS` polled every 50 ms by a thread minus `VmRSS` at the fit-start marker:
`incremental RSS <= predicted + A` with untraced allowance `A = 256 MiB` (OpenBLAS buffers,
liblinear, interpreter growth). If (1) fails, the model is revised and the cell rerun. If (2)
fails, either the model gains the missing term or `A` is declared in the guard's prediction, and
the plan is revised with the reading kept.

**Stages and budgets (DR10).** Stage markers: import, fixture, fit-call entry, check passed or
refused, fit end, each flushed with a monotonic timestamp and `VmRSS`. Budgets per cell: 1k and
2k 5 min; 4k 15 min; 8k 30 min; 100k and 1m refusals 2 min; memory ceiling 13 GiB for all
(the cloud class's `available_memory()` reads 13.13 GiB: cgroup limit 14.34 GB, no swap).

Small-data nonregression by the plan's 2.2 defaults: pilot of 5 alternating pairs at 1k sets the
count `n >= 7` against the 1.10 wall limit (0.05 s floor) and the 1.05 incremental-RSS limit
(20 MiB floor), judged on the upper 95% bound. Alternating ABAB order, fresh subprocesses,
flushed stage markers, `PYTHONPATH=<arm worktree>/src` with `cleverly.__file__` and HEAD recorded
and a sentinel read back (the candidate's `ContinuousSurvivalTMLE` has `max_memory_bytes`).
The whole benchmark is under 90 minutes, so it runs in this thread. Evidence goes in
`rows/X106/C1/evidence/<date>/`.

The 10k control of the plan's default ladder is replaced by 1k: a 10k continuous fit on this law
predicts about 10 GB, too close to the 13.13 GiB budget of this machine class to be a small-data control.

## 7. Studies, registered cells and the X6 overlap

G mode regenerates nothing, provided no registered cell exceeds the guard. Cells on this path
(DR2), with `M` measured over 5 draws of each law and the whole-fit peak at the pilot slope
`(100J + 72) n M` before DR1's release (an upper estimate; the implementation replaces it with
`peak_bytes`, including the S arrays if X6 PR A has merged):

| study, module | cell | role | n | J | M (5 draws) | peak per fit |
| --- | --- | --- | ---: | ---: | --- | ---: |
| continuous-time survival TMLE | `both_cf_1k` | gated | 1,000 | 2 | 730 to 751 | about 0.20 GB |
| same, properties | `both_fs_1k` | reported | 1,000 | 2 | 730 to 751 | about 0.20 GB |
| same, properties | `both_fs_4k`, `both_cf_4k` | reported | 4,000 | 2 | 2,967 to 3,001 | about 3.27 GB |
| same, properties | `positivity_4k` | reported | 4,000 | 2 | 2,952 to 2,988 | about 3.25 GB |
| same, properties | robustness cells (dependent-censoring law) | reported | 1,000 | 2 | 765 to 787 | about 0.21 GB |
| continuous survival functionals, and its properties | primary and reported | gated, reported | 1,000 | 2 | about 750 | about 0.20 GB |
| X6 variance study (PR A, in flight) | V1 to V4, V7 | gated, reported | at most 1,000 | 2 | at most about 790 | about 0.21 GB |

The criterion is `jobs x (peak + interpreter) <= available_memory()` at run start, with the
interpreter and imports at about 0.3 GB: each worker checks its own prediction against what is
free at that instant, so concurrent walks can make a worker refuse where the baseline's peaks
might not have coincided. A refusal is `FATAL` in the study driver (`validation/_failures.py:31-37`)
and stops the run. Largest safe `--jobs`: 1k cells, 26 on the cloud class (13.1 GiB) and 60 on
the local machine (34 GB), so every declared job count passes; 4k cells, **3 on the cloud class
and by default 8 locally**: the local limit is the formula evaluated by the runner before launch
against `available_memory()` then, with S's arrays included (re-review R2). X6's next step regenerates both continuous-time studies under S (TRACKER row
58), which reruns the 4k reported cells. Before C1 merges, this thread sends the exact
`peak_bytes` and job limits to the X6 thread for its regeneration brief. If a lower limit is
impractical there, a test-only change bounds the reported cells' pool with the existing
`tests.parallel.memory_capped_workers(n_jobs, peak)` (as `longitudinal_mtp_properties.py:957`
does); that choice is X6's and moves no result. The exact table goes in the acceptance packet.

**X6 PR A** (thread "Add continuous-time survival and competing risks", branch
`claude/x6-part-a`) adds `variance="switched"`, whose `predictable_covariance` builds a
`(2,n,M)` reach factor and its own temporaries, and rebases onto the current `_initial`/`_target`
split. PR A also rewrites the walk's temporaries in `_targeting.py` (`conditional_risk`, `_after`,
`_direction` taking `dlam`, bc630ef4), so the phase terms are measured against whichever code is
on main. With `variance="switched"` it holds `np.nonzero(product < floor)` index arrays and their
ratios from before the walk until `predictable_covariance` (DR3): `32 B` bytes for `B` binding
cells, up to `64 n M`, and `B` is unknown at the pre-fit check. A worst-case term would break
k = 1.10 wherever the floor barely binds. **Decision (DR3 option a, agreed with X6 on
2026-11-14):** a boolean mask cannot carry the ratio `product / floor` that
`predictable_covariance` reads, so X6 replaces the sparse tuple with one dense float64 `(2,n,M)`
array of `min(1, product / floor)`: `16 n M` bytes, data-independent, bit-identical results. It
lands on `claude/x6-part-a` after PR A's declared run and before PR A merges. C1 models S as that
fixed `16 n M` term, live from before the walk until `predictable_covariance`, plus that
function's own blocks, measured on the branch. Option b (worst-case term and a separate k) is not
needed.

Ordering rule: whichever PR merges second adds or updates the phase terms for the other's arrays
and keeps every witness of section 5 green with the new default. C1's edits outside new files
(DR12): in `engine.py`, the constructor parameter, its validation and docstring entry, the
`retained=` keyword and one check call in `_initial`, and the `_target` reference release; in
`diagnostics.py`, `retained=True` and the corrected Notes; in `study.py`, the facade's re-raise;
one kind entry in `tests/unit/_capability_sweep_support.py`, which PR A also edits. Everything else
is in `_memory.py` and `tests/unit/test_continuous_survival_memory.py`, so a rebase either way is
mechanical. X6 parts B, D and F keep the witnesses green (plan M3).

## 8. Option table row (plan M11)

| option | where it applies | elsewhere | pinned by | docs |
| --- | --- | --- | --- | --- |
| `max_memory_bytes=` | `ContinuousSurvivalTMLE` and every replay of its fits (refit, refuters, assessment replays, `continuous_truncation_curve`) | `TimeToEvent(grid="continuous")`: default budget; the refusal spells the equivalent direct call (no facade option; a shared method-level field is an X106-wide decision) | the replay and facade rows of section 5 | `docs/technical-reference/continuous-time-survival.md`: a "Memory" section (leading term, refusal, override, scope) and a row in "What is refused" (lines 243-257, DR9); `docs/user-guide/survival.md` continuous-time passage: one plain sentence that very large data with many distinct times are refused before fitting, naming the direct call; prose check and ledger |

## 9. Owner, review, rollback

Owner: this thread (Opus medium implements; Opus medium design and implementation reviews).
Rollback: the guard is one call in `_initial`; reverting it, or passing a large
`max_memory_bytes`, restores baseline behaviour. A false refusal found after merge (a request the
baseline completes) stops the claim, and the fix is to correct the term or lower k, never to
silently widen the budget.

## 10. Answers to the review's questions

- **D1.** Direct route, spelled with the facade's settings (DR7); no `Runtime.max_memory_bytes`
  in C1. The X106 thread (2026-11-14) agrees and adds to plan 2.1 a shared facade-level
  override, landed by the last guard PR, that every guarded path honours or refuses; C1 keeps
  `max_memory_bytes` an `int | None` constructor keyword so that field can forward to it.
- **D2.** k = 1.10 for the whole fit with `steps >= 2` fixtures, plus per-phase upper bounds and
  a non-binding-phase mutation control (DR6).
- **D3.** No check inside `_target`; `retained=True` at `_initial` covers the later floors, and
  the witness window spans every floor.
