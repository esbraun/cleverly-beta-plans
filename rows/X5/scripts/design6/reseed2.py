from pathlib import Path
from tests.studies import mediation_static_pilot as p
raw=p.read_raw([Path('/home/user/x5-pilot/engine')])
for key in [('pilot','S','',7),('rung','S','',3)]:
    if key not in raw: print('missing',key, [k for k in raw if k[0]==key[0]][:2]); continue
    rec=(p.one if key[0]=='pilot' else p.one_rung)((key[0],key[1],key[3]))
    d=0
    for cell,v in rec['fits'].items():
        if 'readings' in v: d=max(d,max(abs(v['readings'][k][0]-raw[key]['fits'][cell]['readings'][k][0]) for k in v['readings']))
    print(key,len(rec['fits']),d)
