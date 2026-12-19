# X192 Describe adaptive trial models without a pass verdict

Priority audit row · S3 · [EFA-008, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit-findings.md#L448) · fix

## Evidence

The adaptive trial report marks three prediction models as passed after listing learners and
counting terms. No performance criterion is evaluated.

The [audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) is pinned to `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
- [`probes/B3/trial.py`](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit/probes/B3/trial.py)

## First step

Inspect the model inventory status and rendered assessment. Trace the inventory branch of
`assessment.py` into the public report. Distinguish a model inventory from a check with a
criterion. Preserve the trial estimate’s own qualification.

## Acceptance criteria

- Keep useful model names and counts available without a success verdict. Check both the structured
  status and the rendered summary against the assessment guide.
- Vary predictive quality while keeping the inventory available. Neither inventory may imply
  predictive validity. Verify that an actual diagnostic failure still surfaces.
