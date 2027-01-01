# X405 review check at ab7b9df6

1. Confirmed. With unit ratio bounds, substituting the shown exact 99% upper end in row_passes turns 4 passes into 4 failures. For (hits, fits, withheld), F curve (27400,30000,240) moves .917468 to .924683, R omission (7268,8000,160) .916620 to .934409, both ceilings (7801,8000,80) .979389 to .988267.
2. Confirmed. Rebuilding projection.csv gives an exact match. Fold targeting loses round(40000 × 33/600) of 37543 hits, leaving .883575 with lower end .879386.
3. Confirmed need for both ratios. Alternating 0/1 errors and SE 1 on 564 shown, 3 on 36 withheld give 2.2381 overall and 1.9982 shown using sample SD. Historical .9826/.9810 needs absent property-replicates.parquet.
4. Confirmed 17 other study modules matching the non-finite estimate or SE L4 stop. The 449/144/75 sibling screens were not repeated.
5. Confirmed 3 unreported statuses. A constructed 2000-row frame with all treated outcomes 1 gave 4 constant-arm readings with two NaNs among 5 estimates. Only separation qualifies.
6. Confirmed. The first of 36 arm-means keys at budget 1 has J=4, the minimum. A single key leaves 35 unchecked.
7. Confirmed drift. registered() gives 253, up 3 from rev 1 and 2 from review. No registered draws or runner timing repeated.
