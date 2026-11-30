import collections
from tests.studies import mediation_static_properties as mp
keys=mp.payloads(); d=collections.defaultdict(list)
for k in keys: d[k[0][6]].append(k[0][:5])
for s,v in d.items():
    if len(v)>1: print(s,v)
# fit seed collisions
d2=collections.defaultdict(list)
for k in keys: d2[k[0][7]].append(k[0][:5])
print('fit collisions', sum(1 for v in d2.values() if len(v)>1))
# against pilots
from tests.studies import mediation_static_pilot as p, _mediation_static_law as law, mediation_static as study
ps=set()
for name in ('S','S0','Sv','S_cont'):
    for r in range(1000): ps.add(p.seeds(study.STREAMS['pilot'],name,'pilot',r)[0])
    for r in range(16000): ps.add(p.seeds(study.STREAMS['calibration_pilot'],name,'truth',r)[0])
study_seeds=set(d)
print('pilot-study overlap', len(ps & study_seeds), 'pilot seeds', len(ps))
