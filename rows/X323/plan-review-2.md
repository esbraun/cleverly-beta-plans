Verdict — implement

X323 rev 2 at plans 7e13a8d22350e7663041caad945d7fcb700ae6ad, read on main
4cb82c8c419511dce4fcb03269cfa4f1c5c24b0a against library
8eb4dc1501c890fbe451b5a0058a5f97610a2f55. Repeat limited to F1, its
remediation and the changes in sections 3 and 4 since 6fe5dcfb139c.

Blocker 0, major 0, minor 0, nit 0.

| Claim checked | Verdict |
| --- | --- |
| No-summary exits | No finding. At results.py:2021-2025 either absent draws or missing summaries can end the call. Checking present selected estimates and any supplied derived estimate at each exit preserves missing-draw behavior when codes are unnecessary or supplied. The wrapper forwards both arguments and retains identity at 2106-2130. |
| Complete draws | No finding. At results.py:2026-2052 mixed intervals fail before the callback, while missing BCa derived estimates fail after finite rows are evaluated. The revision preserves both diagnostics ahead of missing codes and advances the BCa check only when the guard would refuse the call. The resampling rule stays intact. |
| Test sensitivity | No finding. The messages match test_bootstrap_intervals.py:686-704. A failing callback exposes evaluation on either clustered collision. A finite BCa draw with a deliberate callback exception detects a misplaced unconditional early BCa check on independent and supplied-code calls. |

F1 resolved. No new findings.
