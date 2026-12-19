# X185 Qualify point ATE intervals for rare costs

Priority audit row · S1 · [EFA-001, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit-findings.md#L81) · fix

## Evidence

At n = 2,000 with randomized treatment and true ATE +0.25, 95% intervals covered 320/500 rare-cost
draws and 370/500 lognormal draws. All 310 misses carried support without an inference warning.
Gaussian coverage was 478/500. Some intervals lay entirely below zero.

The [audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) is pinned to `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
- [`probes/E/stress.py`](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit/probes/E/stress.py)

## First step

Compare T01.continuous with the measured outcome laws. Read the existing results for cells 0, 1 and
10 before proposing a change. Audit `T01.continuous`, the unbounded-outcome default and the skew
correction against the evidence for each. X151-F5/F18 concern concentrated arm weights. Propensity
here is 0.5 throughout.

## Acceptance criteria

- State which outcome assumptions earn support and expose any unresolved tail risk at the estimate.
  Test a sample with no treated shock. Empirical skew alone cannot rule out unseen costs. Withhold
  unearned support where the assumptions cannot be justified.
- Preserve a Gaussian control. Any claim of repaired coverage needs a reviewed design and registered
  evidence on both stress laws with fixed truths, seeds, replication counts, uncertainty and alarm
  rules specified before running. Distinguish a narrower claim from an improved interval.
