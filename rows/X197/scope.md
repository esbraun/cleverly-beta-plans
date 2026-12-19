# X197 Validate unused non-string column names

Priority audit row · S3 · [EFA-011, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit-findings.md#L572) · fix

## Evidence

An unused integer column leaks a Narwhals `InvalidIntoExprError` from `study.py` during copying.
The same frame with a string label succeeds. This extends X147-F5 to a column outside the model
roles.

The [audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) is pinned to `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
- [`probes/C/unused.py`](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit/probes/C/unused.py)

## First step

Add an unused integer label while keeping all role names fixed. Check label validation before the
unused-column selection. Inspect both assigned and unused labels, including preservation of the
caller’s frame.

## Acceptance criteria

- Handle the label losslessly under the documented contract or raise a `CleverlyError` naming the
  offending label before backend selection. Do not silently drop or coerce it.
- Compare the integer and string cases, check a name collision such as 7 and `"7"`, and retain the
  original X147-F5 regression test. Verify the input is unchanged after success and refusal.
