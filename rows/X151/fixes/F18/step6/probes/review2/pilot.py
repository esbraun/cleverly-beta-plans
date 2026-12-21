import json, sys
from tests.studies import sparse_arm_support as s
d=json.load(open(sys.argv[1]))
inp=s.inputs()
for r in d['readings']:
    _, cell, est = r['reading'].split(':')
    key=f"{cell}/{est}"
    g=inp['readings'].get(key)
    if g is None: print("MISSING", key); continue
    c=s.BY_NAME[cell]
    gated = (cell,est) in s.CALIBRATION+s.COVERAGE
    rp = s.reading_pass(cell,est,c.R) if gated else float('nan')
    ok = (g['nsup']==r['n'] and g['x']==round(r['coverage']*r['n']) and abs(g.get('r',float('nan'))-(r['ratio'] or float('nan')))<1e-9 if r['ratio'] is not None else True)
    print(f"{key:28s} R={c.R:5d} dec={r['declared']} n={r['n']} nsup={g['nsup']} x={g['x']} N={g['N']} Nb={g.get('N_bands')} src={g.get('source')} match={ok} pred={rp:.4f} pilot_pred={r['predictive_at_declared']} sized={s.sized_R(c) if c.gated else '-'}")
print("family", s.family())
print("ATT15 pool N", s.ATT_POOL)
