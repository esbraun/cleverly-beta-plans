import collections, pandas as pd, numpy as np
from tests.studies import mediation_static_properties as mp, mediation_static as study
keys = mp.payloads()
c = collections.Counter(); eq = collections.Counter()
for k in keys:
    g,name,cell,rep,n,req,s,f = k[0]
    c[g]+=1; eq[g]+= n/2000
print(dict(c)); print({k:round(v) for k,v in eq.items()}, 'total eq', sum(eq.values()), 'draws', len(keys))
seeds=[k[0][6] for k in keys]; print('unique sample seeds', len(set(seeds)), 'of', len(seeds))
pil = pd.read_csv('tests/studies/mediation_static_pilot.csv')
sec = pil.groupby(['law','cell'])['seconds'].first()
print(sec.describe())
# cost by group with measured rates
tot=0
for k in keys:
    g,name,cell,rep,n,req,s,f=k[0]
    if g=='robustness': r=sec.get((name,cell), np.nan)
    elif g in ('calibration','type_i','power','witness'): r=sec.get((name if name in ('S','S0') else 'S','truth'))
    else: r=sec[('S','truth')]*n/2000
    tot+=r
print('CPU-h at measured cell rates', tot/3600)
print('robustness cells', sum(1 for n in ('S','S0') for cl in study.CELLS[n] if cl not in study.SHARED_FITS))
