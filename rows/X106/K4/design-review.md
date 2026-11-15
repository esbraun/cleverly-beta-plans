# X106 part K4 design review

Stage: **plan review** (procedure "Review the plan before implementation"). Reviewed:
`rows/X106/K4/comparison-plan.md` rev 1. Binding context: `rows/X106/plan.md` rev 3 sections 2
and 3.11 (not reopened here), `external-review/scaling-assessment-2026-11-14/review-procedure.md`,
and the assessment fixture `estimators/probe.py` (case `point_iptw`). Code: cleverly-tmle main
`b2cc2573`; part I branch `origin/claude/project-thread-ld3koj` at `312806b8`. Reviewer: Opus
design review, 2026-11-15.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdicts

| component | verdict | gating findings |
| --- | --- | --- |
| K4 invariant cache across targeting updates (plan row's component), recorded "assessed, below practical threshold", not implemented | READY (the reading is supported; record it as finding 10 says) | none |
| K4a training-support preflight without full `np.unique` passes | REVISE | 1, 2, 3 |

Counts: **blocker 0, major 3, minor 7, nit 3.**

## How the checks were made

Small checks only, on this container (4 vCPU, thread variables at 1), not on the assessment's
machine class, so the numbers are diagnostic and count toward no pilot. NumPy 2.5.4 and
scikit-learn 1.9.1 from the repo venv. Scratch directory `/tmp/claude-0/k4-dr` was deleted
afterwards.

- **Profile at 1m** (the probe's data and `point_iptw` call, cProfile): fit 5.85 to 5.97 s. The
  preflight was 0.79 s: `TMLE._check_training_support` 0.67 to 0.74 s, of which four `np.unique`
  calls took 0.65 s, plus AdaptiveIPTW's own key loop (`missing_training_support` 0.085 s) and
  `refuse_untrainable_mechanism_pairs` (0.011 s). This agrees with the plan's shape; the plan's
  1.06 s total was a slower run. `np.unique` dispatched to `_unique_hash` on this NumPy (107 calls,
  0.79 to 0.86 s in all, 36 of them sklearn's class checks).
- **Invariant-cache reading**: per-fit totals of the candidates the plan names were
  `Folds.__iter__` 0.18 s, `one_value` 0.08 s, `_constant_design` own time 0.14 s; no other
  per-round function that reads no updated quantity appeared in the top 40 by own time
  (`column_stack`, `clip`, `nonzero` callers were checked: they stack predictions or iterate
  folds). Even counting all of `_constant_design` as invariant gives about 0.40 s of 5.9 s
  (ratio 1.07), and 0.25 of the 2.9 s targeting stage (1.09). Other configurations: a three-arm
  fit (1m, 9.29 s; more keys scale the invariant and the non-invariant work alike);
  `cross_fit=False` (1m, 2.01 s; no folds to iterate, and the preflight is skipped); clustered
  `id=` with 10,000 clusters of 100 rows (1m, 6.54 s). More rounds scale both parts in
  proportion. The "below practical threshold" reading holds in all four.
- **K4a prototype**: the plan's two changes were applied to copies of the baseline functions
  and timed against the baseline on the probe's prepared data and realized 3-fold split
  (captured at the `_check_training_support` call; median of 7). Unclustered 1m: 0.724 s to
  0.056 s (ratio 12.8). Clustered 1m (`id = arange(n) // 100`): 0.131 s to 0.059 s (ratio 2.2).
  The candidate's remaining time is the function's own masks (0.031 s) and
  `missing_training_support` (0.026 s).
- **`missing_training_support` alone** at 1m, 3 folds, one support entry of k values
  (min of 5): k = 2: 18.7 to 12.2 ms; k = 3: 16.7 to 10.9 ms; k = 10: 18.8 to 18.3 ms; k = 30:
  19.8 to 30.3 ms; k = 100: 22.4 to 86.1 ms.
- **Exactness of the `setdiff1d` replacement** on eight edge cases (NaN in `present`, NaN in
  `values`, duplicate NaN, `-0.0` against `0.0`, bool, int `values` with float `present`, int
  `present` with float `values`): identical bytes and dtype in every case, NaN included.
- **Cluster labels**: every library path that sets `data.cluster` was read (below, finding 4).
- **Part I**: `git diff` of `312806b8` against its merge base `132849b6` for `tmle.py`,
  `crossfit.py`, `iptw.py`, `ctmle.py`, `_rule_learners.py`, and `git diff 132849b6 b2cc2573` for
  the same files.

## Findings

### 1. Major (K4a). The clustered kernel threshold is not reachable, and the stage is not material there

The plan sets "lower 95% bound at least 3" for the clustered kernel. The prototype gave 2.2 at
1m. On NumPy 2.5.4, `np.unique` is hash-based and its cost follows the number of distinct labels:
over 10,000 cluster codes the four unit counts took 0.045 s in all, against 0.65 s over 1m
distinct row labels. The whole clustered `_check_training_support` is 0.131 s of a 6.54 s fit
(2%). Under plan 2.2 a pilot ratio at or below the threshold is a REVISE, so the cell would fail
by construction, and a threshold lowered after the pilot is not allowed.

Remediation: make the clustered cell a nonregression cell (upper bound on candidate over baseline,
as the public cells) with the bitwise witnesses carrying its correctness, or fix a threshold now
from this expectation, for example 1.5, and say that the claim is the unclustered kernel. State
that the cost depends on the label cardinality, not on n log n sorting (finding 13).

### 2. Major (K4a). The `missing_training_support` change gains almost nothing, slows many-valued supports, and is credited by the joint kernel

The second change saves about 6 ms per call at 1m with two or three values (18.7 to 12.2 ms),
because the baseline's `np.unique(values[train])` is already a cheap hash over few distinct
values. It breaks even near k = 10 values and is 1.5 times slower at 30 and 3.8 times slower at
100. The plan's premise that `present` "holds two or three values" is not true of every caller:
`SplitPlan.validate` passes `np.unique` of the treatment and stratum vectors
(`crossfit.py:1029`), `_rule_learners.py:295` passes `np.unique(treatment)`, and
`tmle.py:3609` and `:4088` pass every arm code. The one kernel cell times both changes together,
so the first change's 12-fold gain would be read as acceptance of a change that contributes
about 0.03 s to the fit and adds dtype and NaN routing.

Remediation (any one):
- Drop the second change. K4a's gain is the unit counts, and findings 5 and 11 then fall away.
- Or keep it behind a cap on `|present|` (for example at most 8, baseline otherwise), give it its
  own kernel cell with its own threshold, and add a many-value nonregression witness (for example
  30 arms) to the timing plan.

### 3. Major (K4a). The unit-count mutation control cannot fail for the reason the plan gives, and the real failure has no control

Mutation (a) compares `selected[1]` instead of `selected[0]`. When `selected.size >= 2` the two
are equivalent: `np.any(selected != x)` for any element `x` is true exactly when the labels are not
all equal. At size 1 it raises `IndexError`. It therefore cannot "fail the two-unit witness"; it
fails only a one-row-arm witness, and by an exception, not by a wrong decision. The failure that
matters, and that CLAUDE.md asks a nonzero witness to catch, is counting rows instead of
clusters: `np.count_nonzero(mask)` on clustered data, or the unclustered branch taken when
`data.cluster` is set. That passes every unclustered witness and every clustered witness in which
each cluster holds one row.

Mutation (b), "returns the first present value", fails only if the three-arm witness lacks a value
other than the first.

Remediation:
- Replace (a) with a variant that uses the row count for clustered data. It must fail the
  "one cluster holds every row of an arm" witness, with that cluster holding at least two rows of
  the arm, and the same for an outcome class.
- Add a variant that inverts the `data.cluster is None` test.
- For (b), require a fixture whose missing set is not the first value and has two entries, with
  `present` passed unsorted and with a duplicate, so order and deduplication are both pinned.

### 4. Minor (K4a). The cluster fast path assumes integer labels without checking

Every library path writes int64 codes: `encode_clusters` (`data/validate.py:670-676`, called at
`causal_data.py:827` for both `from_frame` and `from_arrays`), `CausalData.subset`
(`causal_data.py:1476-1489`, which C-TMLE's nested split uses at `ctmle.py:3052`), the bootstrap
occurrence codes (`inference/bootstrap.py:696-699`, reused at `validation/refute.py:3740`) and
the plasmode draw (`validation/_point_generated.py:916`). But `CausalData` is a public frozen
dataclass with no `__post_init__`, so `dataclasses.replace(data, cluster=...)` can supply float
labels. Where two rows share a NaN label the baseline counts one unit (`np.unique` collapses NaN)
and the candidate's `selected != selected[0]` counts at least two.

Remediation: take the fast path only when `unit_of.dtype.kind` is integer or bool, and the
baseline expression otherwise. Add a witness with float NaN labels supplied through `replace`,
and one through a clustered C-TMLE fit, whose nested split reads `subset`'s re-derived codes.

### 5. Minor (K4a). The callers of `missing_training_support` are not all listed

There are six callers: `crossfit.py:1034` (`SplitPlan.validate`, reached from `tmle.py:4470` and
`atmle_result.py:789`), `tmle.py:3609` (arm-indexed stacked contract), `tmle.py:3990`
(`_check_training_support`), `tmle.py:4088` (natural course, `present` bool `[False, True]` and
arm codes against a `-1.0` sentinel), `iptw.py:1197` (bool key indicators against `[True]`) and
`interventions/_rule_learners.py:300`. The plan names two. Moot if the change is dropped
(finding 2).

Remediation: list all six and give each a witness, or show that its `values` and `present`
dtypes fall in a class a listed witness covers.

### 6. Minor (K4a). The deterministic work guard cannot be built as written

`tmle.py` calls `np.unique` as an attribute of the shared `numpy` module, so it cannot be patched
"within the module" without patching every caller. Counted globally, the guard would also see the
candidate's own `np.unique(present)` in `missing_training_support` and the
`_super_learner_complement_shortfall` calls (`tmle.py:3781`, `:3793`) on fits that use a package
Super Learner.

Remediation: count `np.unique` calls on inputs longer than a fixed size (for example 1,000
elements) while `_check_training_support` runs, or patch the module's `np` name with a proxy.
State the expected counts: four on the binary unclustered fixture at baseline, none at the
candidate.

### 7. Minor (K4a). Supported configurations, library alternatives and cold or warm runs are not stated

The procedure's first, fourth and fifth fields need them. From the checks above:
- multi-arm: a three-arm fit at 1m makes five unit-count `np.unique` calls (0.64 s), so it gains
  more than the binary probe;
- `cross_fit=False` and any single-fold draw: the preflight returns early (`tmle.py:3840`), no
  effect;
- clustered: small effect (finding 1);
- vector treatment with categorical cells (`_fitted_cells`) and continuous treatment (no arms):
  covered by witnesses, not timed;
- C-TMLE: `_check_training_support` runs once on the selection partition and once per selection
  fold on a nested subset (`ctmle.py:3044-3060`), so it is a beneficiary the plan names but does
  not time.

Library alternatives: `np.unique` is already hash-based on the locked NumPy. `np.bincount` over
the contiguous cluster codes would give an exact distinct count in O(n + G). No dependency is
proposed. Cold or warm: no cache is involved.

Remediation: add these lines, and either add a descriptive C-TMLE public cell or stop listing
C-TMLE as a measured beneficiary.

### 8. Minor (K4a). The public nonregression cells have no direction or sizing

"Upper 95% bound at most 1.02" does not say which ratio. Plan 2.2 defines the acceptance ratio as
baseline over candidate, under which an upper bound of 1.02 would forbid the expected 1.13 gain.
K8's plan says "(candidate over baseline)". No pair-count rule is given for these cells (compare
A's design review, finding 11).

Remediation: state candidate over baseline, apply the 2.2 formula against the 1.02 limit with
REVISE above 30 pairs, and name the stage boundary (`fit` wall in a fresh subprocess after
imports).

### 9. Minor (K4a). The ladder is reduced without a reason

Plan 2.2's default is 100k, 300k and 1m with the pilot at 100k. The plan has only 1m cells and the
10k control, yet declares a 120 s budget "at 10k and 100k".

Remediation: say why 1m alone is the acceptance size (the unclustered unit count grows with the
number of distinct labels, and at 100k the preflight is not visible in the plan's own profile),
and either drop the 100k budget or add a descriptive 100k kernel row.

### 10. Minor (scope). The scope change needs a record outside this plan

K4's row asks for an AdaptiveIPTW cache. K4a instead changes `TMLE._check_training_support`,
which every point engine, C-TMLE and part I's preview share, and `missing_training_support`, which
`SplitPlan.validate` and ATMLE also reach. Keeping the change in K4 is sound: the bottleneck was
measured on AdaptiveIPTW, K1 has not profiled, and the change is bitwise. But "the X106 thread is
told" is not a record, and K1's plan could otherwise repeat or conflict with it.

Remediation: before implementation, have the X106 thread record in `rows/X106/progress.md` (or
the next plan revision) that K4 owns the preflight change and K1 excludes it, and that K4's
invariant cache is "assessed, below practical threshold" with this profile as evidence.

### 11. Nit (K4a). The NaN rationale is wrong, so its witness is vacuous

On NumPy 2.5.4, `np.setdiff1d` and the candidate agree on NaN in `present` and in `values`: both
treat NaN as absent, because `isin` compares with `==`. The baseline route for NaN is therefore
harmless but cannot be told apart by output. Moot if the change is dropped.

Remediation: drop the NaN route, or call it conservative and test that the route is taken by a
call count.

### 12. Nit (K4a). The fixture and kernel call should be copied exactly

The probe replaces the GLM outcome learner with `LinearRegression()` for AdaptiveIPTW
(`probe.py:41-42`), and the reduced regression falls back to it (`iptw.py:1357-1362`). GLM is not
used. The preflight passes `subject="cross-fitted AdaptiveIPTW"` (`tmle.py:3851-3860`), not
`"AdaptiveIPTW"`. The plan does not say how the kernel harness obtains the prepared data and the
realized split.

Remediation: copy the probe's call and the preflight's arguments, and name the capture method,
for example recording the arguments at the `_check_training_support` call of one fit.

### 13. Nit (K4a). The cost mechanism and the expected ratio are overstated

"Each sorting up to n row labels" describes NumPy before 2.3. The locked 2.5.4 hashes, and the cost
follows the number of distinct labels (finding 1). The expected kernel ratio "above 20" was 12.8 in
the prototype. That is still well above the threshold of 5.

## Checks with no finding

- **Invariant cache below threshold.** Supported at 1m for the probe, three arms, `cross_fit=False`
  and clustered data (see "How the checks were made"). Recording it as assessed and not
  implemented is consistent with plan 3.11's profile-first rule.
- **Unclustered count.** `_independent_units` returns `np.arange(n)` (`tmle.py:563-565`), so
  `np.unique(unit_of[mask]).size == np.count_nonzero(mask)` exactly, and the refusal's count stays
  exact for 0 and 1.
- **Clustered decision and messages.** With integer labels, "some label differs from the first"
  is exactly "at least two distinct labels". Taking the baseline expression otherwise keeps the
  0 or 1 count and so the refusal text. The `constant_outcome` branch (`count == 0`) is unaffected.
- **`_fitted_cells`.** It replaces `treatment` and `arms` with float cell codes before the loop
  (`tmle.py:3931-3934`). The unit-count change reads only the masks, so it is unaffected. The plan's
  witness covers it.
- **Returned `missing` array.** `np.unique(present)` filtered by a boolean mask has the same dtype,
  order and bytes as `np.setdiff1d(present, ...)`, which also calls `np.unique` on its first
  argument. Signed zero resolves the same way in both, because both deduplicate `present` with the
  same call.
- **Part I overlap.** Part I's diff does not touch the bodies of `_check_training_support` or
  `missing_training_support`, and does not change `crossfit.py`. Its preview reaches the preflight
  through `_repeat_draws`, so K4a speeds the preview too. Main has not changed these functions since
  part I's merge base. No conflict.
- **Study impact, rollback and owners.** Study impact and rollback are complete for a bitwise E
  component (plan 2.4). The implementation owner and review owner are named.

## Review 2

Stage: **plan review, round 2**. Reviewed: `rows/X106/K4/comparison-plan.md` rev 2, and, as a
check that the plan describes it, the implementation on `claude/x106-part-k4` at `0f12bcb8`
(`src/cleverly/estimators/tmle.py`, `tests/unit/test_training_support_counts.py`). Reviewer:
Opus design review, 2026-11-15. A READY here permits implementation; it accepts no optimization
claim.

### Verdicts

| component | verdict | gating findings |
| --- | --- | --- |
| K4 invariant cache, "assessed, below practical threshold" | READY | none |
| K4a training-support unit counts | READY, on one condition: the `progress.md` record (finding R2-1) lands in the same plans PR as rev 2 | none |

Counts for round 2: **blocker 0, major 0, minor 1, nit 3.** Every round-1 finding is resolved
(table below).

### How the checks were made

- Read rev 2 against each round-1 finding, and the diff `b2cc2573..0f12bcb8` (one helper,
  `_units_up_to_two`, and the two call sites; `missing_training_support` is untouched).
- Ran `tests/unit/test_training_support_counts.py` and `tests/unit/test_fold_policy_rules.py` at
  the candidate with `PYTHONPATH` set to the worktree's `src` (`cleverly.__file__` checked):
  127 passed.
- Three deliberate mutations, each applied to a scratch copy of the candidate and run against
  the same two files:

  | mutation | result |
  | --- | --- |
  | call site passes `clustered = False` (row count for clustered data) | 4 failed |
  | dtype guard removed (NaN labels go to the `!=` route) | 1 failed |
  | `labels.size >= 2` in place of "some label differs from the first" | 8 failed |

  Each one fails, so the witnesses can catch the failures round 1 named. The scratch copy was
  deleted.
- Confirmed that EP reaches the preflight through an inner `TMLE(...).fit` (`ep.py:1152`), and
  that DR-TMLE, C-TMLE and AdaptiveIPTW subclass `TMLE`, so the supported-configuration list is
  right.

### Round-1 findings

| # | resolution in rev 2 |
| --- | --- |
| 1 | The clustered kernel is now descriptive, with the reason given. Resolved. |
| 2 | The `missing_training_support` rewrite is dropped and recorded as below threshold. The diff confirms it. Resolved. |
| 3 | The new control is a row-counting mutation (`_rows_only`) checked against the unit witness. The public refusal witnesses also catch the call-site and size mutations above. Resolved. |
| 4 | Integer-dtype guard (`np.issubdtype(labels.dtype, np.integer)`; bool labels take the baseline route, which is exact) and a NaN-label witness. Resolved. The C-TMLE nested-subset witness was not added. `subset` writes int64 (`causal_data.py:1489`), so the unit witnesses cover it. No finding. |
| 5 | Moot (the rewrite is dropped). |
| 6 | The work guard wraps `np.unique` and calls the helper directly. Resolved (see R2-3). |
| 7 | Supported configurations, library alternatives and cold or warm runs are added. A C-TMLE cell and a three-arm cell are added as descriptive. Resolved. |
| 8 | Directions are stated, and the 2.2 sizing applies to every cell. Resolved. |
| 9 | 1m-only acceptance has a reason, and the 100k kernel is descriptive. Resolved. |
| 10 | Adopted in the plan text, but the record is not yet in `progress.md`. See R2-1. |
| 11 | Moot. |
| 12 | The fixture paragraph and the kernel capture are now exact. The profile prose still has the old wording. See R2-2. |
| 13 | The expected ratio is corrected to about 13 and the hashing is described under "What remains". The profile prose is unchanged. See R2-2. |

### R2-1. Minor (scope). The ownership record is promised but not yet written

Rev 2 says K4's ownership of the unit counts, and the invariant-cache reading, are recorded in
`rows/X106/progress.md`. That file has no K4 entry yet in this checkout.

Remediation: add the entry in the same plans PR as rev 2 and this review. K4a's READY holds on
that condition.

### R2-2. Nit (plan text). The profile section keeps two corrected statements

The stage-0 profile paragraph still names a `GLM(binomial)` outcome learner, which the probe
replaces (`probe.py:41-42`). It also still says each count "sort[s] up to n row labels", and
describes `missing_training_support` as sorting. The fixture paragraph and "What remains" are
correct, so nothing downstream depends on these sentences.

Remediation: align the profile paragraph with the fixture paragraph.

### R2-3. Nit (witness). The work guard covers the helper, not its caller

The guard calls `_units_up_to_two` directly, so an `np.unique` reintroduced at the
`_check_training_support` call sites would pass it. The bitwise refusal witnesses would still
hold in that case, and only the work property would be lost.

Remediation (optional): also run one unclustered `_check_training_support` call under the
counting wrapper, and assert that no `np.unique` call has an input longer than, say, 1,000
elements.

### R2-4. Nit (plan text). The rollback line is out of date

"Each function reverts alone" was written for two functions. Rev 2 changes one helper and its two
call sites, which revert together.
