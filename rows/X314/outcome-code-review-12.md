# X314 coupled outcome code review, rev 12

**No blocker, major or minor.** Static review of library
`0b96d4344a3..26a892ca2a3` against plans `cc943352cb49`,
[legacy safety](legacy-safety.md) and [finding 2](independent-plan-review-4.md).
Paths below start at `src/cleverly/`.

- **Units and support.** In `fluctuation/iterative.py:828–868,915–963`
  the full split size divides both scoring means. Only observed fitting
  weights contribute to Newton mass after either fitting transformation.
  The rational calculation applies both old caps and the positive minimum
  scale times tolerance times n/M before float conversion. No floor raises
  an underflowed limit. Both designs must agree on exact active columns.
  A positive-support column lost to scale underflow fails explicitly.
- **Identity and retries.** At 964–1013 and 1538–1598, empty support
  preserves shrunk fits and carries without division. Mixed designs keep
  inactive updates zero. The reduction repricing exception checks both
  weighted supports and the score (`estimators/targeting.py:2057–2078`).
  Tiny steps require gradient rechecks through the final Newton iteration.
  Changed masked predictions can retry within budget. The actual relative
  score judges the returned last or best snapshot with its own carries and
  detail, including after a stall.
- **Scope.** The switch at `estimators/targeting.py:644–803` selects only
  unbounded relative iterative logistic calls from projection, mechanism
  and reduction (1052/1072, 1227/1243, 2045). Plain dispatch, other rules,
  bounded walks, linear and one-step fits retain their paths. The default
  Newton branch retains its approximate shortcut and small-step exit.
  No shared tests, exemptions or acceptance gates changed in this review.

No execution, fixtures or studies. The hold remains. Verify keys 15 and
165 and paired route and dependent-output availability under [plan §3](plan.md#required-coupled-updates-on-shared-paths).
