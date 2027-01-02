# X428 rev 2 response to 6b189bbf

M1 confirmed. Ran the review's cuts and added functions on fresh draws 0–7 of extrap,
unequal and twenty from amend.py. Both bounds agree within rtol 1e−9, atol 1e−12.
Used own keys throughout. Five-fold results and oracle in §2a. Added M1 and its isolated
control. Return for independent reading before build or declaration.

1. Accepted. Widths in §1 and reporting cell 14.
2. Accepted. X424 rev 3 helpers in §3. No change to X424.
3. Accepted. Mixed 279/300, exact 99% interval [.8832,.9625]. Gate at risk. All 21 misses
   had both outcomes. Keep the law, sample size and line. No conditional protection claimed.
4. Accepted. §7 names poor_overlap. Verify pre-addition SE at X413 integration.

Run probes/amend.py with arguments below in scratch. Each CSV has one row per fit.
For cost use wn/wb, widened above 1+1e−9. old and new read rev 1 and rev 2 for clusters
or X424 rev 3 and the hypothetical sum for iid. Pilot uses ordinary double sums, BASE
interval scaling for groups and actual interval construction for iid.

    450 extrap iid
    60 shared unequal twenty wrong zero
    60 500_10_0 200_10_0 50_10_0 500_2_0 200_5_1 50_5_1
    300 mixed
