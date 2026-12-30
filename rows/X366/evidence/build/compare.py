from pathlib import Path
import json,struct,math
from collections import Counter
root=Path(__file__).parent
def load(tree,name):return json.loads((root/(tree+'-'+name+'.json')).read_text())
for name in ('null_control','null_control2','bits'):
    a,b=(load(tree,name) for tree in ('base','tmle'))
    assert a.keys()==b.keys()
    c=Counter()
    for k,x in a.items():
        y=b[k]
        if name=='bits':
            if not isinstance(x,dict):
                assert x==y,(k,x,y)
                c['same rejection']+=1
                continue
            for key in x:
                if key in ('estimate','side','same','boot'):
                    assert x[key]==y[key],(k,key)
                    c[key]+=1
                    if key=='estimate':
                        c['estimates']+=len(x[key])
                        c['intervals']+=sum(len(v)==6 for v in x[key].values())
                    continue
                if x[key]==y[key]:
                    c['same replays']+=1
                elif isinstance(x[key],dict):
                    finite=all(math.isfinite(struct.unpack('>d',bytes.fromhex(h))[0]) for row in x[key].values() for h in row[:-2])
                    if finite: print('finite replay refused',k,key,y[key])
                    c['finite replay refused' if finite else 'nonfinite replay refused']+=1
                elif isinstance(y[key],dict): c['rescued replay']+=1
                else:c['changed exception']+=1
            continue
        group='fit' if name=='null_control' else k.split()[0]
        if isinstance(x,list):
            if x!=y: print('LOST OR MOVED',k,x,y)
            c[group,'same' if x==y else 'lost or moved']+=1
        else:c[group,'rescued' if isinstance(y,list) else 'refused']+=1
    print(name,len(a),c)
