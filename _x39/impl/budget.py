import inspect
from tests import long_horizon_design as D
print(inspect.signature(D.calibration_cells))
S=D.streams()+D.bootstrap_streams()
from collections import defaultdict
per=defaultdict(float)
for s in S:
    study=s.name.split(":")[0]
    per[(s.family,study)]+=s.cost()/3600  # CPU-h per replicate
# current calibration cells
cur=defaultdict(float)
for c in D.calibration_cells():
    cur[c.study]+=D.Stream("f2",f"{c.study}:{c.name}",c.config(),c.n,1).cost()/3600
print("calibration per-rep CPU-h", dict(cur))
for k,v in sorted(per.items()): print(k, round(v,5))
# primary per rep: bootstrapped scenarios via truth_boot, others via truth
prim=defaultdict(float)
for study in D.STUDIES:
    for sc in D.scenarios(study):
        fam="truth_boot" if sc in D.bootstrapped_scenarios(study) else "truth"
        prim[study]+=D.Stream(fam,f"{study}:{sc.name}",None,sc.n,1,(study,sc.name)).cost()/3600
print("primary per-rep", dict(prim))
R_cal={"S1":6000,"S2":14000,"S3":16000}; R_tr={"S1":1200,"S2":2000,"S3":1200}
cal=sum(cur[s]*R_cal[s] for s in cur); pr=sum(prim[s]*R_tr[s] for s in prim)
print("calibration", round(cal,1), {s:round(cur[s]*R_cal[s],1) for s in cur})
print("primary", round(pr,1), {s:round(prim[s]*R_tr[s],1) for s in prim})
print("band S1@4000", round(per[("band","S1")]*4000,1), "band_boot S2@2000", round(per[("band_boot","S2")]*2000,1))
