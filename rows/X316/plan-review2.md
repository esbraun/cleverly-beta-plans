Implement — X316 revision 2. Start with the G51 theorem and support audit required by §§2 and 8.

Plans `2d3e1d1bfac1685a435e1899b3d75339482e4cfc`, previous plan `4fe0516ed684d99c7bc5d8f0195d05164fc75cbf`, library `b8da26d12e79ef2aeb272c4f4359bf7341aab83f`.
0 blockers, 0 majors, 0 minors, 0 nits. Independent repeat limited to the prior findings, their remediation and the changed plan and inventory material. Differences remain inventory only. No study launch approval.

| Prior finding and revised claim | Verdict |
| --- | --- |
| 1. G51 clipping, inference and witness | Resolved. In `src/cleverly/longitudinal/drift.py:284–300,407–424,653–660,877–894` the risk curve reverses the survival sign. Conditional on W, the ordinary residual therefore subtracts the hazard error weighted by true preceding survival, the candidate survival ratio and raw over bounded probability. Telescoping the plug-in leaves exactly §2's factor. Held scores vanish independently. The corners below put the entire active box below the floor and the comparison box above it under `tests/studies/survival_dr_tmle_law.py:56–98` and `survival_dr_tmle.py:78,206–221`. Conditional integration protects the tiny signal. The estimated-path split is algebraically correct. The estimated-index restrictions and separate root-n clipping requirement prevent inference from descriptive or green cells alone. The unconditional prose and table in `docs/technical-reference/dr-tmle/theorem.md:751–771` still require the planned correction and existing claims audit. |
| 2. Mixed evidence | Resolved. `tests/unit/test_measured_target_inventory.py:688–751` currently demands coverage per positive. The replacement checks both the full evidence set and the resolved group, including links from shared controls. The new negative tests distinguish a live hold from lost evidence, relabeling, a partial range or a stale blocker. Existing shortfalls at 514–526 remain separate. The no-row mapping at `src/cleverly/_support_rows.py:10068–10073` remains explicit. |
| 3. Displaced coverage | Resolved. `tests/studies/evidence/property_verdicts.py:1043–1108,1256–1268,1483–1560,3196–3204` confirms the closed dispatch. The local family keeps truth, estimate and width fixed. Its upper-endpoint rule agrees with `property_failures.py:701–703,1060–1108` including enumeration of lost replicates. Paired joins, regeneration, cutoff fixtures and unchanged-interval mutation test the intended failure. |
| 4. Sizing and operations | Resolved at plan stage. The delta expression differentiates the reported mean SE over sample spread. Screening cannot qualify a candidate. Joint validation preserves dependence and replays the paired bootstrap in `tests/studies/evidence/inference.py:154–183` and `performance.py:150–168`. The geometric tail allocation sums to the stated family error across both models, intersections and successive fresh looks. Exact cutoffs and illustrative resource counts check out below. The at-target fallback requires diagnosis, feasible balancing and stability checks. Validate the entire roster before certification. Measured throughput, memory, approved shortfalls, predictive fit and actual pass probabilities remain design-review obligations. |
| 5. Prefix locator | Resolved. `src/cleverly/longitudinal/_target_descriptors.py:148–192,281–300` constructs each prefix and uses it for levels and both sides of a difference. The range ends at EOF. |

## Findings

None. The repeat loop is clean. No new learner, plot, operation or support key in the remediation.

## Independent checks

PowerShell from the plans checkout. The probability checks use monotonicity at the box corners and the binomial lower tail for the number of misses at each threshold. The resource check assumes the illustrative rates in §5.4.

~~~powershell
(Get-Content ../x316-lib/src/cleverly/longitudinal/_target_descriptors.py).Count
# 300
git -C ../x316-lib grep -n -w X316 -- docs tests
# no matches
python -c "from math import comb,exp; print([.5/(1+exp(x))**3 for x in [1.45,1.5,-2.45]]);print([[sum(comb(256,k)*p**k*(1-p)**(256-k) for k in range(i+1)) for i in r] for p,r in [(0.05,[3,4]),(.1,[11,12])]])"
# [0.0034295848004281355, 0.003035476046616697, 0.3900572530577992]
# [[0.0010067694172622218, 0.003665973641299831], [0.0006201850104226748, 0.001491215116740919]]
python -c "s=800*4800*2*2000; v=2*256*800*5*10000*4800; print(s,s/1e6/3600,800*2*2000*12/1e4/3600,v,v/2e7/3600,v/2e7/3600/6*.13,1000*4800*24/1e6)"
# 15360000000 4.266666666666667 1.0666666666666667 98304000000000 1365.3333333333333 29.58222222222222 115.2
~~~
