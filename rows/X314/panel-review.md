# X314 independent static review of five-cell panel keys

Reviewed `panel_keys.py` and `test_panel_keys.py` at plans `75ba271017b5`
against [plan section 5](plan.md), [frozen acceptance rev 4](frozen-acceptance.md),
`fit_probe.py` at `e48ebdc75465` and the canonical harness, registry and
seed functions at library `e8935ffeb594`. No blocker or major. Hold unchanged.
No tests, draws, probes or studies executed. This review gives no clearance.

**Minor, test coverage.** The fixture obtains both sides of the requested
settings comparison from `key.requested`. The mutations test record drift,
but a change to a fixed setting such as canonical pooled reduction, guard,
cap or tolerance could pass. Add independently specified complete requested
dictionaries for one M and one canonical key to complement the existing
regime, seed and stress checks.

## Checks

- M1000 and M2000 each separate 0-199 from 200-999. M2000 explicit
  stress phases reuse the intended seeds at 0-39 and 0-199. The ordinary
  learner settings, foldwise reduction, targets and bounds match the probe.
- Canonical order, n, 0-19 and 800-1599 ranges, scenario-owned spawn keys,
  fold seed increment, supplied folds, learner columns and fit arguments
  agree with the harness. Overlap reporting preserves all registered
  draw and fold matches, including self and cross-use matches.
- Diagnostic and stress keys require R/D/C, acceptance requires D/C.
  Missing or duplicate roles, mismatched identity and missing or changed
  digests block pairing. Successful verification preserves failure fields.

The caller must pin C independently to `68579f9b8f0`, supply trusted hashes,
retain failures even on rejected records, disclose overlaps, enforce prefix
order and check complete panels before reading outcomes. This helper alone
cannot verify the provenance of a manifest or the availability decision.
