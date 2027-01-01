# X410 — Stopped at step 2

**Main gives two different answers on a genuine tie.** Keeping both answers is incompatible with scale invariance. The variance floor decides which direction the answer must move. I stopped before the plan and full witness rerun. No library code changed.

**Rule in three sentences.** The unrestricted cut isolates positive mass outside the carrying rows and takes the larger of its reach and main’s. The large widening below led me to test a local rule that would preserve genuine ties. No choice of rounding step can do that for every tie while meeting the floor and scale requirements.

## The counterexamples

1. **Exact tie with equal weights.** In 896 rows the supplied treatment probabilities are 1/4 and 105/1024. The policy probabilities are exactly those numbers times 1301/512. All four inputs are exactly representable. The treated order is therefore 2.541015625 in both strata. The second stratum has 128 rows and no treated follower. With weights all 1, main splits the orders and gives reach 0.03722191, SE 0.020153586 and interval [0.051914, 0.132762]. With weights all 0.1 or all 0.3 it joins them and gives reach 0.01106995, SE 0.008797999 and interval [0.068166, 0.102809]. Risk stays 0.083876503. The floor requires at least the first SE at every scale.
2. **Even identical stored orders cannot settle it.** In the 496-row design, weights 0.3 and 0.1 + 0.2 give hazard SE 0.190864487. Multiply both by 0.21 and every weight is bitwise equal to 0.063. There is one computed order in the target cell and main gives 0.028788311. This input is indistinguishable from an intentionally uniform design. The first counterexample stands independently of this rounding during conversion.
3. **Permutation.** At three times the decimal weights, shuffle 1041002 changes iterated SE from 0.138092412 to 0.072760934 and hazard SE from 0.190864487 to 0.098153391. Risk stays 0.234375.

**Why a tolerance cannot fix this.** At this magnitude the nine-digit grid spacing is 1e-8. The exact tie is on a half step. Computing q times the rounded reciprocal of g gives 2.541015625 and 2.5410156250000004. Normalizing 896 equal weights of 0.1 gives 0.9999999999999999 each. That suffices to move the two products into one bin.

For this single-slot example let S be the exact sum, x = (n w_i/S)(q_i/g_i), u = 2^-53 and k = n+4. With normal intermediates and round-to-nearest, each positive summand passes through at most n−1 additions, so the computed sum divided by S is a weighted average of products between (1−u)^(n−1) and (1+u)^(n−1). Normalization, reciprocal, share and final product add five rounding factors. Thus the computed order divided by x lies between (1−u)^5/(1+u)^(n−1) and (1+u)^5/(1−u)^(n−1). Each factor or reciprocal lies in [1−u,1/(1−u)]. Since (1−u)^k ≥ 1−ku by induction, absolute error is bounded by x ku/(1−ku), about 2.54e-13 here. Two such errors cover the observed gap. Even knowing the exact tie leaves two main values. This bound covers the stated arithmetic only, excluding fitted nuisance errors.

**Best remaining choice.** Keep the floor. Permit widening genuine ties only where rounding can change a cut, including exact ties on an edge. Investigate cell membership there using a scale-independent enclosure of possible main cuts. Preserve ties safely away from edges. This requires an exception to the tie requirement and further testing. The example forces at least 2.29 times the smaller SE. I would avoid unconditional splitting given the measured 20.52 times maximum.

## Step 1 results

I tested the owner’s cell cut by separating positive mass outside the carrying rows before summing. The prototype takes the larger of main’s reach and that mass divided by n. This preserves main at each fixed fit and leaves the cluster cut intact. It does not by itself prove a floor over permutations.

Every row below pairs 24 fits. Equal weights, binary baseline shared within units, independent fair treatment at each visit, one fold, hazard LTMLE. Units are rows or clusters of four. Earlier hazards are 0.15 or 0.25 by baseline. At the last visit the untreated hazard is 0.15 and p is the treated hazard. The target always treats except for mix, which draws a fair coin on the same one-visit data as p=0. Change means an endpoint moved by more than 1e-10. Ratios use every comparable fit, including unchanged ones. A dash means the zero risk already withheld inference.

Each entry gives **changed fits / attempts · median SE ratio · maximum SE ratio**.

|Visits|p|Rows/unit|240|600|1200|
|---|---|---|---|---|---|
|1|0.1|1|0/24 · 1.0 · 1.0|0/24 · 1.0 · 1.0|0/24 · 1.0 · 1.0|
|1|0.1|4|0/24 · 1.0 · 1.0|0/24 · 1.0 · 1.0|0/24 · 1.0 · 1.0|
|1|0.0|1|—|—|—|
|1|0.0|4|—|—|—|
|2|0.1|1|0/24 · 1.0 · 1.0|0/24 · 1.0 · 1.0|0/24 · 1.0 · 1.0|
|2|0.1|4|0/24 · 1.0 · 1.0|0/24 · 1.0 · 1.0|0/24 · 1.0 · 1.0|
|2|0.005|1|19/24 · 6.6919 · 7.784|14/24 · 12.2341 · 13.6455|8/24 · 1.0 · 20.3741|
|2|0.005|4|18/24 · 4.609 · 5.7916|14/24 · 8.6029 · 10.1768|7/24 · 1.0 · 15.6939|
|2|0.0|1|24/24 · 6.7777 · 7.5056|24/24 · 12.3433 · 13.972|24/24 · 18.2503 · 20.5217|
|2|0.0|4|24/24 · 4.8687 · 5.4231|24/24 · 9.4272 · 12.245|24/24 · 14.7179 · 16.0966|
|3|0.005|1|23/24 · 3.6539 · 4.2246|16/24 · 6.9687 · 7.7271|12/24 · 5.4539 · 12.0674|
|3|0.005|4|21/24 · 3.2299 · 4.2516|19/24 · 5.7653 · 7.2018|14/24 · 8.7767 · 9.9413|
|1 mix|0.0|1|24/24 · 7.1284 · 8.6417|24/24 · 11.9492 · 13.0086|24/24 · 16.8879 · 20.3703|
|1 mix|0.0|4|24/24 · 4.5727 · 5.7109|24/24 · 8.9176 · 10.059|24/24 · 13.7163 · 14.8691|

Overall 473/864 reportable intervals changed. Another 144 fits withheld inference. These are design-specific diagnostics, not prevalence estimates. The two timed loops took 145.976 CPU seconds combined (0.04055 CPU-hours), excluding startup and a short pilot. No registered study ran. The stop left the oracle, route and study audits, rerun budgets, zero-weight checks and full scale and permutation sweep undone.

**Sources and dependencies.** At BASE, src/cleverly/data/validate.py:607-632 normalizes weights, src/cleverly/longitudinal/hazard.py:1116-1146 forms the order and mass, src/cleverly/inference/node_variance.py:146-158,209-228 rounds and counts, and src/cleverly/longitudinal/sequential.py:5508-5547 applies the multiplier and row and cluster cuts. The X382 and X334 PRs and X385 implementation were not verified. The supplied X385 plan.md:178,190,220 keeps the whole-node supplement. The failure already occurs without clusters, zero weights, fitted treatment chances or repeated folds.

## Shell record

Start date -u was Fri Jan  1 18:51:52 UTC 2027. The prior workspace was gone. Sites used were GitHub for the two clones and the Python package index and its downloads for the locked environment. No commit or push.

- git clone --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-tmle tmle → Cloning into 'tmle'...
- git clone --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-beta-plans plans → Cloning into 'plans'...
- Sparse checkout with the library’s .lean-checkout and the requested plans patterns, then git checkout --detach and git rev-parse HEAD → ab7b9df6ae9d323ca24831803b1a2ad1e06a211b and c0033762af8be4a051284bddd2967cfa9b2ed17f
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project → + wcwidth==0.9.4
- PYTHONPATH=tmle/src:tmle with tmle/.venv/bin/python -c 'import cleverly;print(cleverly.__file__)' → verified suffix tmle/src/cleverly/__init__.py
- Same interpreter, one numerical thread, scripts under plans/rows/X410/probes. The pilot encountered withheld one-visit inference. I separated those cases before the measured runs. Last output lines follow.

    python ties.py → 3 0.005 4 1200 24 24 14 8.7767 9.9413 124.914
    python ties.py --mix → 1 0.0 4 1200 24 24 24 13.7163 14.8691 21.062
    python conflict.py → hazard 0.21 1041003 1 0.234375 0.028788311 [(1, 1, 0.02174992), (1, 1, 0.04312248)]

End date -u was Fri Jan  1 18:57:19 UTC 2027.

