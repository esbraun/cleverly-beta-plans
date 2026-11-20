# X106 part G design review (G1, G2, G3, G5)

Stage: **plan review** (procedure "Review the plan before implementation"). Reviewed, each rev 1
of 2026-11-20: `rows/X106/G1/comparison-plan.md`, `rows/X106/G2/comparison-plan.md`,
`rows/X106/G3/comparison-plan.md`, `rows/X106/G5/comparison-plan.md` with its pilot directory
`rows/X106/G5/evidence/2026-11-20-pilot/`. Binding context, not reopened here: `rows/X106/plan.md`
rev 3 sections 2 and 3.7, `external-review/scaling-assessment-2026-11-14/review-procedure.md`,
part I's plan (`rows/X106/I/comparison-plan.md`) and part A's harness. Code: cleverly-tmle main
`6e54011d`, and X104's open branch `origin/claude/project-thread-738fyr` (head `958732997`) read
with `git show`. Independent design review, 2026-11-20. One file covers all four plans; numbering
runs through the file.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdicts

| component | verdict | gating findings |
| --- | --- | --- |
| G1 replayable subset and banded-placebo draws | READY AFTER FIXES (1 to 3 before any witness is written or run made) | 1, 2, 3 |
| G2 refutation fit-count preview | REVISE | 9, 10, 11 |
| G3 checkpoints and progress | READY AFTER FIXES (16 to 18 before implementation) | 16, 17, 18 |
| G5c `future_treatment` control fit without band | READY AFTER FIXES | none major |
| G5g refits skip the band | REVISE | 29, 30 |
| G5a, G5b, G5f "assessed, below threshold" | READY AFTER FIXES (33 before the packet records them) | 33 |
| G5d, G5e "assessed, below threshold" | REVISE | 33, 34 |

Counts: **blocker 0, major 13, minor 19, nit 5.**

## How the checks were made

Small read-only probes on this container, thread variables at 1, NumPy 2.5.5, scikit-learn 1.9.1,
Python 3.13.14, main's `src/` through the repository venv. Scripts are in the session scratchpad
(`review/replay.py`, `review/band_probe.py`). No number here counts toward any pilot.

- **Generator replay.** A `default_rng(7)` advanced so that `has_uint32 == 1`, then a snapshot
  of `bit_generator.state` restored into `np.random.Generator(type(rng.bit_generator)())`. The
  draw functions G1 replays (`choice(1_000_000, 700_000, replace=False)` then `np.sort`,
  `choice(200_000, 3_000, replace=False)`, which takes the other algorithm branch, `permutation`,
  `integers` in int64 and uint32, `normal`, `choice(..., replace=True)` on a float array)
  were bitwise equal, and the twin's end state equalled the shared generator's. The state getter
  returns a fresh dict, so a snapshot is not aliased.
- **Draw order in `refute()`.** The shared `rng` (`refute.py:5324`) is consumed by the banded sets
  before the loop (`:5347`), then in test order by the non-banded placebo (`:5442`), the noise
  columns (`:5560`) and the subset draws (`:5600`). `refit` (`:5366-5392`) and `frozen_rule()`
  never read it. The generated and bootstrap tests use child seeds and never read it
  (`:2038-2040`, `inference/bootstrap.py:704-742`). The continuous-survival adapter draws its
  subsets before its loop (`_continuous_survival_refute.py:319-331`).
- **G5c bitwise.** At n = 20,000, a `TMLE` on a continuous control with `cross_fit=True`,
  `n_folds=2`, `random_state=3`, as `_future_treatment_test` builds it: default estimands
  `ate, att, atc, ey1, ey0`, band built, 0.97 s; with `simultaneous=False`, no band, 0.07 s. The
  `ate` psi, plug-in SE, Wald statistic and p-value were identical in `float.hex()`.
- **G5g pilot script.** `band.py` fits `CausalStudy(...).identify(ATE()).estimate(...)`. The same
  call at 20k reports `['ate']` and builds no band, with or without `simultaneous`.
- **Facade routing.** The X104 variable-importance facade forwards one `kwargs` to every
  candidate's facade (`_importance_assessment.py:291-305`). The facade cache keys on every bound
  argument through `_normalize` (`_assessment_cache.py:88-113`, `assessment.py:2854-2884`).

## Findings: G1

### 1. Major (G1). M3's memory floor is taken from the 1m figure

The plan's own bound for S3 point is `R * n * 8` bytes. M3 is 300k at `R = 100`, so the bound is
240 MB and 80% of it is 192 MB. The plan sets 640 MB, which is 80% of the 800 MB 1m figure. A
correct candidate cannot pass it, so M3 would read REVISE whatever the code does.

Remediation: set M3's floor to 80% of the 300k bound (192 MB), or move M3 to 1m. Before the
pilot, measure what one replacement data set retains with `tracemalloc` on the baseline
(`with_treatment` goes through `dataclasses.replace`, `data/causal_data.py:1861-1918`), and
derive the floor from that measurement where it exceeds `n * 8`.

### 2. Major (G1, also G3 W4). Committed baseline hashes break when library versions float

W1 compares the candidate with "a committed list produced at the baseline commit", and W2 and W5
lean on it. NumPy gives `Generator` no cross-version stream guarantee, and the refit floats move
with scikit-learn and BLAS. CLAUDE.md requires that a fast test tolerate library rounding and fail
only on a real change. A committed hash list fails on a NumPy release that changes `choice` or
`permutation`, which is not a real change in cleverly.

Remediation: write the reference into the test. Keep a verbatim copy of the baseline code path
(the list comprehension of `_subset_draw`, the `subset_draws` list, `_band_placebo_sets`) in the
test module, run it and the candidate in one process from twin generators under a deterministic
stub estimator that hashes each replacement it receives, and compare hashes, refusals and the
shared generator's end state. Real-estimator equality (the `RefutationResult`) is checked the
same way: candidate against reference in one process. Committed hashes may go in the evidence
packet, not in the fast suite. G3's W4 ("results equal baseline") needs the same form.

### 3. Major (G1). W4's premise is false and it has no mutation control

The plan says that under the stub estimator "the only large allocations are the draws". Each
subset refit first builds `data.subset(index)` and `_sliced_folds(result, index)`
(`refute.py:5606-5612`), at least `(p + 3) * floor(0.7 n) * 8` bytes for `p` covariates plus
outcome, treatment and weights. With `p >= 2` this alone exceeds the absolute bound
`5 * floor(0.7 n) * 8`, so a correct candidate can fail W4, and nothing makes W4 fail when the
two-pass code still keeps the draws.

Remediation: make W4 differential. Assert `peak(R = 50) - peak(R = 5) <= 2 * floor(0.7 n) * 8`
for the candidate (the baseline gives about `45 * floor(0.7 n) * 8`). Add a mutation control that
appends each regenerated draw to a list in pass 2 and must fail W4. Cover S2 (continuous
survival) and S3 (scalar band) in the same form.

### 4. Minor (G1). S1 without a draw check needs no second pass

On a point or longitudinal fit the subset branch runs no check between the draws and the first
refit (the structural check runs only when `structural`, `refute.py:5601`), and `refit` never
reads the shared generator. Drawing, refitting and dropping one draw at a time with the shared
`rng` therefore consumes it identically and is bitwise by construction, with no double generation
and no private generators.

Remediation: stream S1 in one pass where no all-draws check precedes the refits, and keep the
two-pass form for structural S1, S2 and S3, where a check of every draw or a later test's draws
sit between generation and refit. Keep W2's mutation control for the two-pass sites.

### 5. Minor (G1). Follow the repo's state-replay precedent and register the site

`survival/engine.py:1486-1517` already snapshots `rng.bit_generator.state` and restores it into
`np.random.default_rng()`. The generator-site registry in
`tests/unit/test_assessment_cache_budget.py` (W9, `_DRAWS`, `_SAFE`) lists that line ("state set
from the stored rng_state next line"). The plan's `np.random.Generator(type(rng.bit_generator)())`
escapes W9's regex, so a new unseeded construction would enter `src/` unreviewed by that test.

Remediation: use the precedent's form (or the `deepcopy` template the plan mentions), and add the
site to `_SAFE` with its reason. State that the OS-entropy read is overwritten and is not a
nondeterminism mark (`utils/random.py:38-40`).

### 6. Minor (G1). S3 regeneration calls user support functions twice

A vector band calls `band.support.bounds(frame, n)` in every draw (`_band_placebo.py:535-547`),
and a panel draw maps through `_mapped` with the policy frame. Pass 2 calls these again, and
`with_treatment` repeats its arm check (`np.unique`, a sort over `n`). The cost line names only
"one permutation and one band mapping". A support callable that is not a pure function of its
frame would give pass 2 a different data set from the one pass 1 checked.

Remediation: add support evaluation and the arm check to the cost line, state that a declared
support is evaluated twice per draw and must be a function of its frame, and give W1's vector
fixture a support function that counts its calls (expect two per draw).

### 7. Minor (G1). Name the runner and write the difference formula

M2 (1m, 100 refits) at a few seconds per refit is about 5 minutes per run. A 5-pair pilot plus at
least 7 acceptance pairs in two arms is over 90 minutes, which plan 2.2 sends to a runner thread.
The memory rule applies "the plan 2.2 formula to the paired RSS difference", but 2.2's formula is
written for log ratios.

Remediation: assign M1 to M3 to a runner thread under the study-runner rules. Write the rule
out: n is the smallest count of at least 7 with
`t(0.975, n-1) * s_80 / sqrt(n) <= (mean pilot reduction - floor) / 2`, REVISE above 30, and
acceptance reads the lower 95% bound of the mean paired reduction against the floor.

### 8. Nit (G1). Locators and wording

The subset branch is `refute.py:5599-5615`, not `:5568-5576` (that range is the `seed_spread`
block). Pass 2 on a panel must rebuild the known mechanisms from the regenerated draw
(`placebo_known_mechanisms`, `:4863-4865`), not only the treatment. The structural refusal
carries no draw number (`_structural_refute.py:216-226`), so W3 compares reason and condition
there. A banded placebo and a non-banded placebo cannot both appear in one call, so W2's later
test on S3 fixtures is `random_common_cause` or `subset`.

## Findings: G2

### 9. Major (G2). Overturn the keyword: preview as a separate operation, as part I did

The plan asks for this decision. Part I put the estimate preview beside the operation it prices,
not inside it: `IdentifiedEffect.planned_fits()` and `CausalStudy.planned_fits()` take
`estimate`'s arguments and refuse what it refuses before its first learner (`study.py:5382-5407`,
`:6569-6600`). A `preview=True` keyword breaks that symmetry. It also makes the return type depend
on a flag, which the facades cannot express (`DiagnosticsFacade.refute(self, **kwargs) -> Any`,
`assessment.py:3628`), and it files a `PlannedRefits` in the assessment cache under
`diagnostics.refute`, where the eviction rule, `run_all` and replay records read refute answers.
G3 then adds `checkpoint=` and `progress=`, which mean nothing beside `preview=True` and would need
a refusal of their own.

The plan's argument against a separate operation is the routing. That routing can be shared: the
facade method binds `refute`'s signature (`_bind_arguments("refute", ...)`), calls
`self._require("refute", kwargs)` and `_validate_refute_arguments`, then calls
`cleverly.validation.planned_refits(result, **kwargs)`. The library function and `refute()` call
one request parser and one preflight function, so the two cannot drift.

Remediation: name the operation `planned_refits` on the function and on each facade, returning
`PlannedRefits`. If a capability row per facade method is enforced, generate it from `refute`'s
rows by one function, not by a second table. If the keyword is kept anyway, the plan must answer
the cache, `run_all`, typing and G3-combination points above.

### 10. Major (G2). The subset preview reads draws from the wrong generator position

`DEFAULT_TESTS` is `("placebo", "random_common_cause", "subset")` (`refute.py:174`). The subset
draws come after 20 placebo draws and 20 noise columns on the shared generator, whose consumption
varies (rejection in `permutation` and the ziggurat `normal`; `_drawn_treatment` retries up to
1000 times, `refute.py:4758-4781`). A private generator "seeded like refute's" draws different
subsets. The structural subset refusal (`:5601-5605`) is then checked on draws `refute` never
makes, so refusal parity fails, and "draw 1's subset" prices a draw that does not occur.

Remediation: either replay every shared-generator draw fit-free in run order (banded sets, the
placebo data including the kernel draw, the noise columns), and state the cost at 100k, or
declare the structural subset refusal not previewed (the record's notes say a refit may still
refuse) and price subset without the draw (finding 11). Add to W3 a structural case with
`subset` after `placebo` whose refusal depends on the draw, with a mutation control that seeds
the subset preview from the initial state and must fail.

### 11. Major (G2). The "exact" labels do not follow from part I's counts

Part I's exact rows read per-fold class counts and constant binary targets (part I plan 3.2;
`_nuisance.py:1169-1186`), so they depend on the treatment, the outcome and the fold labels. Most
test rows change one of those:

- placebo refits a changed treatment at refute's `seed` with no frozen folds or frozen seeds
  (`refute.py:5442`, `:5366-5392`), while `refit_plan` prices the fit's own seeds with
  `frozen_seeds` (`_planned_fits.py`, `refit_plan`); a tuned banded policy fits its cap on the
  refit's split (`:4898-4902`);
- each generated draw refits a new outcome at its own child seed (`:3428-3434`), so the folds and
  any constant binary fold differ by draw;
- subset and bootstrap draws differ by draw, so draw 1's count is neither exact nor an upper bound
  for the others.

A counting witness at `n_replicates=3` on benign fixtures can pass these labels by luck.

Remediation: per test, either price every draw fit-free, or count at nominal caps with no
constant-fold skip and mark the row upper with `min_fits`, as part I does for bootstrap
replicates. Only the noise refits (fit seed, frozen seeds, frozen structural folds) and the
one-off fits (negative control, future treatment) can be exact. Add nonzero witnesses to W1: a
fixture where a permuted treatment or a generated binary outcome turns one fold constant, so an
"exact" label on that row fails.

### 12. Minor (G2). The adaptive-trial row contradicts refute

`refute()` refuses an augmented-trial fit before anything else (`refute.py:5235`;
`_trial_family.py:118-138`; X104's capability row at `assessment.py:686-691`). The adapter table
prices it through `refit_plan`'s trial branch. Refusal parity requires the preview to refuse it the
same way. Put the case in W3.

### 13. Minor (G2). Continuous survival refits drop the bootstrap; `refit_plan` counts it

The adapter refits `estimator._for_estimate_refits()` (`_continuous_survival_refute.py:301`),
which removes the bootstrap (`survival/engine.py:879-894`). `refit_plan` prices `_planned_refit`
on the estimator itself, and `_planned_fit_data` adds every bootstrap replicate
(`survival/engine.py:1012-1024`). With `n_bootstrap = B` the preview overcounts by `B + 1` times.
The adapter's placebo refits at refute's seed and its noise refits at the fit seed
(`:341-346`, `:403`).

Remediation: price `_for_estimate_refits()._planned_refit(...)` at each test's own seed, and add a
W1 fixture with `n_bootstrap > 0`.

### 14. Minor (G2). Say where the variable-importance total lives

`CandidateReports` (X104 `assessment.py:5063-5100`) is a mapping of reports with `to_frame()`. It
has no sum. Define the total (a property on `CandidateReports` when every report is a
`PlannedRefits`, or a combined record), what `to_frame()` stacks, and which test pins it (W7).

### 15. Nit (G2). Give the 2% bound a consequence

The preview-cost bound is "declared" but descriptive over 3 pairs. Say what a miss means: a note
in the packet, or a revision of the subset-replay choice in finding 10.

## Findings: G3

### 16. Major (G3). The request key names a method two of the target families lack

The digest reads "the result's `_cache_token()` ... and the longitudinal and continuous-survival
equivalents". Only `TMLEResult` defines `_cache_token` (`estimators/base.py:1863-1874`).
`LongitudinalResult` (`longitudinal/estimator.py:1813`) and `StructuralNestedMeanResult`
(`longitudinal/structural.py:2105`) do not, yet the five tests run on longitudinal fits, and
`bootstrap_stability` runs on structural ones (`refute.py:3803-3804`). The continuous-survival
adapter runs none of the five tests. `config` enters the token as `repr`, so a custom learner whose
repr holds an address (`<function ... at 0x...>`) gives a new digest in every process, and every
resume refuses. W1 resumes in the same process and cannot see this.

Remediation: specify the key per family: estimator class, a canonical form of its configuration
(through `_assessment_cache._normalize`, which hashes arrays), the data fingerprint, the repeat or
structural fit seeds, and each estimate's psi and SE. Add a W1 case that interrupts in one
subprocess and resumes in a fresh one.

### 17. Major (G3). Record the environment in the request

A resume after a NumPy, SciPy or scikit-learn upgrade mixes draws from two versions, and the
result equals neither run. CLAUDE.md lists keys and branches on external library versions as
permitted, not compatibility code.

Remediation: write `cleverly.__version__` and the NumPy, SciPy and scikit-learn versions into
`request.json`, refuse a resume when any differs, and say so in the refusal and docstring. W3 adds
a case with a tampered version.

### 18. Major (G3). One directory cannot serve every variable-importance candidate

The X104 facade calls each candidate's `refute(**kwargs)` with the same arguments
(`_importance_assessment.py:291-305`). With one `checkpoint`, the first candidate writes
`request.json` and the second candidate's digest differs, so it refuses with
`INVALID_DECLARATION`.

Remediation: have the variable-importance facade pass each candidate a subdirectory named for the
candidate (or refuse `checkpoint=` there, naming the direct call), give `RefutationProgress` the
candidate name, and add a facade witness.

### 19. Minor (G3). The bootstrap resample does not come from `default_rng(child_seed)`

`_CopyFolds.sample` draws the resample from `default_rng(draw.sequence)`, the spawned
`SeedSequence` (`inference/bootstrap.py:127-134`, `:723-732`). `draw.seed` is a 32-bit digest
of it that seeds the refit and the measurement-error perturbation. The plan's sentence "each
draw's generator state is `default_rng(child_seed)`" is wrong for these two tests, and the
per-draw seed check is a weak identity check there.

Remediation: correct the text. State that bootstrap correctness rests on the root seed, the draw
count and the resolved resampling (`"auto"` resolved to `iid` or `cluster`), all of which go in
the digest.

### 20. Minor (G3). Fix the merge and the callback's place in the failure contract

- Store the raw records and failures of `_run_empirical_refits`, before the ratio filter that
  moves nonpositive estimates to failures (`refute.py:4104-4119`).
- Rebuild `records` and `failures` in replicate order, as the uninterrupted loop appends them.
- Call `progress` after the draw's file is renamed into place and outside both `except Exception`
  blocks (`:3410-3449`). Inside them, a user's stop would become a retained failure.

### 21. Minor (G3). A resumed answer can become evictable

`_cached` files an answer as non-evictable when its computation marked learner fits
(`_assessment_cache.py:162-188`; `utils/random.py:43-45`). A resume that loads every draw fits no
learner, so its answer can be filed evictable where the uninterrupted run's answer is pinned.
After eviction, a call without a checkpoint refits, and a nondeterministic learner returns another
answer under the same key. Mark loaded draws so the answer stays pinned. Apply the key-drop of
`checkpoint` and `progress` to the alias filing too (`assessment.py:2872-2883`), and say how
`run_all(arguments=...)` treats them.

### 22. Minor (G1 W1, G3 W1, G5g). `==` on the result is not a bitwise comparison

A frozen dataclass compares its fields as tuples. Two `nan` floats from separate computations are
different objects, so a result with a `nan` reading compares unequal. Separately, `-0.0 == 0.0`
holds, so `==` is weaker than bitwise. Compare by a field walk that views each float as
`np.uint64` (or `struct.pack("<d", x)`), with tuples and strings compared exactly.

### 23. Minor (G3). W4 needs a real baseline

"The existing tests pass unchanged" is not a baseline comparison. Use finding 2's in-process
reference for the five tests without the keywords, and assert that no file is written.

### 24. Nit (G3). Canonical forms and the checkpoint shape

Use `_assessment_cache._normalize` for the process and declaration rather than `repr`. NumPy's
array repr elides the middle of a large array, so two processes holding different arrays could
share a repr. Cast NumPy integers before `json.dump`. Consider giving `RefutationCheckpoint` the
`load`/`save` shape of the shipped `ReplicationCheckpoint` protocol (`validation/simulation.py:167-296`),
so both checkpoints read alike; the JSON choice stays.

## Findings: G5c

### 25. Minor (G5c). Record the pilot that sets the threshold

`fut.py` is in the evidence directory, but its output is not. The 4.17 s of 4.54 s figure is
unrecorded, and it is a profiled time, which the procedure separates from latency. My probe agrees
on the mechanism: at 20k the control fit takes 0.97 s with the band and 0.07 s without, with
identical results (see "How the checks were made").

Remediation: add `fut.py`'s raw output and an unprofiled 5-pair pilot at 100k on the measurement
fixture, then size n by plan 2.2 against the 5.0 threshold.

### 26. Minor (G5c). Make the bitwise witness unable to pass vacuously

A control fit with one estimate builds no band in either arm, so equality there proves nothing.
Each fixture asserts that the baseline control fit built a band (`simultaneous is not None`), and
a counting hook on `simultaneous_bands` sees none in the candidate. Mutation control: leaving
`simultaneous` on must fail the count.

### 27. Minor (G5c). The history memo is below the plan's own threshold

The memo removes 39 ms (1%), below the 5% rule the plan declares. The stated reason, "free once the
memo exists for the learner statement", does not hold: the learner statement reads the template,
not the history. Drop the memo, or keep it as a no-claim tidy. If kept, create it before
`_first_refusal` (`refute.py:5285`, `:1380`), and note that the facade's `_require` resolves
refusals in a separate call.

### 28. Nit (G5c). Name the warnings that go away

Warnings raised inside the band code no longer reach the caller. List any the band can emit on a
control fit and say that they disappear.

## Findings: G5g

### 29. Major (G5g). `simultaneous` is read outside the band, and the band gate is reachable on a refit

The plan's argument is about the band site: computed after the estimates, from its own seed. That
holds at `tmle.py:3407-3466` and `longitudinal/estimator.py:8149-8178`. But the flag is read
elsewhere in fit paths:

- the pre-fit `refuse_after_repeats` (`tmle.py:2963-2975`);
- the longitudinal memory guard's prediction (`longitudinal/_memory_guard.py:1160-1162`), which
  is data dependent and reads `available_memory()`;
- the policy-variance conflict list (`longitudinal/estimator.py:5270-5280`);
- the collaborative setting refusal (`longitudinal/collaborative.py:1896-1900`);
- the longitudinal bootstrap band (`longitudinal/estimator.py:7600-7615`).

Inside the TMLE band block, `refuse_after_repeats` (`tmle.py:3423-3430`) runs only after the
data-dependent gates (`out_of_range`, `constant_arm_members`, `band_member` statuses, `:3407-3416`).
A fit with `repeats > 1` and one estimand that expands to several estimates (baseline strata) can
pass when its band was skipped. A placebo or subset refit that clears those gates then raises in
the baseline: inside refute's `refit` closure this aborts the call, and inside
`_run_empirical_refits` it is retained as a failure. The candidate succeeds. The plan's sentence
"`refuse_after_repeats` cannot fire on a refit of a fit that passed it" is therefore false in
general.

Remediation: turn the band off only on refits of a result that built its band
(`result.simultaneous is not None`). That implies the gate passed with the same repeats, so the
in-band refusal cannot fire on the refit. List every read of `simultaneous` in each adapter's fit
path and show why each leaves the refit's estimates and refusals unchanged. Add a nonzero witness:
a repeated, stratified fit whose band was skipped, with a refit that would band, showing the rule
leaves it untouched. If any reachable difference remains, declare the plan 2.1 (b) contract
before implementation, with the plan 2.4 replay.

### 30. Major (G5g). The 1.5 threshold has no pilot

No G5g pilot output is recorded. The script `band.py` fits `identify(ATE())`, which reports only
`ate` and builds no band (my probe at 20k), so it could not have shown a refit band. The
projection ("about 4 s of band per refit") is carried over from G5c's control fit with five
estimands. The common `CausalStudy` path with one estimand gains nothing from G5g.

Remediation: record an unprofiled 5-pair pilot on the actual G5g fixture (a direct `TMLE` with
`ate`, `rr`, `or` at 100k, and an `LTMLE` with two regimens and its default band), size n by plan
2.2, and state the scope: multi-estimate fits with the default band only.

### 31. Minor (G5g). Settle adapter coverage now, using the hooks that exist

The option table defers continuous survival and structural to implementation. The continuous-time
engine already has the hook for "refits that read only estimates", `_for_estimate_refits`
(`survival/engine.py:879-887`). It drops the bootstrap and keeps the band (`:833`), which is the
place to drop the band too. Structural fits set `settings.simultaneous = False` for internal fits
(`longitudinal/structural.py:1777`), and the longitudinal bootstrap replicates do the same
(`longitudinal/estimator.py:7778`, `:7792`). Reuse these instead of a new shallow-copy pattern,
and cover the negative-control `_control_estimator` path and `frozen_rule_replay`, which wraps the
estimator (`refute.py:5385`).

### 32. Nit (G5g, G5c). State the study check now

All four refuter calibration studies fit with `simultaneous=False`
(`tests/studies/refuter_calibration_point.py:495`, `_longitudinal.py:509`, `_band.py:564, 575`,
`_continuous_survival.py:373`), and none runs `future_treatment`. Replace the conditional in
"Studies" with that statement.

## Findings: G5 below-threshold verdicts

### 33. Major (G5a, G5b, G5d, G5e, G5f). The recorded profiles cannot support the attributions

`prof.py` prints the first 9,000 characters of the stats, so each file stops after 55 to 60 lines
and holds no caller or callee section. The figures the verdicts cite (the `hstack` at 4.5 ms,
`with_outcome` validation at 12 ms, the 9 ms resample, column lookups under 0.1 ms, the `cumsum`
under 1 ms) are not in the evidence. Some shares can be rebuilt by subtraction (noise:
0.433 s refute against 0.424 s in refits over 2 draws), but the split inside a draw cannot.

Remediation: rerun with full output (`print_callers` and `print_callees` for the named functions,
untruncated), record the command and environment, and quote each verdict's numbers from those
files.

### 34. Major (G5d, G5e). The pilot covers point targets only

Plan 3.7's item ("`simulated_outcome` caches process components invariant across draws") lives
where the pilot did not look. On a point target the mean is already computed once, as the plan
says. `_LongitudinalGenerated.draw` recomputes the treatment codes, their `cumsum` and
`_generated_adjustment(self.process, data)` in every draw (`refute.py:2205-2210`). The survival
target (`_SurvivalGenerated`, `:2538`) and the longitudinal plasmode (`_LongitudinalPlasmode`,
`:2252`) were not profiled either.

Remediation: profile `dummy_outcome`, `simulated_outcome` and `plasmode` on a two-node
longitudinal fit at 100k, and a survival target. Record a verdict only for what was measured;
scope the point verdicts as point verdicts.

### 35. Minor (G5a, G5b, G5e). The memory half of the storage items was not measured

Three of the plan 3.7 items are about storage (reuse of immutable input storage, covariate
storage, encoding copies). The pilot timed them at six covariates. The 20 MiB clause counts only
retained arrays and cannot see a transient full covariate copy per draw
(`with_extra_covariate`, `refute.py:4983-4996`). Add a per-draw incremental `tracemalloc` peak at
p = 6 and at a wide p (for example 200) at 100k, and judge the storage items on it.

### 36. Minor (G5). Say how the threshold was chosen

The threshold is declared after the pilot, and G5b sits exactly on 5%. The plan then decides G5b by
the invariance clause. That is allowed (the procedure forbids choosing after acceptance results,
not after a pilot), but say so, cite K6 for the practice, and note that the cheap learners make the
share conservative only for per-draw work that scales like a refit.

### 37. Minor (G5b, G5c). Specify the two information items

G5b's statement of the control learner and family is named but has no section, text or witness.
G5c's has one sentence. For each, give where the text goes (`detail` or a condition), how the
learner is named (as a result summary names it), the tests that pin `detail` strings and need
updating, and a witness for the classifier-to-pseudo-learner fallback (`refute.py:4712-4716`).

## Checks with no finding

- G1's replay is exact for every draw function it replays (probe above). `numpy.random.Generator`
  keeps no state outside its bit generator. `has_uint32` and `uinteger` travel in the state dict.
  No replayed draw calls `spawn`, whose counter lives outside `state`.
- G1 keeps `refute()`'s consumption order at S2 and S3, since pass 1 sits exactly where today's
  list is drawn. The refusals keep their order, because `_guard_subset` and
  `structural_subset_refusal` return the first failing draw in draw order and a call that refuses
  discards the generator. X104 does not touch `validation/refute.py` or
  `_continuous_survival_refute.py`.
- G1's allocation bounds for S1 (112 MB at 1m, 560 MB at `R = 100`) match the formula, and the M1
  and M2 floors are 80% of them.
- G3: the generated and bootstrap tests never read the shared generator, and each draw is a
  function of the fit, the request and its seed descriptor. Python's `json` writes floats with
  `repr`, which round-trips every finite double. `_PlasmodeLaw.fit` is deterministic
  (`LogisticRegression(C=inf)`), so a resume rebuilds the same law in the same environment.
- G2: X104 makes `refit_plan` refuse `StructuralNestedMean` as `implementation_gap` naming X106,
  and pins it in `UNPREVIEWED` as `"X106 part (g)"`. The facade cache keys on `preview`, so W6
  holds as stated.
- G5c is bitwise on the control fit's reported numbers (probe above). The band reads its own
  `random_state` after the estimates, and `inference_status` is fixed before it.
- G5's below-threshold shares that can be rebuilt from the recorded totals (noise 2%, negative
  control about 5%, simulated 1.5%, plasmode about 14%, measurement error 6.5%) agree with the
  plan's table.
