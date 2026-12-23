Verdict — merge after fixes. All three GCP findings addressed in the diff.

Blocker 0 · Major 0 · Minor 0 · Nit 0

Limited static repeat review of `2c7ec2eab7c...ed802e1ff0e` against
[plan rev 2](plan.md) and [review 2](implementation-review-2.md).
Checked X187 overlap at main `0ebd1067c77`. The row owner handles GCP
validation. No tests, mutations or studies run in this review.

## Verified, no finding

- The paragraph break in collaborative-tmle.md separates historical
  coverage from parity and property evidence. Only whitespace changed.
  All numbers and the caveat about earlier interval limits remain intact.
- The package exports the function tmle. Importing the module explicitly
  reaches the globals used at tmle.py lines 5247 and 1391. Empty counts
  still require provisional support without F44 or study credit. A forced
  score failure must still survive in the experimental headline reason.
  The completed sweep positive and interval tolerance are unchanged.
- The shared concentration spy must accept and forward the keyword passed
  at _arm_leverage.py lines 981 and 989. It preserves the real default
  and calls the original implementation. Both sparse statuses and the
  exact notes for the thin contrast and weighted arm remain required,
  with floor 2. No assertions, thresholds, exemptions or evidence changed.
- X187 resolves explicit labels via data.arm_code. On levels (-1, 0),
  reference 0 resolves to code 1 and fails the first-code requirement
  in _support.py lines 5444–5452. The text label "0" in the regression
  fixture still resolves to the first code. The second label "01 vs 0"
  still determines the eligible contrast even though another contrast
  renders as "ate[1 vs 0]". X187's conditional centring concerns ATT
  and ATC only. No native identity adjustment is needed.

## Findings

None.
