# X184 Preserve distinct survival horizons

Priority audit row · S1 · [EFA-014, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit-findings.md#L180) · fix

## Evidence

At 1,209,600 and 1,209,601 seconds, `survival/result.py` builds the same key with `:g`. The same
fit contains treated relapse risks 0.080032 and 0.119964. Both curve rows return the latter with
its interval and `supported` label.

The [audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) is pinned to `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
- [`probes/B5/adjacent_status.py`](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit/probes/B5/adjacent_status.py)
- [`probes/B5/journey.py`](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit/probes/B5/journey.py)
- [`reviews/B5-adjacent/observe.py`](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit/reviews/B5-adjacent/observe.py)

## First step

Compare the two fitted relapse risks before and after lookup. Trace the key from estimate
construction through public selection. Use distinct internal identities for arm, cause, contrast
and exact horizon. Keep display formatting separate.

## Acceptance criteria

- Recover all 12 parameter identities in the one-second example. Compare each estimate and interval
  with its own pre-storage value, including the first risk difference and the single-horizon filter.
- Check the well-separated control and both variance routes in the report. Verify export and
  saved-result lookup retain the mapping. Related identity failures include CDR-004, X157-F5 and
  X159-F4.
