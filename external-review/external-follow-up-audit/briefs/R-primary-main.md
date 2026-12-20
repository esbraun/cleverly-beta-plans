# R primary sampling replay, main and confirmation

Pending independent review and acceptance of the separate pilot. Do not launch from this
declaration until both are cleared. Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
Freeze the full plans commit containing this brief and [primary_main.py](../probes/R/primary_main.py)
in the runner assignment. Use that same checkout on every worker, including restarts and summary.
Keep [the pilot declaration](R-primary-sampling.md), pilot script and all pilot output unchanged.
No pilot draw enters a main comparison. The new script contains its own law and fit code.

## Historical witnesses and independent targets

See the X151 reports from 2026-12-06 and the source references in the pilot declaration.
This is independent repeated sampling on the historical laws. No registered study runs or
artifact imports. Draw n=2,000 independent six-vectors W from the standard normal law except
n=8,000 for scale, scaleno and known. Given treatment A, the Bernoulli outcome logit is
−0.4 + 0.7 A + 0.8 W0 − 0.5 W1 + 0.4 A W3 plus the CT offset where specified.

* Giant and equal use independent Bernoulli treatment with g=expit(.6 W0−.5 W2+.3 W4)
  clipped to [.08,.92]. Giant puts the specified fraction in one group with every other
  row a singleton. Equal uses 100 groups of size 20.
* Mixtures choose k of J=100 groups of 20 uniformly without replacement. Add their high
  indicator to W for both learners. Independent treatment given that indicator has g=.90
  high and .02 low except where specified below. Dropping ID leaves that law intact.
* CT has J equal-sized groups. Each draws independent standard normal V and B, assigns
  one common treatment with probability expit(.8 V), and adds .5 V + .8 B to the outcome
  logit for every member. V alone joins W as an observed covariate.
* Tail treatments have g=expit(logit(1−b)−3 Φ(W0)). No grouping in the fit.

Use the default cross-fitted point TMLE, its default bounds and a logistic treatment
learner. Q uses main effects and pair interactions before logistic regression. Both use
sklearn C=1 and max_iter=2000. Giant uses the CausalStudy ATE route, reference 0.
Other cells use TMLE.fit. In known, supply the actual two propensity columns. The CT
marginal outcome model and the tail propensity need not be logistic in the fitted
features. Treat the comparisons as historical stress tests.

For each requested key only, compute truth independently of cleverly by Gaussian quadrature
over W0 and an independent normal residual with variance .25 + .16a plus .25 + .64 on CT.
Integrate each potential mean before differencing. For ATT on mixtures A is independent
of the potential outcomes, so ATT equals ATE. For tail ATT weight the difference given W0
by g(W0)/E[g(W0)]. CT has no ATT request. Compare 96- and 128-node quadrature to 1e−9
and use 128. Stop on disagreement.

## Main attempts and primary comparisons

T requests ATE, EY1 and EY0. A requests T plus ATT. ID means clustered inference.
The primary coverage denominator is issued supported intervals unless the table says
pooled, which includes every issued label. Each listed key and subgroup is evaluated
separately. The code table PRIMARY names those comparisons. All other coverage numbers
are descriptive. Counts in parentheses are numbers of 50-attempt chunks.

| Cell | earlier ID | law and fit | attempts (chunks) | primary endpoint |
| --- | --- | --- | --- | --- |
| giant90 | F1 | 90% giant, ID, ATE | 600 (12) | withholding and status |
| giant70 | F1 | 70% giant, ID, ATE | 600 (12) | withholding and status |
| equal | F1 | equal sizes, ID, T | 1,000 (20) | ATE issuance control and ATE coverage |
| mix6att | F4 | k=6, ID, A | 1,200 (24) | pooled ATT |
| mix6 | F5 | k=6, ID, T | 1,500 (30) | ATE, EY1, EY0 |
| mix6no | F5 | k=6, no ID, T | 1,500 (30) | ATE, EY1, EY0 |
| mix30 | F5 and F17 | k=30, ID, T | 1,500 (30) | ATE, EY1, EY0 |
| ct40 | F6 | CT J=40, ID, T | 2,000 (40) | EY0 |
| ct100 | F6 | CT J=100, ID, T | 1,500 (30) | EY0 |
| att6 | F4 and F15 | k=6, no ID, A | 10,000 (200) | pooled ATT for F4, supported ATT overall and [24,32) for F15 |
| att15 | F15 | k=15, no ID, A | 1,800 (36) | ATT overall |
| tail10 | F16 | b=.01, no ID, A | 2,400 (48) | ATT overall |
| tail15 | F16 | b=.015, no ID, A | 4,000 (80) | ATT overall |
| rare | F17 | k=30, low .01, ID, T | 35,000 (700) | ATE and EY1 |
| rare20 | F17 | independent repeat of mix30 | 1,500 (30) | descriptive consistency check only |
| scale | F18 | J=400 k=120, low .0065, ID, T | 1,500 (30) | ATE and EY1 |
| scaleno | F18 | same, no ID, T | 1,500 (30) | ATE and EY1 |
| known | F18 | as scaleno with true g, T | 1,000 (20) | pooled ATE and EY1 |

The 70,100 attempts give 1,402 chunks. Do not pool or count rare20 as another claim.
Use mix30 once for the shared F5/F17 comparison. Shared laws and overlapping ATT groups
support distinct questions about eligibility and calibration. They are not independent
corroborations. No new finding for the known F5/F18 issue itself.

For giant shares s the upper bound on K is 1/(s²+(1−s)/n), below 3 for both.
See `src/cleverly/inference/cluster.py:1217-1227,1463-1476`. Expect
`no_cluster_variance_plugin`, supplies_inference false and explicit CapabilityError
on both standard error and CI. Count every exception to that contract. Any issued interval
requires inspection, especially if supported. Equal must demonstrate issuance. Any
unexpected equal withholding or lack of issuance needs investigation before clearance.
These are per-fit contractual checks. A status change or absence of a CI cannot establish
calibration. Report the matched-status proportion and exact uncertainty for each case.

## Coverage rules

Freeze these before main. The actual denominator is m issued intervals in the stated group.
Record attempted R, selected, issued, withheld, invalid, fit errors, warnings with reasons,
fit and parameter inference statuses, supplies_inference, support and reason. Use the public
CI and SE only. Require finite ordered endpoints, a finite nonnegative SE, finite psi and
95% level. Distinguish actual withheld statuses from malformed returns and raised fits.
Issued ATT needs a finite leverage.label_count in [1,n] allowing rounding. A supported
ATT below 24 is a discrepancy. Preserve every error or invalid return, review all such
records before interpretation and never silently replace them. Do not clear a comparison
until unresolved defects and their effect on the denominator have been addressed.

Report pooled, supported, experimental and unclassified groups, including zero-issue groups.
Coverage is hits/m, undefined at zero. Report issuance and hits divided by all R attempts
as unconditional yields. Count nonissues as zero yield. The supported boundary group is
[24,32), based on the ATT label count, with [24,48) and [48,96) descriptive. Report
mean error and its Monte Carlo SE (sample SD divided by √m), and RMS SE divided by
sample SD descriptively. For every proportion use the plug-in MCSE √(p̂(1−p̂)/m)
with its own denominator and two-sided exact 99% Clopper–Pearson limits, including at
zero or one observed proportion.

No coverage conclusion with m<500, no top-ups. Near .95 the MCSE is .00975 at 500,
.00855 at 650, .00563 at 1,500 and .00345 at 4,000. In
`rows/X151/fixes/F5/d7/result/selection.txt:29-31`, 234 of 3,600 fell in [24,32)
and 265 were supported overall. That forecasts 650 boundary fits and 736 supported
overall in att6. Rare expects about 718 supported at 82/4,000. The increase to 4,000
tail15 attempts addresses the historical .9337 reading. With 4,000 eligible, a .0163
gap is about 4.7 null SEs. Actual eligibility determines sensitivity.

* The alarm is a per-comparison upper CP99 endpoint below .95. No familywise claim.
  On exactly the same intervals shrink each endpoint's distance to psi by 75%.
  The shortened intervals must alarm under the same rule and drop by at least .05
  absolute coverage. Otherwise the comparison is inconclusive.
* At m≥500 and observed coverage below .95, any primary upper endpoint in [.948,.952]
  triggers one independent confirm run of the entire corresponding cell with exactly
  4R attempts. Trigger even if the control needs review. Multiple triggers for one cell
  share one confirm run. Judge only the triggering comparisons in that run.
* A clear alarm requires upper <.948, sufficient m and a working control, including
  at confirmation. Keep both runs separate and report both. No further runs for an
  ambiguous confirmation. A non-alarm does not prove equivalence. The script records
  preliminary decisions, with review of any errors, controls and limits still required.

## Execution and recovery

Dedicated 8 vCPU 32 GiB GCP VM, seven workers. Use a locked Python 3.13 editable
source checkout with dev dependencies. Record OS, CPU, memory, versions, plans and
library pins, allocation and timing in the runner log. Inspect the original separate
54-fit pilot for launch safety and cost. Before pilot evidence the budget is roughly
4–7 CPU hours, approximately 35–60 minutes at seven workers plus setup and transfers.
Use the pilot to divide each assignment into ranges projected below 60 minutes. Never
change a seed, law, R, learner, threshold or artifact. No execution before clearance.

From the frozen plans checkout's external-review/external-follow-up-audit directory,
with the activated pinned environment, set AUDIT_SHA to the assignment's exact plans
commit. For example, these commands cover the initial rare range, its remainder and
its full summary. Each invocation must run under the snapshot procedure below.

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export POLARS_MAX_THREADS=1 PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg
P=probes/R/primary_main.py
O=runs/R-primary-main
python -B -u "$P" main "$O" rare --plans "$AUDIT_SHA" --start 0 --stop 100
python -B -u "$P" main "$O" rare --plans "$AUDIT_SHA" --start 0 --stop 100 --verify
python -B -u "$P" main "$O" rare --plans "$AUDIT_SHA" --start 100 --stop 700
python -B -u "$P" main "$O" rare --plans "$AUDIT_SHA" --summary
```

Use the table's exact cell names and chunk counts in this command. Ranges are
zero-based half-open chunk indices. Missing bounds mean the full cell. Prefer consecutive
blocks of 100 chunks for rare, att6 and confirm, shortened at the end or split further to
respect the pilot forecast. Run only main until the coordinator lists confirm triggers.
For those cells substitute confirm and quadruple the chunk count. Summaries require all
chunks. The seed is SeedSequence([20261219,151,stage,index,rep]) with stage 1 main,
2 confirm, zero-based cell index in table order and zero-based replicate. Separate
children seed the draw and fit.

Each immutable gzip JSON checkpoint in O/stage/cell carries provenance, run parameters,
bounds and one ordered record per requested key per draw. Before skipping a chunk or
summarizing, verify metadata, schema, exact rep/key sequence and numerical validity.
Only accept published chunks from this assignment or restored from checksum-verified
snapshots of this same frozen protocol. The process refuses different pins, source or
brief contents, package versions, worker count or native settings. Publish by atomic
hard link on a local filesystem with no overwrite. Use the same invocation and
`--verify` to check a complete range without fitting. The worker must use the
plans HEAD that contains the committed byte-for-byte script and brief. Output
checkpoints can reside outside the frozen checkout. Run one command at a time
per output root. The six thread variables and Python and plotting settings
above are checked on every invocation. Include the same values when verifying
on a replacement GCP worker.

Any unresolved `.pending-*` in the output tree blocks starts, verification and
summaries. The worker preserves pending bytes on validation or publication failure.
Before resuming, reconcile these files on the worker. Stop writers, snapshot all
pending and published files with checksums, and give the coordinator the chunk
IDs and errors. Check a pending file by staging an unchanged copy under the canonical
chunk name in a separate empty recovery root and using `--verify` there with its
exact one-chunk range, cell, stage, commit and environment. An already published
copy must have identical bytes. Preserve both if different and stop for review.
If validation succeeds and there is no published file, publish by nonreplacing
hard link and archive the pending name outside the active tree. If validation
fails, retain all bytes and stop for coordinator review, with no automated retry,
discard or replacement. Never overwrite, cherry-pick or replace an observed result.

The GCP operator must keep the session active through completion and poll in foreground.
Use the coordinator's private snapshot wrapper around each process. Check for new
published *.json.gz files every 15 seconds. Save new chunks, logs and summaries to
unique generation-protected destinations every 60 seconds and on exit, with checksums.
Do not exceed 120 seconds between snapshots with unsaved output. Stop dispatch and
notify the coordinator if upload latency threatens that limit. Transfer, verify and push
partial chunks and logs to the audit branch during the run. Keep output commits separate
from the frozen code checkout. After a restart restore verified completed chunks to the
identical stage and cell paths, resume the assigned command with the same pins, log
the interruption and repeat only unfinished work. The runner returns raw outputs and
summaries without statistical judgment.
