# Independent verification of the X151 audit records

This is a read-only check of existing observations. It generates no draws,
imports neither the estimator nor the audit driver, and never launches a fit.
The frozen [main design](../briefs/R-primary-main.md) and
[tail15 confirmation](../briefs/R-confirm.md) determine the comparisons.

## Why the log reader changed

The [first verifier](X151-verify.py) stopped on
[`giant90-0.log`, lines 6–7](../runs/R-primary-main/logs/rmain-a/giant90-0.log#L6-L7).
The [original traceback](../runs/R-verify/independent.stderr) records two
adjacent `completed` tokens. [The supervisor](../briefs/R_worker.py#L293-L310)
redirects the driver's unbuffered stdout to one file. The driver
[prints six arguments](../probes/R/primary_main.py#L296-L297) from concurrent
workers. Their arguments, spaces and line feeds can interleave. Inspection
found seven pairs across six final fit logs. Six pairs leave an empty second
line. In [rare-400.log, lines 43–44](../runs/R-primary-main/logs/rmain-a/rare-400.log#L43-L44)
one duration meets a filename and another meets a digest. Splitting on
whitespace loses the record boundaries in both cases.

[The second verifier](X151-verify2.py) preserves the original script,
`runs/R-verify/independent.*` and all study outputs. It changes only how
completion evidence is checked. For each disjoint fit window it checks the
successful serial `-verify.log` for the same header, exactly the expected
ordered filenames and the range footer. It hashes the compressed files
independently. Within the fit log, a group closes when the number of
`completed` tokens equals the number of line feeds, counting blank lines.
The parser requires a possible interleaving of whole print arguments that
preserves the order of each record and pairs each filename with its actual
SHA-256. All bytes must be consumed. The full window must match the exact
multiset of expected names, hashes, literal words, five spaces and one line
feed per completion, plus one valid rounded duration per record. Elapsed
times can have ambiguous splits and are checked only for syntax and range.
They are never used for a timing claim. Every window emits its record count
and the names in each interleaved group. The numerical checks and criteria
remain unchanged.

## Worker

Use the clean GCP plans checkout containing this review and all committed
checkpoints and logs. From the audit directory the `short.sh` dispatcher runs
[X151-verify2.py](X151-verify2.py) through `one`, with a **420 second limit**
and no script arguments. The Python invocation within the wrapper is

~~~bash
"$py" -u -B reviews/X151-verify2.py
~~~

Use the wrapper's Python 3.13 environment and single native thread settings.
The wrapper captures stdout as JSONL, stderr, time and exit code. Preserve all
four. The script loads one cell at a time. It needs no output directory or
network access. Monitor to completion. A failure calls for checking the input
or verifier with the coordinator. Do not refit, alter or replace any observations.

## Required files and checks

- The frozen generation plans SHA is `a00696dcaf84a0fbe8d57ef8a4ec494fb4b87d30`.
  The library SHA is `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The current
  review checkout must retain the original brief and driver bytes.
- Under `runs/R-primary-main/`, require all 18 main cells and `logs/rmain-a`
  (70,100 attempts, 1,402 chunks). If present, require complete
  `confirm/tail15` and `logs/rmain-confirm-a` (16,000 additional attempts,
  320 chunks). If both confirmation inputs are absent the result remains
  pending. A partial set, unexpected stage cell, unresolved pending file,
  missing digest, unsuccessful or overlapping fit window, or inconsistent
  metadata fails the check. It expects the original uninterrupted worker
  logs. Reconcile any recovery logs before using this verifier.
- Compare each gzip SHA-256 to the recorded completion tokens, check canonical
  JSON, provenance, stage and cell seed prefix, ordered replicate/key pairs,
  public labels, ATT floor, finite intervals, withholding details, statuses
  and per-fit warnings. The worker reads recorded label and status values.
  Replaying the estimator or reconstructing individual draws is outside scope.
- Integrate marginal logistic means by adaptive quadrature after combining
  independent normal terms. The logit variances are .89 and 1.05, plus .89
  for the cluster-treatment laws. Mixture ATT equals ATE. Tail ATT integrates
  over uniform Φ(W0) with the analytic propensity normalizer. Check target
  agreement before tallying. Contracted interval hits use the equivalent test
  of whether the original interval contains four times truth minus three
  times the estimate. Invert the binomial CDF and survival function at .005
  for exact two-sided 99% limits. Compare floating values to the logged
  summaries within 2e−10 absolute or 2e−11 relative tolerance. Counts,
  group assignments in the summaries, and decisions must agree exactly.
- Compare all primary and descriptive summaries, including issuance and
  unconditional yield, empty groups, MCSE, mean error, RMS SE / SD, warnings,
  exceptions and control results. Require the giant-cluster withholding and
  equal-cluster issuance contracts. Preserve the original m ≥ 500 rule,
  contracted upper limit < .95 and loss ≥ .05, near-line [.948,.952] trigger
  when coverage < .95, and clear alarm upper limit < .948. Evaluate stage 2
  only for the triggered supported tail15 ATT. Never combine stages.

## Reading the output

Each primary comparison, every ATT group and every scale, scaleno and known
ATE/EY1 group includes its denominator, control, public labels, support rows
and warning categories. Category counts are per fit and can overlap.
Each completed cell prints its targets, chunk count and leading warning
messages. The final `verified_summaries` record lists clear alarms, requests,
inconclusive comparisons and review counts. Look for exit code zero, zero
invalid/error and unexpected status counts, `confirmation_checked=true`,
1,722 chunks and no pending comparisons for full completion. An alarm is a
statistical result. Agreement with it is a successful verification.

## Assignment

Use one dedicated budget-controlled one-hour worker with both main and confirm
sets committed. From the audit path of the fresh full-result checkout,
run `bash briefs/short.sh verify-tally "$REV"` at the assigned full plans SHA.
Use the pinned library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e.
The dispatch is `one x151-tally runs/R-verify/tally 420 reviews/X151-verify2.py`.
Outputs are `runs/wave-verify-tally.txt` and `runs/R-verify/tally.*`
in snapshots environment and x151-tally. Sol monitors in the foreground with
checks every few minutes through completion and after restarts. The lead
checks hashes, paths and statuses, commits and pushes each checkpoint, and
checks worker and disk removal. On interruption preserve partials and check
all backups before any reassignment. No original draws or fits can be repeated.

The first `verify-sampling` job halted before it could start the separate,
independently reviewed `repeat-band` diagnostic. The coordinator is launching
that fixed diagnostic from the first worker's existing installed environment
through the same `short.sh` `one` function. Do not rerun it in this assignment.
