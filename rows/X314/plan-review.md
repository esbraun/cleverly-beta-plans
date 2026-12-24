amend then implement

X314 rev 1 at plans `e7c5ca3307ca473b58806e8a0f90f3328555984c` against library `b8da26d12e79ef2aeb272c4f4359bf7341aab83f`.

0 blockers, 1 major, 3 minors, 0 nits. Repeat after remediation. No fits, pilots or studies run.

## Verified claims

| Claim | Verdict |
| --- | --- |
| 1. Code and history | Read the cited ranges in plan lines 7–8, 39, 64–74, 79, 85–92, 111, 117 and 128, including the historical README and driver at `861e276f`. The raw and calibrated runs change different things. The leverage hook, initial vs final state, binary complement, multicolumn clipping, guard, signed membership and scope claims hold. Both retarget callers already pass fluctuations (`sensitivity/_derived.py:51–79`, `sensitivity/positivity.py:1776–1794`). See finding 1 for consumers. |
| 2. Identification, curve and remainder | No finding. Conditioning the change in inverse weight on the arm and outcome index gives the stated difference. The two linear terms agree with the tower-rule calculation in `dr-tmle/theorem.md:468–526` and the audit. H1, H2 and product conditions remain conditional on the other rates and solves. The existing arm exception at 566–579 remains explicit. No extension of its interval claim. The estimated-index L cell can detect residual bias. |
| 3. First-hand source | No finding. [Published Benkeser et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC5793673/pdf/#page=15), §2, §§3.1–3.2, Theorem 1, (5), Steps 2–6 and Appendices A–B give the target, regressions, subtractions in the variance and conditional remainder requirements. The fitted-index caveat follows from the conditioning calculation. Neither the threshold nor covariance equivalence follows from that paper. |
| 4. Scope | No finding. F44(f) permits a label. The sensitivity follows by differentiating the two log norms, with independent unit-variance directions. It measures concentration only. No new score, selected variance, unlicensed composition or numerical change. |
| 5. Exact checks and mutations | No finding. The injective outcome index in q_right resolves each cell, and the ordered empirical arm frequencies in g_right leave the shape unchanged. Both corrected arm curves equal the EIF rowwise, so their difference does too. In the tied H1 example the two inverse-weight changes have treated conditional average −1/11. The new squared coefficient contribution is $(45^2/5+26^2/2)/121=743/121<7$. This is an oracle variance witness, without taking a derivative through a broken tie. The off-truth, partial-guard and source-specific tests protect terms invisible at truth. |
| 6. Studies | S matches the F18 driver, including the C1 learners in `tests/studies/cluster_mass_concentration_laws.py:73–75,256–266`. SW and W separate overlap from a wrong mechanism, D checks false alarms and calibration, DA reports adaptation, L checks non-H1 bias on all draws. Detection, calibration and control gates have distinct denominators and the red-cell reading is predeclared. The proposed family budget works under the stated alternatives, subject to the promised pilot and full joint sizing before declaration. See 2 and 3. |
| 7. Plots and assessment | No new result class, method, engine, family, estimand, option or support-key value. Existing kinds, matrix and operation eligibility remain applicable. The sparse status can still change a particular downstream refusal and explanation. See 1. |
| 8. Documentation | Searched docs and tests for X314, F44(f), DR calibration and the sparse status. The roadmap clause, historical evidence and technical pages are covered. See 4. |
| 9. Open questions | Retain the threshold as a prospective diagnostic until the independent pilot tests both detection and yield. Revisit failure here before registration. Reject shared stabilization generally on the H1 counterexample. |
| 10. Nuisances | No finding on any of the four points. Exact-law oracle shims and CellMeans are test fixtures. C1 interaction logistic, logistic treatment and inherited reduced treatment, signed least squares, empirical cell and bin means, shifted or clipped treatment tables, shallow trees, L's offset and omitted-variable GLMs and cubic least-squares/logistic reductions are study instruments. F18 isotonic rescaling is part of the diagnostic. No new general learner, class inspection or certification gate. DA errors are descriptive. The docs require user choice, validation and tools. |

## Findings

1. **Major. Carry the correct reason through reconstructed support and status-only text.** Plan lines 67–68, 74 and 124 cover the estimate and summary and require propagation to the band. They leave the reason reconstruction unspecified. In `src/cleverly/_support.py:4376–4384,4417–4433,6518` and `inference/results.py:2470–2476`, band and bootstrap support substitute text only for the old unavailable-count marker. Otherwise they reconstruct the stock inverse-propensity reason. The band can append that reason even when it also combines the correct member text. `assessment.py:5493–5502` and `validation/nuisance.py:801` can read only the status note. A corrected-coefficient-only warning can fire with entirely flat inverse propensities. In that case the old reason is false. Also, a second call to `_arm_leverage.py:782–849` rebuilds support from classification, losing a prior count or concentration note unless explicitly preserved. Specify a reason override for reconstructed support, inclusive status-only wording, and a merge of old and new notes including row records. Test a high-count flat-propensity k-only case, an unavailable input and a mixed old/new case through estimate, band, bootstrap, assessment and derived ratio. Pin the documented copy contract in `inference/influence.py:1190–1219` where only supported copies are downgraded and draw statuses stay unchanged.

2. **Minor. Specify how the negative control rebuilds the bounded intervals.** Line 97 says to shrink the SE and rebuild endpoints. For a bounded ATE, `inference/influence.py:2459–2480,2532–2585,2793–2820` reads both component variances and infers correlation from the difference variance. Shrinking only the difference changes the implied correlation. Specify scaling the whole arm covariance by $.70^2$ with the same leverage and df, then rebuilding the arm range-logit limits and correlated MOVER. Pin unit scaling to the original endpoints and test that the mutation preserves correlation and shrinks the intervals on a nondegenerate witness. Keep the numerical control separate from the unmodified fit.

3. **Minor. Correct the incremental-detection tail.** Line 99's upper bound is too small. The first accepted count is 2,286 and the miss probability is about $4.13\times10^{-139}$. Use $5\times10^{-139}$ as the upper bound. No budget change.

4. **Minor. Add the reader-facing explanation.** Plan line 128 omits `docs/user-guide/inference.md:307–328`, which explains the floor and why DR-TMLE skips calibration. Explain that the new warning can also occur above the floor and that the switch leaves this check in force. Keep the technical details in the planned reference pages.

## Deterministic arithmetic checks

Power calculations used the following Python input via PowerShell here-string piped to `python -`. The first five lines give the two-sided exact-interval acceptance ranges and miss probabilities, followed by the ratio and auxiliary checks. The denominator 3,960 is the plan's analogous conservative allowance at 4,000.

```python
from scipy.stats import binom,norm
from math import sqrt,log
for n,p,l,u,q in [(4400,.999,.99,1,.005),(4400,.70,.50,1,.005),(4356,.95,.92,.98,.005),(1200,.95,.90,1,.005),(1200,2*norm.cdf(1.372)-1,0,.92,.005)]:
 a=int(binom.isf(q,n,l))+1 if l else 0
 b=int(binom.ppf(q,n,u))-1 if u<1 else n
 print(n,p,a,b,binom.cdf(a-1,n,p)+binom.sf(b,n,p))
for n in [3960,4356]:
 t=norm.cdf(2.57583+sqrt(n)*log(.93)/.8)+norm.cdf(2.57583-sqrt(n)*log(1.07)/.8)
 print(n,t,1-16*t)
print(norm.cdf(2.57583-sqrt(1200)*log(.93/.7)/.8))
print(binom.cdf(19,5600,.0065))
print((36.4/.0065**2+2160/.9**2)**2/(36.4/.0065**4+2160/.9**4))
```

```text
4400 0.999 4373 4400 4.635086392523093e-14
4400 0.7 2286 4400 4.129753534577058e-139
4356 0.95 4054 4243 1.1639989342393653e-08
1200 0.95 1107 1200 1.772341778771321e-05
1200 0.8299365621868726 0 1078 6.984945899376404e-12
3960 0.003880335657986337 0.9379146294722186
4356 0.0016468342907263967 0.9736506513483777
1.165185454054393e-22
0.001131279592838987
36.62567615030787
```

Independent main-only SD ratios by conditional variance decomposition, same command. The q_right scores pool to one isotonic level in each arm. W has ordered, distinct levels. Order is EY1, EY0, ATE.

```python
from math import sqrt
for w,p,g,y in [([.5,.3,.2],[.4,.6,.25],[.55,.35,.45],[[.7,.5,.8],[.4,.2,.6]]),([.7,.3],[.25,.75],[.15,.85],[[.2,.8],[.2,.8]])]:
 E=lambda z:sum(a*b for a,b in zip(w,z))
 def var(q): return E([(a-E(q))**2 for a in q])
 r=[];s=[]
 for q in y:
  f=E([a/b for a,b in zip(p,g)])
  r.append(E([c*(1-c)/a for a,c in zip(p,q)]))
  s.append(E([a*c*(1-c)*(1/a-1/b+(1/(f*b) if len(p)==3 else 1/a))**2 for a,b,c in zip(p,g,q)]))
  p=[1-a for a in p];g=[1-a for a in g]
 v=[var(q) for q in y]+[var([a-b for a,b in zip(*y)])]
 print([round(sqrt((a+c)/(b+c)),6) for a,b,c in zip(s+[sum(s)],r+[sum(r)],v)])
```

```text
[1.010018, 0.884197, 0.956069]
[0.591122, 0.824557, 0.628981]
```

## Remediation for rev 2

| Finding | Decision | Sections changed | Resolution |
| --- | --- | --- | --- |
| 1 | Adopted | 3, 4, 6 | Merge old and new notes down to row records, override reconstructed reasons, broaden status-only wording and test consumers and copy semantics. |
| 2 | Adopted | 5, Decision, controls and power | Scale the full covariance in the separate D control and check unit endpoints, correlation and interval shrinkage. |
| 3 | Adopted | 5, Planning calculation | Correct the incremental miss bound at the 2,286 cutoff. The budget stands. |
| 4 | Adopted | 7 | Explain the above-floor warning and switch behavior in the inference user guide. |
