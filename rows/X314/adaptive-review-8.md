Amend then implement. 0 blockers, 0 majors, 1 minor, 0 nits.

# X314 rev 8 independent AdaptiveIPTW review

Plans `acc89a01c181..3aca8f43eff7`, limited to the AdaptiveIPTW response in
[route-audit](route-audit.md), [appendix](adaptive-safety.md) and related
[plan](plan.md) edits. Library `codex/x314-treatment` at `066b8519f64`.
Static review of pinned Git objects only. No run, trace, evidence verdict
or hold change. Paths below are relative to `src/cleverly` unless specified.

| Claim | Verdict |
| --- | --- |
| Supported failure and control | Verified. `estimators/iptw.py:460–468,1070–1134,1459–1478,1573–1585,1622–1639` give constant arm regression 1/2 and H=1. Entry scores are ±3/8. Treated score ≤ 2/16 − 1/4 = −1/8 and control score ≥ 14/16 − 3/4 = 1/8, outside either unit-weight check at `fluctuation/mechanism.py:658,751–871`. With four treated and twelve controls the constant probabilities 1/4 and 3/4 make both scores zero and the refitted regressions stay at 1/2. |
| Point arithmetic and adoption | Verified. At the treated floor, one event gives (1/16)/(1/4) = 1/4. Initial correction gives (1/16)/(1/2) − (1/8 − 1/2) = 1/2. See `iptw.py:751–801,1638–1665,1799–1833,2109–2143,2179–2193`. The example needs no claim about which failed endpoint returns. |
| Keys, forms and range | Verified. `iptw.py:1443–1535,1870–1919,1923–2100` require whole stochastic owners and original axes. Keep the reference and natural-course checks for PAF, skip natural course for RR/OR, preserve the original default-list decision before filtering. An initial one-step mean can survive with no final margin, but a guarded binary ratio requiring that margin cannot. Complete-data ey_obs reads no key. |
| Fold, cap and replay rules | Feasible. `iptw.py:803–855,1546–1679,1736–1798,1835–1848,2206–2222` support the staged design and require addressing the original requests separately from the filtered config and first draw. See finding 1 on a side effect outside the local solve. |
| Tests, docs and evidence | No other finding. The exact W8 and truncation touching controls distinguish successful contact from rejection. The proposed failure spies, partial-owner and repeat tests complement them. The technical reference at 80–103 and 256–321 requires the planned edits. The four entries at `tests/studies/evidence/registry.py:1122–1125` match. First-divergence checks, indirect consumers, eligibility and original pairing denominators are required. No new learner, estimator, support option, interval theory or simulation design in this amendment. |

## 1. Minor. Include kept reduced learners in rollback tests

The appendix requires rollback of counters and diagnostics, but the refit
also writes outside the key. `estimators/iptw.py:1591–1617` calls
`next_round` before fitting. `learners/_keeping.py:374–394,425–444,750–757`
advances a draw counter and collects filed models into the public store.
A rejected refit after one fold files can leave an incomplete round on a
surviving one-step or independent result even if all local arrays roll
back. This affects inspection only (`learners/kept.py:1–14`).

Include the draw's round counter and new learner entries in the transaction.
Keep rejected attempts separately identifiable from committed fold sets.
Add a `keep_learners=True` failure after filing a fold and verify complete
committed labels, no leaked rejected round, intact independent keys, and
the same estimates with keeping off. Follow the serial and parallel store
checks in `tests/unit/test_keep_learners.py:1–19,143–182`.

## Response

| Finding | Decision | Section in appendix rev 2 |
| --- | --- | --- |
| 1 (minor) | Adopted. Stage draw counters and fold filings together. Check rollback and keeping-off parity in serial and parallel. | [Per-key transaction](adaptive-safety.md#per-key-transaction) and [Verification and evidence](adaptive-safety.md#verification-and-evidence) |
