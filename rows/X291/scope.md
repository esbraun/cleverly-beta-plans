# X291 Summarize warnings from learner-check refits

Priority audit row · S3 · [EFA-108, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/a6e0b2c8b585e23337c6f701cd8feed0d21df402/external-review/external-follow-up-audit-findings.md#L4722) · fix

## Evidence

At the original uncapped fit one dose warning correctly identifies two extrapolations in 500 rows. Native stderr then shows 20 identical warnings in one successful drift call and six more in the explicit GLM swap check. Preview and calibration are silent. With cap 1.0 the checks ran 10 and six refits without this message. These observations concern output quality only.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`R-swap-warning-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/a6e0b2c8b585e23337c6f701cd8feed0d21df402/external-review/external-follow-up-audit/R-swap-warning-results.md)
- [`probes/R/swap_warnings.py`](https://github.com/esbraun/cleverly-beta-plans/blob/a6e0b2c8b585e23337c6f701cd8feed0d21df402/external-review/external-follow-up-audit/probes/R/swap_warnings.py)
- [`runs/R-swap-warning/uncapped.stderr`](https://github.com/esbraun/cleverly-beta-plans/blob/a6e0b2c8b585e23337c6f701cd8feed0d21df402/external-review/external-follow-up-audit/runs/R-swap-warning/uncapped.stderr)
- [`runs/R-swap-warning/capped.stderr`](https://github.com/esbraun/cleverly-beta-plans/blob/a6e0b2c8b585e23337c6f701cd8feed0d21df402/external-review/external-follow-up-audit/runs/R-swap-warning/capped.stderr)
- [`reviews/R-warnings-recovery.md`](https://github.com/esbraun/cleverly-beta-plans/blob/a6e0b2c8b585e23337c6f701cd8feed0d21df402/external-review/external-follow-up-audit/reviews/R-warnings-recovery.md)

## First step

Trace validation/_learner_assessment.py:694–708,1529–1541,1994–2005 and the policy support check. Compare X172-F9 in refute() while keeping separate ownership of the learner diagnostics path.

## Acceptance criteria

- Retain the original fit warning. Collect repeated warnings with counts and check context. Surface each distinct issue, including one first raised by an internal refit, without printing identical messages for every draw.
- Check native output for uncapped, capped, preview and calibration calls. Exercise multiple warning classes, distinct messages of one class, exceptional exits and restoration of warning settings. Verify actual drift and GLM comparisons, stable readings and unchanged planned and executed counts for fixed inputs.
