import json
from pathlib import Path
from tests.studies import mediation_static_pilot as p
raw=p.read_raw([Path('/home/user/x5-pilot/calibration'),Path('/home/user/x5-pilot/engine')])
for key in [('calpilot','S','',0),('calpilot','S','',5000),('calpilot','S0','',15999)]:
    rec=p.one_calibration((key[0],key[1],key[3]))
    a=rec['fits']['truth']['readings']; b=raw[key]['fits']['truth']['readings']
    print(key, max(abs(a[k][0]-b[k][0]) for k in a))
pk=[k for k in raw if k[0]=='pilot'][:1]
print(pk, list(raw[pk[0]].keys()))
