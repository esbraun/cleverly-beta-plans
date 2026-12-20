# Independent verification of the X151 audit records

This is a read-only check of existing observations. It generates no draws,
imports neither the estimator nor the audit driver, and never launches a fit.
The frozen [main design](../briefs/R-primary-main.md) and
[tail15 confirmation](../briefs/R-confirm.md) determine the comparisons.

## Worker

Use the clean GCP plans checkout containing this review and all committed
checkpoints and logs. From the audit directory the `short.sh` dispatcher runs
[X151-verify.py](X151-verify.py) through `one`, with a **420 second limit**
and no script arguments. The Python invocation within the wrapper is

~~~bash
"$py" -u -B reviews/X151-verify.py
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
- Compare each gzip SHA-256 to the recorded completion line, check canonical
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
run `bash briefs/short.sh verify-sampling "$REV"` at the assigned full plans SHA.
Use the pinned library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e.
Outputs are runs/wave-verify-sampling.txt and runs/R-verify/independent.*
in snapshots environment and x151-check. Sol monitors in the foreground with
checks every few minutes through completion and after restarts. The lead
checks hashes, paths and statuses, commits and pushes each checkpoint, and
checks worker and disk removal. On interruption preserve partials and check
all backups before any reassignment. No original draws or fits can be repeated.
