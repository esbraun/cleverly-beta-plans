implement

X240 rev 2 at plans be95e74462535ae51eee49f0c0946deda8f43261, reviewed against cleverly-tmle bdeda5662418857d758475b5b8d540aefb53ce54.
Blockers 0, majors 0, minors 0, nits 0.

Repeat limited to the remediation table and sections 4, 7 and 8 in `git diff f96efc047 df9c8350b -- rows/X240/plan.md`. The canonical study directory has no diff from the plan's library baseline bd9cb302d.

| Claim | Verdict |
| --- | --- |
| Derived witness | Resolved. In src/cleverly/estimators/base.py:1049–1084 a smooth contrast accepts an independent display name. A product of supported means named rr can expose accidental inheritance even when the renamed OR is handled. The genuine RR control checks the opposite error (base.py:1227–1289 and inference/results.py:1719–1724). |
| Finding 1, evidence | Resolved in the plan. The summary check below reproduces the revised ranges and failure identities. The matched minimum means the minimum within Design II. The overall minimum belongs to Design I. Section 7 requires checking actual keys as well as values, covering the stale maximum primary coverage and matched minimum captions at method-evidence/case-control-known-prevalence.md:202–208. |
| Finding 1, reading and scope | Resolved. Section 7 covers the contradictory reading, controls and exclusions at lines 144–175, separates diagnostic reports from gated detections and retains X151-F5. Checked technical-reference/point-treatment-tmle.md:795–799,835–843, evidence.md:109–112, index.md:35, roadmap-delivered.md:14 and roadmap.md:646,858. The target list and exceptions agree with method-evidence/validation-grid.md:46. |
| Order | Section 8 now requires the separate statistical-claim review before CI. The correction preserves pending notices and changes no recorded evidence, learner, study or theory. |

### Summary check

Run from tests/canonical/case_control_known_prevalence with Python on standard input.

```python
import csv
p,q=[list(csv.DictReader(open(f+'.csv'))) for f in ('performance-tests','properties')]
g=[r for r in q if r['role']!='diagnostic']
for rows in [p,g]:
 print(len(rows),sum(r['passed']=='True' for r in rows))
print(len(q)-len(g),[r['cell'] for r in g if r['passed']=='False'])
for k,rows in [('primary',p)]+[(s,[r for r in q if s in r['cell'] and (not s.startswith('design') or r['role']=='positive')]) for s in ('design_i_j','design_ii_j','shrun','noise')]:
 print(k,len(rows))
 for col in ['se_ratio','coverage']:
  a=[(float(r[col]),r.get('cell','')) for r in rows]
  if a: print(col,*[(round(v,4),c) for v,c in (min(a),max(a))])
```

Output condensed to counts, failing target names and point ranges, rounded to four decimals.

- Primary 12/12, gated 49/52, diagnostics 8. Failures are Design II J=2 ate, ey1 and rr.
- Primary SE ratio 0.9860–1.0444 and coverage 0.9375–0.9642.
- Design I positives (8) SE ratio 0.9935–1.0161 and coverage 0.9422–0.9525. Minimum ratio at J=1 ey0.
- Design II positives (4) SE ratio 1.0192–1.0481 and coverage 0.9522–0.9642. Minimum ratio at J=2 ey0.
- Shrunken and noise controls (12 each) SE ratios 0.6954–0.7337 and 0.7032–0.7473 respectively.

### Findings

None.
