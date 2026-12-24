amend then implement

# X210 independent plan review, rev 1

Plan `c0fa1d57b29671d51825156c795dcb41958c54fe` on plans main `fafb8c4ea868`. Library `e4fbbc29054e7804c4e8054e365b1de813516700`.

Blocker 1 · major 0 · minor 0 · nit 0

| Claim | Verdict |
| --- | --- |
| Scope and sources | No finding. EFA-027 at external-review/external-follow-up-audit-findings.md:2042–2065 and rows/X210/scope.md allow the two marginal conclusions. The observed paired difference can be reported descriptively. |
| Fits and pairing | No finding. tests/studies/ltmle_survival_properties.py:3–22,311–375,517–522 separates curve_always and uses one calibration fit for all_reported, including duplicate parameters. Independent reconstruction below verifies matching keys and figures. |
| Scales | No finding. tests/studies/evidence/simultaneous.py:3–22,282–323,477–512 uses each procedure's own transformation and cutoff. The unequal stored statistics rule out reading these records as a common statistic with two cutoffs. |
| Rules and theory | No finding. property_verdicts.py:922–978,3238–3257 implements separate endpoint rules. The band interval passes both. The control interval fails band calibration. Counting indicators introduces no new estimator, identification assumption, influence curve, estimated index or linear remainder. No new interval ships. |
| Witnesses | No finding. tests/unit/test_simultaneous_cells.py:128–152 can exercise equality, strictness and reversed ordering with both gates green. Swapping the real records instead tests sign, with the swapped positive failing. Balanced discordances, cutoff substitution, bit corruption and key mutations address false nesting, wrong scale and mispairing. |
| Study gate | No finding. guide/studies.md:264–346 and docs/development/method-benchmarking.md:673–684 support unaffected status. Existing marginal verdicts remain valid for their stated targets. No power, sizing or red-cell decision arises. A new study or rule would require design review first. |
| Plots and assessment | No finding. Explanations and independent tests add no result, method, family, engine, estimand, option, support key or input to either surface. |
| Documentation | Finding 1. Verified inference.md:2176–2180, default-simultaneous-bands.md:30, ordinary-survival-curve-longitudinal-tmle.md:122–123,181–192,214–217,272 and roadmap.md:617 including the selection caveat. The code comments in test_method_evidence.py:2125–2141 and mar_arm_indexed_laws.py:383 need the planned clarification. |
| Open questions and nuisance standard | No finding. No open questions. The declared calibration configuration uses law.CellMeans for outcome, pseudo-outcome, treatment and censoring (ltmle_survival_properties.py:192–200,517–522). X210 only reads coverage records. It adds no learner, class tracking, certification or advice changing user responsibility for validation. |

## Findings

1. **Blocker. The page list leaves unsupported critical-value claims in place.** Under docs/technical-reference/method-evidence, default-simultaneous-bands.md:140–141 infers that each critical value works from pointwise undercoverage. stacked-arm-indexed-missing-outcome-cvtmle.md:288–291 claims restoration of nominal coverage by the wider critical value. The separate quantile check at lines 293–306 tests critical-value accuracy. It cannot establish the effect on coverage holding scales fixed. Calibration also permits below-nominal coverage. Add both passages to §7 and the focused checks in §4. Read whole paragraphs across line breaks. State each applicable marginal result, retain red cells and the separate quantile check, and remove causal attribution and nominal restoration. No rule change is needed.

## Reproduction

From the library checkout, `git grep -inE 'X210|does work|wider critical|restores the nominal' -- docs 'tests/*.py'` located the additional claims at default-simultaneous-bands.md:141 and stacked-arm-indexed-missing-outcome-cvtmle.md:291. Read adjacent lines for context.

Read-only Python command from the library root, using the sibling checkout's environment.

```powershell
@'
import csv, pyarrow.parquet as pq
from collections import Counter
from scipy.stats import binomtest
p='tests/canonical/ltmle_survival/'
a,b='all_reported__simultaneous_band','all_reported__pointwise_joint_control'
D={a:{},b:{}}
for r in pq.read_table(p+'property-replicates.parquet',filters=[('property','=','simultaneous_coverage'),('cell','in',[a,b])],use_threads=False).to_pylist():
    d=D[r['cell']]
    i=r['replicate']
    assert i not in d and r['role']==('positive' if d is D[a] else 'control')
    assert (r['n'],r['requested_replicates'],r['failed_replicates'])==(2000,9600,0)
    assert r['covered']==(r['estimate']<=r['std_error'])
    d[i]=(int(r['covered']),r['estimate'])
x,y=D.values()
assert x.keys()==y.keys()==set(range(9600))
print(Counter((x[i][0],y[i][0]) for i in x),sum(x[i][1]!=y[i][1] for i in x))
for r in csv.DictReader(open(p+'properties.csv')):
    if r['property']=='simultaneous_coverage' and r['cell'] in D:
        k=sum(t[0] for t in D[r['cell']].values())
        l,h=binomtest(k,9600).proportion_ci(.99)
        assert all(abs(v-float(r[c]))<1e-8 for c,v in zip(('coverage','coverage_ci_lower','coverage_ci_upper'),(k/9600,l,h)))
        print(k,round(k/9600,5),round(l,8),round(h,8),bool(.92<=l<=h<=.98),bool(h<.95))
print(round(1996/9600,5),round(100*(.95-8936/9600),2))
'@ | ../cleverly-tmle/.venv/Scripts/python.exe -B -
```

Output gives paired indicators and unequal-statistic count, then successes, coverage, exact endpoints and both predicates for each record, then signed difference and percentage-point shortfall. All assertions passed.

```text
Counter({(1, 1): 6940, (1, 0): 1996, (0, 0): 664}) 9600
6940 0.72292 0.7109895 0.73462163 False True
8936 0.93083 0.92389435 0.93734089 True True
0.20792 1.92
```

## Remediation

| Finding | Decision | Plan sections | Resolution |
| --- | --- | --- | --- |
| 1 | Adopted | §§3, 4, 7 | Correct both wrapped claims and the Gaussian design explanation. Check complete paragraphs and table rows with mutations. Preserve the two red bands and the independent quantile check. |
