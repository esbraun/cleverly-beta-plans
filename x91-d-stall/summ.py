import json, glob, numpy as np
recs = [json.loads(l) for f in glob.glob('/tmp/claude-0/sep/batch_study_*.jsonl') for l in open(f)]
print('fits', len(recs), 'converged', sum(r['conv'][0] for r in recs))
print('stages', sorted({(r['stats'].get('iterative', [0])[0] > 0, r['stats'].get('jacobian', [0])[0] > 0) for r in recs}))
bad = [r for r in recs if not r['conv'][0]]
for r in bad: print('UNCONVERGED', r['rep'], r['stats'])
d = np.array([[ (v['new'] - v['old']) / v['se'] for v in r['rows'].values()] for r in recs])
print('|new-old|/SE: max', np.abs(d).max().round(3), 'median of per-fit max', np.median(np.abs(d).max(1)).round(3))
covn = np.mean([v['cov'] for r in recs for v in r['rows'].values()])
print('coverage among these fits (new)', round(covn, 4))
print('sec median', np.median([r['sec'] for r in recs]))
