# X215 Correct the reason shown below the dose support floor

Priority audit row · S3 · [EFA-032, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/162943571b96a6e772cdeb5c3666b68596d0a7a5/external-review/external-follow-up-audit-findings.md#L1467) · fix

## Evidence

The returned reason denies any measurement below the floor, although the registered tail split reports coverage on 1,646 below-floor fits. This is descriptive evidence. The longer reason still treats the completed floor acceptance study as pending.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`R-dose-status.md`](https://github.com/esbraun/cleverly-beta-plans/blob/162943571b96a6e772cdeb5c3666b68596d0a7a5/external-review/external-follow-up-audit/R-dose-status.md)
- [`briefs/R-dose-release.md`](https://github.com/esbraun/cleverly-beta-plans/blob/162943571b96a6e772cdeb5c3666b68596d0a7a5/external-review/external-follow-up-audit/briefs/R-dose-release.md)

## First step

Check src/cleverly/_inference_status.py lines 1604–1633 against the two below-floor and above-floor tail groups and the acceptance record.

## Acceptance criteria

- Keep the experimental interval and warning. Explain the scope and limits of below-floor measurements. Reconcile the longer reason with completed acceptance at 60.
- Verify the returned reasons with matched above- and below-floor calls and a stale-text control. Preserve thresholds, point estimates, intervals and verdicts.
