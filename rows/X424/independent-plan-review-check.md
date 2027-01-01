# X424 rev 1 findings checked for rev 2
Waiting for independent review. Keep the blocker open through that reading.

- B1 confirmed. pole.py extrap 500 gives .884 supported under rev 1, .961 supported and .962 overall with set. Use the initial prediction throughout, with a residual denominator guard. Oracle and attack replays in §2a.
- M1 confirmed. The attack replay covered all 72 former pole cases yet rev 1 missed 56 of 63 on extrap. Gate extrap, require its own slope control to fail, report empty separately (187/203 in paired.py).
- Minor 1 accepted. fold.py thin ordinary gives 932 and 958 hits per 1000, ordinary SE ratio 1.00278. Require the X413 subgroup check at integration.
- Minor 2 accepted. Extrap draw 6 must carry thin_data/few_events at X413 integration. Keep S1, no label change first.
- Minor 3 accepted. Section 7 covers implausibly low limits and prediction in empty groups.
- Minor 4 confirmed. logratio.py 400 gives rr .5175/.6525/.3550 for few/extrap/ref_p2. Keep log ratios and the cluster question in X426.
