# Historical scale preflights and first pilots

**Hold for independent design review and the coordinator's release.** This assignment
licenses only the 18 named cases below. See the [inventory](../R-scale.md), [handoff](../handoff.md)
and [budget launcher guide](../../../guide/study-vm.md). No registered study, coverage
check, confirmation, full ladder or default search. The observations are deterministic
fixed inputs and one cold pilot per fit. There is no Monte Carlo verdict, standard
error, fitted growth rate or performance clearance.

## One private GCP worker

One unused 8 vCPU, 32 GiB Linux worker with an hour lease. From the audit directory of
the detached clean plans checkout, use the full reviewed plans commit supplied as
`REV`. Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` only, read-only.
The [common supervisor](short.sh) checks both commits, installs the locked Python
3.13 dev environment, records the environment and fixes all numerical thread limits
at one. CatBoost is unnecessary. The [dispatch](../probes/R/scale.sh) fetches only
the five specified historical plans parents into the private runner checkout,
checks the harness Git tree and checks each selected source with
`git hash-object --no-filters` before use. A mismatch aborts dispatch. Do not
substitute a different source.

```bash
bash briefs/short.sh rscale-pilot "$REV" all
```

Every case goes through `one` with
`-I probes/R/scale.py "$task" "$HOME/rscale" "$bytes"` on its own interpreter.
The [driver](../probes/R/scale.py) fixes address space at 6,000,000,000 bytes for
X155 (original ceiling), 8 GiB otherwise. No job parallelism, including the IPSI
pilot. GNU time records process peak, with 50 ms summed RSS samples including children.
The supervisor polls available memory every 250 ms and kills the group below 3 GiB.
A start requires a further 180 s margin ahead of 3,300 s elapsed in the shell.
Allow minutes for environment and uploads, then seconds to two minutes per case.
The sum of per-case ceilings is 1,200 seconds excluding setup and uploads.

## Recovery after the incomplete checkout

At cc075c982eafd9c40a3ba14da19d9d3093ab4b24, rscale-pilot saved price
and then failed on warn before entering the library. Git could read the
harness tree ID even though the checkout omitted its files. Retain both
records. On a new worker include external-review/library-audit-2026-12-06/harness
in the plans sparse checkout. Verify the physical data.py, learners.py and
routes.py files before dispatch. Use the same revision and a fresh prefix.

```bash
bash briefs/short.sh rscale-pilot-b "$REV" order,cache,mutant,basis,wide,solver,mean,contrast,tensor,sieve,ipsi,tiny,keep25,drop25,keep50,drop50
```

The missing greedy timing observation stays inconclusive. A separate
diagnostic requires review before release.

## Frozen checks

| Cases in dispatch order | Cap each (s) | Inputs, expected contrast and stop |
| --- | ---: | --- |
| price | 60 | X153 original p09, Gaussian 100k × 100, seed 0. Read four plan records. An unpriced default alone cannot establish absence of a search warning. |
| warn, order | 75 | X153 R0 categorical point law, seed 0, L0. Greedy vs ordered only. Intercept entry to the first instrumented fit. For greedy require a cost warning giving the planned treatment-search count and cheaper options before entry. Ordered should be below the 100,000-search-fit threshold. Distinguish other warnings. A plan error or failure to reach the sentinel makes this timing check inconclusive. |
| cache, mutant | 90 | X153 p06 first tuple 5k × 20, data seed 1, fit seed 0, greedy in sample. Expect a full path with 21 positions, zero retained targeted fits and submodels, 21 cache entries. Disable cache eviction in the mutant only. It must expose the old 211 entries with the same path length, mechanism counts and estimate to rounding (absolute difference ≤ 1e−10). The script deliberately retains selectors and reports traced bytes. Use its counts for attribution only. |
| basis | 60 | X154 original p02 seed 0. n=4k, p=5,10,20,40,100 with categories vs codes. Require a wider encoded categorical design at p=100. Printed 100k-copy and Gram sizes are hypothetical dense arithmetic. |
| wide | 75 | X154 original 10k × 100 default CV trial, L0. Inspect reported widths, peak and the fit's guard. Require a helpful budget refusal when predicted bytes exceed the applicable budget. Stop at first instrumented learner if admitted. Admission alone does not demonstrate a defect. |
| solver | 120 | X154 smaller historical 600 × 10 trial on the same route. Expect completed fits and a finite reported estimate. Check attempts against completions and inspect exact plans. Pilot only. |
| mean, contrast, tensor, sieve | 30 | X155 p01 n=600, p=10, three nodes, mean vs contrast. p02 n=600, eight factors, tensor vs the same tensor in a sieve. Original scripts with seed 0. Read **both** plan and fit for a named oversized-dictionary refusal with an applicable alternative. Raw allocation failure, successful oversize plan or unrelated exception requires investigation. No inference that every smaller dictionary fits. |
| ipsi, tiny | 120, 45 | X157 five nodes, ten folds, three tilts, n=10k, p=100 codes, L0, seed 0. Serial reduction of guard_15. Require a nonempty report and completed learners at 15e9 bytes. At one byte require a named memory refusal without a learner. The latter also has the entry sentinel. The four-worker and full-size results remain open. |
| keep25, drop25, keep50, drop50 | 60, 60, 75, 75 | X160 p08 exact child inputs, 20k × 20, 25 and 50 candidates, in sample, data seed 0, fit seed 1. Keep vs discard fits only. Require m entries, m vs zero retained fits, identical candidate keys, count and adjusted p-values, psi within 1e−10 absolute between paired runs. Check exact plans against observed counts. Inspect held and peak memory separately. These four cells cannot establish asymptotic growth. |

The route driver uses the original data and route functions and a 1,000-row auxiliary
truth sample drawn from a separate stream after generating the observed frame. The
auxiliary truth is never judged. It consumes no registered artifacts. The trial route
uses the original source indicator seed 13. The preflight sentinel intercepts the
harness wrapper at entry, so it cannot detect an unrelated internal fit. The solver and
IPSI success controls must demonstrate instrumentation. Do not infer a warning from
a plan alone or assess a timeout against the old 15 GB machine.

## Checkpoints and recovery

Keep foreground polling every few minutes throughout, including after any restart.
Never end a runner turn mid-run. Upload the environment and each case immediately
via the common supervisor. The coordinator verifies each private SHA-256, contents,
identity, start and end markers, then pushes each checkpoint to the audit branch.
Keep the original environment packet and `rs-<task>` packets, containing
`runs/R-scale/<task>.{jsonl,stderr,time,status}`. The stdout file mixes JSON records
and historical text. Inspect exceptions even on zero exit. Verify worker and disk
removal. No user data, frames, raw learner logs or credentials in deliverables.

On interruption or nonzero exit, stop dispatch and inventory the VM, snapshots and
repository with the coordinator. Preserve incomplete outputs, including any status
77, 124, 137 or missing stage. A resource ceiling is inconclusive. Only unstarted
cases may resume on a fresh worker at the same pin with a unique job suffix and
an explicit comma-separated subset instead of `all`. Never reuse a suffix, overwrite
an output or rerun a started case to change its result. The runner makes no changes
to scripts, parameters, alarms or cells. Any further ladder needs another reviewed
brief after the coordinator reads these pilots.
