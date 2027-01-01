# X410 — third attempt

**Stopped for good at step 1. Close X410 as documented.** With ordinary binary64 weight conversions, universal scale invariance and the variance floor force widening even at the center of a rounding bin. No library change, plan, commit or push.

**Documentation sentence**

> When a longitudinal fit has a boundary node, rounding nearly equal treatment weights can change which rows contribute to the variance bound, so reordering rows or changing the units of observation weights can materially change the confidence interval even when the estimated risk stays the same.

## Rule tested

Compute each normalized order exactly from the supplied numbers and enclose all values allowed by floating-point arithmetic. Keep main’s cut when the enclosure stays in one rounding bin. Where a split is possible, also take the cut isolating positive mass without followers before summing, and retain the larger reach.

## Failure in one conversion

The probe uses 256 rows, 64 treated, a known target treatment probability of 1/4 and a policy probability of 5/8. Treated rows get weight 1.5 and the others get 1.5 + k × 2^-52. Risk stayed 0.076171875 to ten decimals.

|Input|Main SE|Local SE|
|---|---:|---:|
|k = 0, exact tie at 2.5|0.0210171140|0.0210171140|
|k = 18,014,134|0.0210171140|0.0210171140|
|k = 18,014,135|0.0210171140|0.2394112419|
|Either preceding pair multiplied by 0.7500000000000004|0.0210171140|0.2394112419|
|k = 20,000,000|0.2394112419|0.2394112419|

Both conversions give exactly (1.1250000000000007, 1.1250000029999567). The first changes the proposed SE by a factor of 11.39. The seeded shuffle gave the same displayed local SEs. Main’s intervals at the endpoints were [0.043902, 0.128963] and [0.000105, 0.984822].

## Why changing the enclosure cannot solve it

For weights a and z the exact orders are 2.5 times each weight divided by (a + 3z)/4. Put u = 2^-53 and b = (n+8)u/(1−(n+8)u). The probe checks whether the lower order times (1−b) reaches 2.5−5e-9 or the upper times (1+b) reaches 2.5+5e-9. These are the only relevant edges in this family.

Each positive term in the sum passes through at most n−1 additions, so the relative sum factor is a weighted average of products of at most n−1 factors in [1−u,1+u]. Normalization, reciprocal probability, policy multiplication and final multiplication add five factors. Allow two more for rounding the input conversion in numerator and denominator and one for multiplication by 1e8 before nearest-integer rounding. The decade is fixed here. Each factor or reciprocal lies in [1−u,1/(1−u)]. The product of at most n+8 factors lies in [1−b,1+b] since (1−u)^j ≥ 1−ju by induction. At the genuine tie the radius is 7.33e-14, far inside the 5e-9 half step.

**The contradiction is independent of that bound.** Write D(k) for the input above. For every k from 0 through 19,999,999 choose m = 1 + ((1−k) mod 4) and s = 0.75 + m × 2^-53. The script checks all 20 million pairs of products, using public fits at selected points only.

In units of 2^-52 above 1.125 the exact second-weight product is 3(k+m)/4 + km × 2^-53. Since k+m is 2 modulo 4, the leading term is 3j + 1.5 for integer j. The correction is positive and below 1e-8 except at k=0, where the tie rounds to even 2. The next weight with the same s gives 3j + 2.25 plus a correction below 1e-8. Both round to 3j + 2. The first weight is identical throughout each pair.

Thus D(k) and D(k+1) have identical rescaled inputs. Scale invariance forces equal outputs for every adjacent pair and hence for the two endpoints. The safe tie requires SE 0.0210171140 while the floor requires at least 0.2394112419. Even allowing small numerical variation, some single conversion must change SE by at least (0.2394112419−0.0210171140)/40,000,000, approximately 5.46e-9. The proof concerns rescaling with rounded products, as in the earlier decimal witnesses. Restricting the guarantee to exactly representable products would change the requirement.

## Scope and checks

The failure precedes steps 2–4. I did not run a third ordinary-design screen, a truth comparison or registered studies, and made no new prevalence or coverage claim. No study CPU-hours were spent. The earlier 473/864 result concerned unrestricted splitting. No PR implementation was needed or verified. The public counterexample uses one visit, no clusters, no zero weights and no fitted treatment chances.

At BASE see src/cleverly/data/validate.py:627-632 for normalization, src/cleverly/longitudinal/hazard.py:1134-1146 for mass and order, src/cleverly/inference/node_variance.py:146-158,209-228 for rounding and reach, and src/cleverly/data/known_mechanism.py:451-470 for declaring the weighted target law.

## Shell record

Start date -u was Fri Jan  1 19:03:41 UTC 2027. The workspace was absent. Network use was GitHub for both repositories and the Python package index and its package downloads for the locked environment.

- git clone --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-tmle tmle → Cloning into 'tmle'...
- git clone --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-beta-plans plans → Cloning into 'plans'...
- Requested sparse patterns, checkout --detach and rev-parse HEAD → ab7b9df6ae9d323ca24831803b1a2ad1e06a211b and c0033762af8be4a051284bddd2967cfa9b2ed17f
- git -C plans restore --source=77fd9fa5c4f037aa657859bcab2e01069482a9c2 --worktree -- rows/X410/ → no output. The two files below are the changes relative to that restored row.
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project → + wcwidth==0.9.4
- PYTHONPATH=tmle/src:tmle with tmle/.venv/bin/python -c 'import cleverly; print(cleverly.__file__)' → verified suffix tmle/src/cleverly/__init__.py
- tmle/.venv/bin/python plans/rows/X410/probes/enclosure.py → first run required mechanism_law for nonuniform weights. With the known target law declared, the last line was

    split True 0.076171875 0.2394112419 0.2394112419 0.2394112419 0.0001047629 0.9848223666

End date -u was Fri Jan  1 19:06:49 UTC 2027.

