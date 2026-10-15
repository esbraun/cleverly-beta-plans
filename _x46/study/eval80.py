import sys
import numpy as np, pandas as pd
sys.path.insert(0,"/home/claude/cleverly-tmle")
from tests.unit import test_longitudinal_repeated_crossfit_design as t
t.READING = pd.read_csv(sys.argv[1])
n = int(sys.argv[2]); st = f"i@{n}"
s, p = t.s, t.p
for label, name in s.IPSI_PRIMARY_LABELS.items():
    row = t.probe(st, "law_i", name)
    print("primary", label, round(row.standardized_bias,4), round(row.se_ratio,4), row.replicates, round(t.bias_pass_probability(t.projected(row,n)[0],1600),4), round(t.predictive_bias(row,n,1600),4))
cells = {}
for label,(fs,sc,name) in p.CALIBRATION.items():
    nn = n if sc=="law_i" else p.FIT_SETS[fs][2]
    row = t.probe(st if sc=="law_i" else t.SETS[sc], sc, name)
    cells[label]=(t.calibrated_pass_probability(row,nn,6000), t.predictive_calibration(row,nn,6000))
    if sc=="law_i": print("calibration", label, round(row.standardized_bias,4), round(row.se_ratio,4), [round(t.calibrated_pass_probability(row,nn,R),4) for R in (3600,4800,6000)], round(cells[label][1],4))
print("family", round(np.prod([v[0] for v in cells.values()]),4), "predictive", round(np.prod([v[1] for v in cells.values()]),4))
for R in (3600,4800):
    tot=1.0
    for label,(fs,sc,name) in p.CALIBRATION.items():
        nn = n if sc=="law_i" else p.FIT_SETS[fs][2]
        tot*=t.calibrated_pass_probability(t.probe(st if sc=="law_i" else t.SETS[sc], sc, name),nn,R)
    print("family at",R, round(tot,4))
b=t.probe(st,"law_i","band","band_covered"); c=t.probe(st,"law_i","band","pointwise_covered")
print("band", round(b.value,4), round(b.value_se,4), [round(t.interval_pass_probability(x,6000,t.band_within),4) for x in (b.value-b.value_se,b.value+b.value_se)])
print("band control", round(c.value,4), round(t.interval_pass_probability(c.value+c.value_se,6000,t.control_below),4))
r=t.READING; cpu=None
