# Independent Riesz replay for R-120 and R-121

Audit §2.3, library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
Run [the standalone probe](../probes/R/riesz_witness.py) once on the
reviewed plans revision `REV` via `bash briefs/short.sh riesz-witness "$REV"`
on the private GCP worker. Use the pinned source and dev environment, single
native threads, a one-hour worker budget and a 500-second command timeout.
Expect seconds to minutes. No local fits, network, harness or study dependencies.
Preserve stdout (two JSON lines in order), stderr and exit status under
`runs/R-riesz-witness/replay` with the dispatcher’s environment record.
Check the plans revision and status, inspect any warnings and retain partials
on failure. No input changes, retries for a different outcome or substitutions.

Both cases use public point-treatment ATE identification, `planned_fits` and
`estimate` with `method="riesz_tmle"`, `random_state=0` and
`LogisticRegression(max_iter=1000)`. Only the printed repro inputs are
shared with the auditor. These are fixed examples. They estimate neither
sampling error nor timing. The wrappers forward all calls, count scalar facts
during estimation only, retain no arguments or solver results and are removed
before examining the result. Reject any interpretation that needs a fit that
failed to return a finite ATE.

## R-120 · retained storage

Draw 1,000 rows of 100 independent uniform columns on [−1, 1] with
`default_rng(19)`, then independent binary A and Y with probability 0.5.
Use ten outer folds and `DirectRiesz(dictionary=Linear(list(w[:5])))` with
default theorem CV. Check learner shapes, number and sizes of folds, all
continuous flags, and sharing across arms. Count each retained fold dictionary
once. Test the interval-union counter on duplicated and overlapping slices
with a known 64-byte union. Require distinct owned buffers, no overlap with
history, states or input, and reconstruction from stored training rows.
At 900 training rows per fold, 100 float64 vectors on ten folds imply
7,200,000 payload bytes, of which 6,840,000 concern unselected columns.

Compare to the full outcome design at 8 × 1,000 × 101 bytes, following
`src/cleverly/estimators/_memory.py:11–15`. Also report the 100-column history
and even the whole 102-column input. Use the full design for §7's roughly
eight-copy criterion, never the smaller seven-column representer. This is
a lower bound on live payload. Count no transients, prediction overhead or
duplicated arm references. Record the plan peak separately. Draw no RSS,
OOM, cap failure or scaling-exponent conclusion.

Test necessity independently. Expect zero ECDF and appendix-start calls
during this fit. Remove knots only in fresh dataclass copies. Require identical
dictionary evaluations on every row and exact reconstruction of each stored
observed and intervention representer for both arms. Moving knots should
change the appendix helper even on this declared dictionary and change default
dictionary columns on R-121. A blanket deletion could break those operations
or inspection of serialized artifacts. Check whether on-demand reconstruction
could preserve them. Distinguish the categorical storage of X155-F5.

## R-121 · exact count

Use `make_binary_outcome(n=300, seed=1)[0]`, W1 through W3, two folds
and the default direct representer. Controls on the same frame change only
the penalty to 1.25 or only the dictionary to Linear on all three columns.
Expect four fixed-penalty solves and a full 144 for declared CV.

Inspect every plan row, scope, bound, reason and minimum alongside plan totals.
Compare the representer row separately. Two members × two folds × (five inner
sets + one whole training set) × six candidates gives 144 nominal slots.
Cross-check from the fitted records. Histogram rows give grid size, levels
reached, coordinate descents and path frequency. Require ordered prefixes and
one boundedness check per penalty level. Reconcile every slot to a call, a
failed boundedness check, or an unvisited lower penalty after a rejection.
Report linear programs, convergence, infinite CV losses and the four returned
fits separately. A nonconverged optimizer call still counts as a call.

An exact solve count must match actual optimizer invocations. Even counting
rejections as attempts cannot explain unvisited levels. Check that distinction
before judging the row, and compare the full plan total against actual calls
including logistic fits. Evaluate §7's factor-of-two threshold separately
from exactness. Distinguish X155-F7's usability concern. If controls fail,
trace order disagrees or a result contradicts a claim, preserve the discrepancy
and return it to the reviewer.
