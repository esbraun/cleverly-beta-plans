# X153-F2 preflight on paired seed-1 inputs

**Hold for independent design review and coordinator release.** Only two new
fixed checks. Preserve all [earlier outputs](../runs/R-scale/). The seed-0
[price record](../runs/R-scale/price.jsonl) contains four plans on 100 Gaussian
covariates. All four report `default_core_hours=None`. Greedy C-TMLE reports at
most 126,275 fits and 2,272,950 candidate fits. That historical script suppresses
warnings and calls only the planner. [Seed-0 warn](../runs/R-scale/warn.stderr)
stopped before data generation because the sparse checkout lacked the harness.
Neither output tests advance notice. No seed-0 run is authorized here.

## Dispatch

Use one fresh private Linux GCP worker, 8 vCPU, 32 GiB, one-hour lease, via the
[VM guide](../../../guide/study-vm.md) and [handoff](../handoff.md). From the audit
directory in a clean detached plans checkout, with `REV` set to the coordinator's
full reviewed plans commit, run once after release.

```bash
bash briefs/short.sh rsearch-pair "$REV" both
```

The [supervisor](short.sh) checks the plans and library revisions, records the
environment, uses locked Python 3.13 dev dependencies and sets numerical threads to
one. Keep library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` read-only. The
[dispatcher](../probes/R/search_warning.sh) fetches historical plans
`60939826475143c485255da6332b1eeef252d1ea` and checks harness tree
`31c66cef6cc03a31b28d92ddc6444747ba901156`. It extracts and verifies six
blobs into a fresh private directory independently of sparse checkout contents.
These are the harness initializer, data, learners, routes, X153 route and
R0-greedy-default specification. Stop on any mismatch or missing source.

Each arm uses a fresh isolated interpreter through `one` with
`-I probes/R/search_warning.py "$arm" "$archive" "$sha"`. Expect seconds to
two minutes per arm plus setup and uploads. Cap each at 120 s and 8 GiB address
space. Reserve 180 s before the 3,300 s shell cutoff. GNU time records process
peak, the [probe](../probes/R/search_warning.py) samples summed tree RSS every
50 ms, and the supervisor stops the process group below 3 GiB available memory.

## Frozen comparison

Use one binary point-treatment ATE frame per arm with the same historical law,
100,000 rows, 100 covariates, default category encoding, moderate overlap, no
clusters or missingness. Data and fit seeds both 1, wrapped L0 learners, one
job, cross-fitting enabled, no explicit memory budget or patience. The separate
1,000-row auxiliary truth sample is unused for judgement. Run greedy by default
first. Change only the strategy to ordered for the second arm. No Monte Carlo
quantity, standard error, timing claim, full fit or registered study.

Check the recorded levels against 70 continuous, 20 binary and ten categorical
columns of 5, 10, …, 50 observed levels. Coding all levels would give 365 columns.
Dropping each reference as in `src/cleverly/data/causal_data.py:3353–3359`
gives 355. Compare the plan's search notes with this calculation and with the
wording in `docs/technical-reference/collaborative-tmle.md:109–125`.
With 10 outer folds and five selection folds each costing two inner fits and
one held-out prediction fit, each nonempty set costs 25 fits. The intercept
costs none. Compare `plan.searches` and treatment rows separately from total
fits. Ordered adds 8,875 logistic preorder fits. Both add 25 outcome fits.

| Arm | Sets per branch | Search fits | Total fits | Search CostWarning at entry |
| --- | ---: | ---: | ---: | --- |
| greedy | 355 × 356 / 2 = 63,190 | 1,579,750 | 1,579,775 | one |
| ordered | 355 | 8,875 | 17,775 | zero |

The [original finding](../../library-audit-2026-12-06/findings/X153-F2.md)
concerned advance notice. Apply the promise in
`docs/user-guide/run-time-and-memory.md:93–98` at the unchanged threshold of
**more than 100,000 search fits**. Require a completed plan, then one sentinel
entry in estimate on L0Classifier and zero completed learner calls in each arm.
The sentinel snapshots warnings at entry and aborts before fitting. Read only
`first_learner.warnings` for timing. Build and plan warnings are separate.
The exit snapshot includes any additional warnings during unwinding.
Inspect other categories and unrelated price warnings
individually. No assumption about uninstrumented internal fits.

Flag a missing, late, duplicate, incorrect or spurious search statement, or
a missing cheaper alternative. For greedy compare the stated count with both
the calculation and the plan. Check the sets per branch, ordered and lasso
options and planner pointer too. The exact text screen is a review aid. Verify
meaning against the full captured messages before calling a wording difference
a failure. Inspect unexpected widths, strategy, bounds or plan counts separately.
The altered transcripts must both fail the same warning screen. The greedy copy
loses its cost warnings and the ordered copy gains a false search warning.
A passing altered copy, missing sentinel, wrong inputs, planning failure,
exception or resource stop leaves the comparison inconclusive. Even a clean
pair addresses only this L0 warning contrast. It cannot clear default-library
pricing, historical runtime, actual fit counts or the remaining strategy grid.

## Checkpoints and recovery

Poll in the foreground every few minutes for the entire run, including after a
restart. Never end the runner turn mid-run. Save the environment packet and each
`search-<arm>` packet immediately via the supervisor. The coordinator verifies
each private SHA-256, identity and contents, checks stderr, status and all stages
including intentional stop and resources, and commits and pushes every checkpoint
to the audit branch. Keep `runs/wave-<job>.txt` and
`runs/R-search-warning/<arm>.{jsonl,status,stderr,time}` only. Verify worker and
disk removal. Report raw records without changing settings or judging outcomes.

Stop on nonzero status or interruption, retain partials, and reconcile VM logs,
snapshots and repository with the coordinator. Never repeat a started arm or
overwrite a packet. After explicit release only an untouched arm may start on a
fresh worker at the same revisions, with a new `rsearch-<suffix>` and its name
(`greedy` or `ordered`) in place of `both`. No further cells or expansions.
