from cleverly import _support_rows as rows, _inference_status as s, _longitudinal_floors as f
from cleverly._support import Support
from cleverly.validation._interpretation import Resolution, cap_tilt, tilt_width
from types import SimpleNamespace as NS
from dataclasses import fields
from itertools import product

def identity(x):
    if x is None:
        return None
    return tuple(identity(v) if isinstance(v,Support) else v
                 for k in fields(x) if k.compare for v in [getattr(x,k.name)])

r = Resolution("L2",True,"",NS(scope=NS(tilts=(-1.,1.))))
records = [Support(label,text) for label in ("supported","experimental")
           for text in ("ok","other")] + [None]
for a,b in product(records,repeat=2):
    assert (identity(a)==identity(b)) == (a==b)
for a,g in product(records,(1.,.5)):
    predicted = tilt_width(a) is None and (g==1 or a.label=="supported")
    assert predicted == cap_tilt(r,a,g).licensed
print("pairs",len(records)**2,"tilts",2*len(records))
before = s.LONGITUDINAL_ESTIMAND_FLOORS
print(len(rows.POINT_ROWS),len(rows.LONGITUDINAL_ROWS),len(s.POINT_ESTIMAND_FLOORS),len(before))
raises = {(a,b):c for a,b,c in f.MODEL_ENTRY_RAISES}
f.MODEL_ENTRY_RAISES = ()
lost = []
for a,b,c in f.MODEL_FLOORS:
    for i,(k,m) in enumerate(zip(f.MODEL_KINDS,c,strict=True)):
        old = before[a,s.PanelDesign(*b),k]
        raw = s._model_floor(a,b,k,m)
        if old!=raw:
            lost.append((old-raw,a,b,k,old,raw))
        merged = max(m,(raises[a,b][i] or 0)) if (a,b) in raises else m
        for mask in (f.UNMEASURED_ENTRIES,()):
            new = s._model_floor(a,b,k,merged,mask)
            f.MODEL_ENTRY_RAISES = tuple((x,y,z) for (x,y),z in raises.items())
            assert new == s._model_floor(a,b,k,m,mask)
            f.MODEL_ENTRY_RAISES = ()
print("lost",len(lost),sorted(lost,key=lambda x:-x[0])[:3])
