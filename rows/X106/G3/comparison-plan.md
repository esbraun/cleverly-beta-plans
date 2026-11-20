# X106 part G3 comparison plan: checkpoints and progress for the long refutation tests

Rev 4, 2026-11-20. Rev 4 adopts [design review 3](../G1/design-review-3.md) findings 62 and 65. Rev 3 adopted [design review 2](../G1/design-review-2.md) findings 42, 44, 45 and 46. Rev 2 adopted every finding of the [design review](../G1/design-review.md) on G3 (findings 16 to 24; 3 major, 5 minor, 1 nit) and finding 2's in-process reference. Plan: `rows/X106/plan.md` rev 3, section 3.7 G3. Procedure:
`external-review/scaling-assessment-2026-11-14/review-procedure.md`. Mode: **E, bitwise** for
every reported number (a resumed call equals an uninterrupted one), plus two new opt-in keywords
that report or store progress and change no result.

Owner: cloud thread "Bound refuter memory and add refit preview". Design review and
implementation review: independent Opus medium subagents. Branch `claude/x106-part-g3`, cut from
G2's branch head so the PRs touching `refute()`'s signature and docstring land in order. Code is
cited at main `6e54011d`.

## Target tests and why they can resume exactly

The five opt-in tests whose default draw counts make a call long: `dummy_outcome`,
`simulated_outcome`, `plasmode` (400 refits each, `DEFAULT_OUTCOME_REPLICATES`),
`bootstrap_stability` and `bootstrap_measurement_error` (100 each,
`_DEFAULT_MEASUREMENT_REPLICATES`). At 100k with configured learners the assessment saw single
refits take about 1 to 4 s, so a 400-draw test is tens of minutes and an interruption loses all of
it (report, "Refuter" table, which asks for "restartable draw checkpoints").

All five run their draws through one function, `_run_empirical_refits` (`refute.py:3356-3466`),
over `(replicate, child_seed)` pairs:

- generated tests: `_generated_child_seeds(root_seed, name, count)` (`:2038`); each draw builds its
  data from `np.random.default_rng(child_seed)` or the target's `draw(..., seed=)`, and refits at
  `random_state=child_seed`;
- bootstrap tests: `_bootstrap_design(data, n_replicates, resampling, random_state=root_seed)`
  gives each draw a spawned `SeedSequence` and a 32-bit `draw.seed` digest of it
  (`inference/bootstrap.py:127-134, 704-742`). `_CopyFolds.sample` draws the resample from
  `default_rng(draw.sequence)`; `draw.seed` seeds the refit and the measurement-error perturbation.

No draw reads the shared `refute()` generator or any earlier draw. So a draw's record is a
function of the fit, the request, the environment and its seed descriptor alone, which is what
"keyed by generator state" in plan 3.7 reduces to here. For the generated tests the descriptor is
`child_seed` (the draw's generator is `default_rng(child_seed)`). For the bootstrap tests it is the
spawned sequence, which is determined by the root seed, the draw count and the resolved resampling
(`"auto"` resolved to `iid` or `cluster`); all three enter the request digest, and the per-draw
`draw.seed` check is a secondary identity check there. The plan's wording assumed a shared stream;
this plan records the correction. The records kept are scalars already (`EmpiricalRefitRecord`: replicate, seed,
estimand, estimate, standard error, family; `ReplicationFailure`: replicate, seed, error type,
message, call).

The default 20-draw tests (placebo, noise, subset) draw from the shared generator and are not
covered: resuming one would need the generator state at each draw (G1's snapshots) and buys little
at 20 draws. The docstring says the checkpoint stores the five tests only.

## API

Two keywords on `refute()` (and so on every facade binding its signature):

- `checkpoint : RefutationCheckpoint or None` (default `None`). A new frozen class
  `cleverly.validation.RefutationCheckpoint(directory)`, in the pattern of the shipped
  `DirectoryCheckpoint` for `CoverageStudy` (`validation/simulation.py:210-296`): one file per
  finished draw, written under a temporary name and renamed (`os.replace`), so a call stopped
  mid-write never reads a partial file.
- `progress : callable or None` (default `None`). Called in the caller's process after every draw
  of the five tests, with a frozen `RefutationProgress(test, completed, requested, failed,
  resumed)`. An exception raised by the callback propagates (that is how a user stops a call
  cleanly; the draws already stored stay). No progress bar dependency is added.

Storage format: JSON, not pickle. The records are scalars; Python's `json` writes floats with
`repr`, which round-trips every finite double exactly, and non-finite estimates are already
recorded as failures, never as records. JSON also avoids unpickling a file from a shared directory.

**Request key.** The directory holds a `request.json` written on first use. Its digest is built
through `_assessment_cache._normalize` (which hashes arrays by content, unlike `repr`, whose array
form elides the middle), never through `repr` of a configuration, because a custom learner's repr
can hold a memory address and would change the digest in every process. Per family (only
`TMLEResult` defines `_cache_token`, so the key is specified here rather than borrowed):

| part | point (`TMLEResult` and point engines) | longitudinal (`LongitudinalResult`) | structural (`StructuralNestedMeanResult`, `bootstrap_stability` only) |
| --- | --- | --- | --- |
| estimator | class qualname and, for each parameter of its constructor signature (`inspect.signature(type(estimator).__init__)`), the attribute of that name where it exists, through the key walk below | same | same |
| data | `provenance.data_fingerprint`, or `cleverly.provenance.data_fingerprint(result.data)` when `provenance` is `None` (`base.py:590`, `provenance.py:96`) | `provenance.data_fingerprint` (`longitudinal/estimator.py:1943`) | the recorded `data_fingerprint` (`structural.py:1931-1937`) |
| seeds | resolved root seed, repeat seeds | resolved root seed, repeat seeds | resolved root seed, `structural_fit_seeds` |
| estimates | every estimate's `psi` and plug-in SE as `float.hex` | same | same |

**Key walk.** `_assessment_cache._normalize`, with two additions for configurations. A learner
with `get_params` is keyed by class qualname and its `get_params(deep=True)` walked the same way; a
learner without it by class qualname alone. The walk recurses into configuration objects: a
dataclass (a `learned_rule`, each regimen) by its fields, a `functools.partial` by its function,
arguments and keywords, tuples, lists and mappings by their items. Anything else that is neither a
scalar nor an array is keyed by class qualname only when its repr holds no address (checked by
pattern `0x[0-9a-f]+`); otherwise the checkpoint refuses naming the object, so no part of the key
depends on a memory address. A callable (a function inside a learner, a rule) is
keyed by module and qualname; a lambda or local function, whose qualname is not unique, refuses the
checkpoint with a message naming it, because its key could not survive a new process. The point
data fingerprint omits weights, cluster ids and missingness (`provenance.py:116-121`); the
estimates part (every `psi` and SE) separates fits that differ only there.

plus the estimand and, per target test, its name, draw count, `_normalize` of the process or
declaration, bands, rule and resolved resampling, and the environment: `cleverly.__version__` and
the NumPy, SciPy and scikit-learn versions. A resume after any of these changes would mix draws
from two versions and equal neither run, so a version difference refuses (keys and branches on
external library versions are permitted, CLAUDE.md). Each draw file also stores its test,
replicate and seed. On load:

- a different request digest refuses the call with `INVALID_DECLARATION`, naming the directory and
  the part that differs (estimator, data, seeds, estimates, request, or library versions);
- a stored draw whose seed differs from the one this call derives refuses likewise;
- a stored draw is never refit. Missing draws run in order and are stored as they finish.

**Records and order.** The checkpoint stores the raw output of `_run_empirical_refits` per draw (a
record or a failure), before the ratio filter that moves nonpositive estimates to failures
(`refute.py:4104-4119`), so the filter runs on the merged list exactly as today. After loading and
running, `records` and `failures` are rebuilt in replicate order, as the uninterrupted loop
appends them. `progress` is called after the draw's file is renamed into place and outside both
`except Exception` blocks (`:3410-3449`), so a user's stop raised from the callback propagates and
never becomes a retained failure.

**Shape.** `RefutationCheckpoint` has the `load`/`save` shape of the shipped
`ReplicationCheckpoint` protocol (`validation/simulation.py:167-296`), keyed by `(test, replicate)`,
so the two checkpoints read alike; the storage is JSON. NumPy integers are cast before `json.dump`.

**Variable importance (X104).** The facade forwards one set of keywords to every candidate
(`_importance_assessment.py:291-305`), so one directory would hold the first candidate's request
and refuse the second. The facade passes each candidate `checkpoint.child(<candidate name>)`, a
subdirectory named by a digest of the candidate name (names are variable names and may hold `/` or
`..`), with the name-to-directory mapping recorded in the parent directory and a collision
refused, and `RefutationProgress` carries a `candidate` field (`None`
outside the facade).

**Facade cache.** The facade drops `checkpoint` and `progress` from the cache key and from the
alias filing (`assessment.py:2872-2883`) and passes them through; `run_all(arguments=...)` accepts
them for `refute` and treats them the same way. A resume that loads every draw fits no learner, so
`_cached` would file its answer as evictable where the uninterrupted answer is pinned
(`_assessment_cache.py:162-188`, `utils/random.py:43-45`). Loading a stored draw marks the call as
having fitted learners (the same mark a refit sets), so the answer stays pinned. An unseeded fit
resolves one seed with fresh entropy (`resolve_assessment_seed`, `utils/random.py:81-82`), and a
call stopped by its progress callback never returns the result that names it. So `request.json`
records the resolved seed, and the seed-mismatch refusal names the stored seed and says to pass it
as `random_state=` to resume. A facade cache hit returns the stored answer without opening the
checkpoint, so a mismatched directory is not reported on a hit; the docstring says so. Development
commits can share `cleverly.__version__`, so the version check does not separate them; the
docstring says so.

## Equivalence witnesses (fast suite)

Results are compared bitwise by a field walk (every float through `struct.pack("<d", x)`, tuples
and strings exactly), not `==`, which treats two `nan` values as unequal and `-0.0` as `0.0`.

- **W1 resume equals uninterrupted.** For each of the five tests on a point fit, the generated
  tests on a longitudinal and a survival target, and `bootstrap_stability` on a structural fit: run
  with a checkpoint and a progress callback that raises after draw `k` (k = 0, mid, last-1), then
  rerun with the same directory. The resumed `RefutationResult` equals the uninterrupted one
  under the field walk, including failures, readings, details and verdicts. One case includes a
  ratio estimand with a nonpositive draw, so the filter's position is exercised. One case
  interrupts in a subprocess and resumes in a fresh one, with a learner whose repr holds an
  address, so the digest is shown to be process-stable.
- **W2 stored draws are not refit.** A counting refit hook sees exactly the missing draws on
  resume. Mutation control: a resume that ignores the directory must fail this witness.
- **W3 mismatches refuse.** Changing the estimand, seed, draw count, process, resampling, or using
  another fit with the same seed, refuses on load, naming the part; an unseeded call stopped by
  its callback and resumed without `random_state=` refuses naming the stored seed; a lambda inside
  a learner refuses the checkpoint by name; a tampered library version in
  `request.json` refuses; a tampered seed in one draw file refuses.
- **W4 no checkpoint, no change.** Without the keywords, the five tests equal an in-process copy of
  the baseline `_run_empirical_refits` path under the field walk, and no file is written.
- **W5 facade cache.** A facade call with a checkpoint, followed by one without, returns the cached
  answer, and both equal the direct call. A fully loaded resume files a pinned answer.
- **W6 progress.** The callback sees `completed` run 1..R per test, `resumed` counts loaded draws,
  it runs in the caller's process after the file exists, and a raise from it leaves no retained
  failure.
- **W7 atomic write.** A file left under the temporary name is ignored on load.
- **W8 variable importance.** Two candidates through the X104 facade with one checkpoint each
  write their own subdirectory, and a resume equals the uninterrupted facade answer.
- **W9 preview reading (with G2).** `planned_refits(..., checkpoint=...)` on a half-finished
  directory reports stored and remaining draws per test and counts only the remaining refits; a
  mismatched directory refuses as `refute` would; `progress` is ignored.

## Studies and measurement

Bitwise: no registered study moves. The generated-outcome and plasmode studies drive their draws
through study harness code, not through `checkpoint`, and are untouched.

Overhead bound, measured: one small JSON write per draw. At 10k with the configured learners,
`dummy_outcome` with `n_replicates=50`, with versus without a checkpoint, paired (plan 2.2
formula against 1.05, at least 7 pairs): candidate over baseline upper 95% bound at most 1.05.
A descriptive 100k run interrupted at draw 200 of 400 and resumed records both wall times.

## G2's preview

`planned_refits` takes `refute`'s keywords, so this PR defines `checkpoint` and `progress` there:
the preview opens the checkpoint read-only, refuses a mismatched request as `refute` would, and
reports stored and remaining draws per test, so its `refits` count what a resume would run;
`progress` is ignored and the docstring says so (W9).

## Docs and deliverables

`docs/technical-reference/validation-methods.md` (the checkpoint, its request key, what it does
not cover), a user-guide note under the generated-outcome tests, the two classes in the API index,
a roadmap X106 (g) line. One cleverly-tmle PR. Plans: acceptance packet, evidence, reviews.
