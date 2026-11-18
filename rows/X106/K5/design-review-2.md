# X106 part K5 design review 2

Stage: **plan review, second round** (procedure "Review the plan before implementation"). Reviewed:
`rows/X106/K5/comparison-plan.md` rev 2, against [design review 1](design-review.md) and the
disposition table at the end of the plan. Binding context: `rows/X106/plan.md` sections 2 and 3.11
(K5 row), `external-review/scaling-assessment-2026-11-14/review-procedure.md`. Code: baseline
cleverly-tmle main `70ccd44` (worktree `/tmp/claude-0/k5/base`); candidate `1ca7ee8`
(`src/cleverly/estimators/ep.py`, `src/cleverly/interventions/_rule_learners.py`,
`tests/unit/test_ep_contract.py`, `tests/unit/test_ep_sieve_reuse.py`). Harness: the plan's text
for `rows/X106/K5/evidence/2026-11-18/`, not `child.py`'s current digest, which is being extended
in parallel. Reviewer: Opus design review, 2026-11-18. An implementation review of the same code
runs separately; this review covers design, cells, thresholds, counts and whether each witness can
fail.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdicts

| component | verdict | gating findings |
| --- | --- | --- |
| K5a one family design per multi-size row set | READY | none (review 1's 1, 2, 3, 7, 10 and 11 are adopted in plan and code) |
| K5b debiasing inputs read once per nuisance fit | READY | none |
| Measurement plan (cells, stages, thresholds, counts) | REVISE | 1, 2, 3, all plan-text changes before any pilot run |
| Witnesses | REVISE | 4, 5 (nits 6 to 8 optional) |

Counts: **blocker 0, major 0, minor 5, nit 4.**

### Review 1 dispositions

| review 1 finding | adopted in plan | adopted in code and tests | remark |
| --- | --- | --- | --- |
| 1 single-size reads evaluate the family | yes | yes: `_designs(..., shared=len(sizes) > 1)`; final curves and the fixed paths pass no family | the fixed-size guard counts two member evaluations (`test_a_single_size_never_evaluates_the_family`) |
| 2 subclasses nested | yes | yes: `type(basis) in (...)`, `type(...) is` for composites | subclass witness and `isinstance` mutation control present |
| 3 fold state outlives its fold | yes | yes: `del predict, held` in `cross_validated_risks` | the weak-reference witness fails under the mutation (checked); see nit 7 |
| 4 refusal witness blind | yes | yes, both error types | the witness fails without the `except` by construction |
| 5 shared arrays writable | yes | yes: read-only family, read-only piece views | both write controls fail when the flag is dropped (checked) |
| 6 layout control BLAS-dependent | yes | partly | the unit test omits strides and `f_contiguous` (nit 6); the fit-level skip tests a proxy, not the fit (finding 5) |
| 7 held-out design for a declared learner | yes | yes | no witness can fail on it (finding 4) |
| 8 B cells and digest | yes | harness text only | adequate: the EP result carries `inference_status="no_interval"`, so the listed fields cover its output |
| 9 margins, shared pairs, stages | yes | n/a | the A2 threshold was lowered on a wrong calculation (finding 1); N5's counts conflict with the plan's rule (finding 3) |
| 10 resolution order | yes | yes for `EPEstimator` | `ep_fold_curve` resolves eagerly at the top of its CV path, not "when the cache is built" (nit 9) |
| 11 exactness wording | yes | n/a | none |
| 12 work-guard scope | yes | yes | `2F + 2`, fixed size, `ep_fold_curve` `2F + 1` all asserted |
| 13 weak references, D2 duplicate | yes | yes, on `SieveDesigns` | `_FitState` holds its `SieveDesigns`, so a live state implies a live design object; tracking one suffices |

## How the checks were made

Small checks only, on this container, `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1`, the repository
venv, each arm imported through `PYTHONPATH=<arm>/src` with `cleverly.__file__` printed. Nothing
was timed for a conclusion. Scripts are in `/tmp/claude-0/k5/review2/`.

- **A clean copy of the candidate.** The working tree of `/home/user/cleverly-tmle` carried an
  uncommitted edit during this review (`del predict, held` replaced by `pass`, presumably the
  implementation reviewer's mutation run). Every check below ran on `git archive 1ca7ee8` extracted
  to `/tmp/claude-0/k5/review2/cand`, and mutations on copies of it (`mut`, `mut2`, `nogc`).
  `pytest tests/unit/test_ep_sieve_reuse.py` there: 40 passed in 6.6 s.
- **Release mutation (`mut`).** With the `del` removed, `test_no_fold_state_outlives_its_fold`
  fails with `[0, 0, 2, 2] == [0, 0, 0, 0]`. With `gc.collect()` removed from the entry probe
  (`nogc`), the unmutated candidate still passes: the release is by reference count.
- **Rule learner release (`rule_release.py`).** Live `SieveDesigns` at entry to each
  `_size_step_nuisance` call in `rule_fit()`: all 15 zero on the candidate; on `mut`,
  `[0, 2, 2, 2, 2]` per outer fold. No fast-suite test probes this path (nit 7).
- **Read-only mutation (`mut2`).** With `design.flags.writeable = False` removed, both
  `test_the_shared_family_design_is_read_only` and
  `test_a_size_step_that_writes_into_a_shared_input_raises` fail.
- **Layout flags (`layout_flags.py`).** All 86 members of the witness's `NESTED` families, at 37
  rows and at 1 row: `at(member)` equals `member.evaluate` in dtype, shape, strides, both
  contiguity flags and bytes.
- **Declared learner (`learner_guard.py`).** `ep_fit(frame(), final_learner=LinearRegression())`
  with 3 folds makes `Additive.evaluate` calls of `[13, 13, 13, 13, 5]` terms: `check`, three
  training families, the chosen member, and no held-out evaluation (`F + 2`).
- **Read-only pieces with a tree learner (`hgb_ro.py`).** A weighted CV fit with
  `HistGradientBoostingRegressor` as final learner gives the same chosen size and predictions on
  both arms.
- **Counting arithmetic (`margins.py`).** `n` from the plan 2.2 formula for the stated pilot
  ratios and thresholds (finding 1).
- **Probe records.** `evidence/2026-11-18/results.jsonl` and `probe1m.log` read for the 1m figures
  the plan quotes (finding 2).

## Findings

### 1. Minor (measurement plan). A2's threshold was lowered from 1.05 to 1.03 on a wrong calculation, and the plan's own margin arithmetic is also wrong

The disposition of review 1 finding 9 reads "A2 threshold 1.03 given the observed 1.08". Review 1
said that with a pilot near 1.08 against 1.05 "a pilot `s_80` above about 0.016 then needs more
than 30 pairs". That is the bound for `n = 7`, not for 30. Under the plan 2.2 formula, a pilot of
1.08 against 1.05 sizes n at or below 30 for any `s_80` up to about 0.038; at `s_80 = 0.03`, n is
20. The rev 2 sentence "a pilot `s_80` up to about 0.03 still sizes n at or below 30" against 1.03
is also off: the bound there is about 0.063, and `s_80 = 0.03` gives n = 9. So the threshold was
loosened to fix a problem that the numbers do not show. A threshold chosen to sit under a
candidate's observed ratio is not a "practical improvement threshold" in the procedure's sense. The
plan itself says the public gain is negligible with the default learner library. The plan also does
not keep the rev 1 value, which the procedure asks a revised plan to retain.

Fix: restore A2 to 1.05 and record that rev 1 had 1.05. If 1.03 is kept, justify it as a
minimum useful size without reference to the observed ratio. Alternatively, make A2 descriptive
and rest the claim on A1 and A3, with N1 and N4 bounding `fit`. Replace the margin sentence with
the correct figures (at 1.05: half-margin 0.014, `s_80` up to about 0.038 for n at most 30; A1 at
1.15 against 1.10: up to about 0.060).

### 2. Minor (measurement plan). The 1m probe is misreported and its conclusion is unsupported

The plan says "One 1m pair (`probe1m`) gave `ep_own` 49.2 s against 49.4 s at baseline ... the gain
is within noise". `results.jsonl` holds two pairs, both on `d96349b`. In pair 0 the baseline's
`ep_own` is 49.2 s and the candidate's 49.4 s, so the plan has the arms reversed. In pair 1 the
baseline took 53.0 s and the candidate 44.9 s (ratio 1.18). Review 1's single 1m runs on rev 1 gave
45.2 s against 39.0 s (1.16). One pair out of three shows no gain, so "at 1m the Newton solves and
least squares dominate" does not follow, and it presets D1's reading. The RSS figures quoted are
pair 0's; pair 1 gave 1,282 MiB at baseline against 1,158 MiB.

Fix: report both pairs with the commit they ran on, and say they are uncounted and from a shared
machine. Drop the explanation and leave the 1m effect to D1.

### 3. Minor (measurement plan). N5's pair counts conflict with the plan's own counting rule

N5 asks for "at least 3 pairs, sized by the formula". The counting paragraph fixes n as "the
smallest count of at least 7", as plan 2.2 does. D1's 1m pairs "count toward N5", and the seed list
gives seed 510 to the pilot of "N5 and D1 1m". If D1's 1m pairs run under the pilot seed, pilot
pairs are counted, against R6. Two cells judge two metrics each (N1: `fit` and incremental RSS; N4:
`fit` and peak RSS), and the plan states which n applies only for A1 and A2. N4 gives its RSS
bound no absolute floor, where N1 and N2 have 20 MiB.

Fix: make N5 at least 7 counted pairs at seed 520, after a 5-pair pilot at seed 510 that does not
count. Either let D1's 1m rows be N5's counted pairs, or give D1 its own descriptive seed. State
that a cell judging two metrics uses the larger n, and give N4's RSS a 20 MiB floor.

### 4. Minor (witnesses). No witness can fail on the declared-learner skip of review 1 finding 7

The fold predictors return `curve.predict(held)` before building the held-out design when
`curve.learner` is set. The plan says "the `learner` bitwise cell and the rule learner's witness with
a declared learner cover it". Neither can fail when that branch is removed. Building the held-out
design changes no output, and the rule learner's fast-suite witness has no declared-learner case.
Only the refusal-order case of review 1 would show the difference, and nothing exercises it.

Fix: add a declared-learner case to the work guard. Inside `EPEstimator.fit` a CV fit with `F`
folds and a final learner makes `F + 2` evaluations: `check`, `F` training families and the chosen
member (`[13, 13, 13, 13, 5]` at `F = 3`). Without the branch it makes `2F + 2`. Add the same for
`ep_fold_curve` with a declared learner (`F + 1` per call instead of `2F + 1`).

### 5. Minor (witnesses). The fit-level layout control skips on a proxy, not on the fit

`test_the_layout_mutation_moves_a_fit` skips when a 500 by 9 product agrees in both layouts, then
asserts that the fit's CV risks moved. The fit's arithmetic is not that product (`design @ beta` at
up to 13 columns, the debiasing products, `lstsq`). On a BLAS where the proxy differs but the fit's
products agree, the test fails the fast suite spuriously, which review 1 finding 6 set out to
prevent. It runs and passes here.

Fix: fit both ways and `pytest.skip` when `moved == kept`. Drop the proxy.

### 6. Nit (witnesses). The unit layout witness compares less than the plan says

The plan says the nesting witness compares "bytes, dtype, shape, strides and both contiguity
flags". `assert_same_design` compares dtype, shape, `c_contiguous` and bytes. All 86 members agree
on strides and `f_contiguous` today, including 1-row and 1-column designs, so nothing is wrong now.

Fix: add `strides` and `flags.f_contiguous` to `assert_same_design`.

### 7. Nit (witnesses). Tighten the release witness and extend it to the rule learner

`test_no_fold_state_outlives_its_fold` calls `gc.collect()` before counting live objects at each
nuisance-fit entry. A future reference cycle would then pass the test while keeping a fold's
arrays alive in a real fit until the cyclic collector runs. The candidate passes without the
collect. The witness also probes only `EPEstimator._nuisances`. `ep_fold_curve` releases correctly
through the same `del`, and the same mutation shows `[0, 2, 2, 2, 2]` there, but no test would
catch a rule-learner-only retention.

Fix: drop the entry `gc.collect()` and keep the one after the fit. Add a case that probes
`_rule_learners._size_step_nuisance` in `rule_fit()`.

### 8. Nit (witnesses). The rule learner's per-size comparison does not restore per-size pieces

The `uncached` fixture patches `SieveDesigns.at` and `_FitState.pieces`. `ep_fold_curve` caches its
pieces in a local dict, which the fixture does not reach. So
`test_the_ep_rule_learner_equals_its_per_size_fit` compares the design part of the change only.
K5b in the rule learner is checked against the baseline only by the harness B cells (`rule` at 10k
and 100k). It is bitwise by construction (the same function on the same fit), so the risk is low.
The plan's witness text implies the fixture covers both.

Fix: say so in the plan, or route the rule learner's pieces read through a module-level helper the
fixture can patch.

### 9. Nit (plan text). Lifetime and resolution sentences

"In `check` the family and one copy coexist where today one member and `matrix_rank`'s SVD copy
do": in the candidate the family, the member's `take` copy and the SVD copy coexist. Within a fold
the held-out family design is live as well as the training family. In `ep_fold_curve` the largest
member is resolved at the top of the CV path, before the first inner nuisance fit, not "when the
shared cache is built". It is unreachable from the public call (review 1 finding 10), so only the
sentence needs changing.

Fix: correct the three sentences. N5 measures the memory.

## Checks with no finding

- Under cross-validation `sizes` is `1..max_size` and `_designs` resolves `member(max_size)`, so
  the shared family is never wider than the widest member read and `size_refusal` cannot fire
  where the family is built.
- `del predict, held` follows the last use of both names in the loop body. It is shared by both
  callers and is result-neutral.
- Read-only piece views reach no stored result. `Debiasing` holds new arrays, `EPCurve` holds no
  data arrays, and the outer fit's views die with its `_FitState`. A tree final learner accepts the
  read-only weights (checked).
- Member designs read by `take` are fresh, writable copies. Writing into one affects no other size,
  so leaving them writable is correct. The write witness raises at the size where the family itself
  is handed out.
- The digest covers the EP result's output. The result reports no interval, so the hashed fit
  quantities, predictions, clipped share, status and warnings cover it. The `rule` and `ep_cate`
  digests cover inference where it exists.
- B cells now reach the compositions review 1 listed (weights, clusters, missing outcomes, size 0,
  a schedule, clipping, `Interactions`, 3 and 10 folds, one `ep_cate` key), each against the
  baseline.
- The isolation sentinel (`SieveDesigns` present or absent) differs between arms. Budgets suit the
  observed 1m fit of about 80 s.
- K5b remains bitwise by construction, and the lazy read keeps a single size's evaluation order.
