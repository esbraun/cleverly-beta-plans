# X106 part G3 comparison plan: checkpoints and progress for the long refutation tests

Rev 1, 2026-11-20. Plan: `rows/X106/plan.md` rev 3, section 3.7 G3. Procedure:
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
  gives each draw its own seed descriptor, and `_CopyFolds.sample` builds the resample from it.

No draw reads the shared `refute()` generator or any earlier draw. So a draw's record is a
function of the fit, the request and its `(replicate, child_seed)` alone, which is what "keyed by
generator state" in plan 3.7 reduces to here: each draw's generator state is
`default_rng(child_seed)`. The plan's wording assumed a shared stream; this plan records the
correction. The records kept are scalars already (`EmpiricalRefitRecord`: replicate, seed,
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

**Request key.** The directory holds a `request.json` written on first use: a digest over the
result's `_cache_token()` (method, config repr, n, estimates; `estimators/base.py:1863-1874` and
the longitudinal and continuous-survival equivalents), the data fingerprint the fit's provenance
records (`provenance.data_fingerprint`, or `fingerprint_array` over the data's arrays where a
family records none), the estimand, the resolved root seed, and for each target test its name,
draw count, process or declaration repr, bands, rule and resampling. Each draw file also stores
its test, replicate and child seed. On load:

- a different request digest refuses the call with `INVALID_DECLARATION`, naming the directory
  and saying it belongs to another request (as `CoverageStudy` refuses a seed mismatch, but
  comparing the whole request, because a refutation directory reused for another fit must not
  read its records);
- a stored draw whose seed differs from the one this call derives refuses likewise;
- a stored draw is never refit. Missing draws run in order and are stored as they finish.

The facade's assessment cache must not key on `checkpoint` or `progress`, which change no answer:
the facade drops both from the cache key and passes them through (witness W5). An unseeded fit
already resolves and reports one seed (`resolve_assessment_seed`); resuming an unseeded call needs
that seed passed as `random_state=`, and the refusal on a digest mismatch says so.

## Equivalence witnesses (fast suite)

- **W1 resume equals uninterrupted.** For each of the five tests on a point fit (and the
  generated tests on a longitudinal and a survival target), run with a checkpoint and a progress
  callback that raises after draw `k` (k = 0, mid, last-1), then rerun with the same directory.
  The resumed `RefutationResult` equals the uninterrupted one field by field (`==`, which is
  bitwise for floats), including failures, readings, details and verdicts.
- **W2 stored draws are not refit.** A counting refit hook sees exactly the missing draws on
  resume. Mutation control: a resume that ignores the directory must fail this witness.
- **W3 mismatches refuse.** Changing the estimand, seed, draw count, process, or using another
  fit with the same seed, refuses on load; a tampered seed in one draw file refuses.
- **W4 no checkpoint, no change.** Without the keywords, results equal baseline on the
  generated-outcome and plasmode test fixtures (the existing tests pass unchanged), and no file is
  written.
- **W5 facade cache.** A facade call with a checkpoint followed by one without returns the cached
  result, and both equal the direct call.
- **W6 progress.** The callback sees `completed` run 1..R per test, `resumed` counts loaded draws,
  and it is called in the caller's process.
- **W7 atomic write.** A file left under the temporary name is ignored on load.

## Studies and measurement

Bitwise: no registered study moves. The generated-outcome and plasmode studies drive their draws
through study harness code, not through `checkpoint`, and are untouched.

Overhead bound, measured: one small JSON write per draw. At 10k with the configured learners,
`dummy_outcome` with `n_replicates=50`, with versus without a checkpoint, paired (plan 2.2
formula against 1.05, at least 7 pairs): candidate over baseline upper 95% bound at most 1.05.
A descriptive 100k run interrupted at draw 200 of 400 and resumed records both wall times.

## Docs and deliverables

`docs/technical-reference/validation-methods.md` (the checkpoint, its request key, what it does
not cover), a user-guide note under the generated-outcome tests, the two classes in the API index,
a roadmap X106 (g) line. One cleverly-tmle PR. Plans: acceptance packet, evidence, reviews.
