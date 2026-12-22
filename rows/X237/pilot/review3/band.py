from dataclasses import replace
from cleverly._support import combine_support, Support, band_support, support_for, Classification, registered_rows
import cleverly._support as s
row=next(r for r in registered_rows() if r.id=="T01.binary")
N="WIDTH-NEUTRAL no study measured this kind."; W="WIDTH-NARROW the interval is too narrow."
# stand-in for design_width_reason: Classification keeps the record when band_support clears conditions
orig=s.support_for
def patched(c,status,df=None,kind=None,*,policy=False):
    r=orig(c,status,df,kind,policy=policy)
    k=kind or "wald"
    if k=="point": return r
    t=N if k.startswith("bootstrap") else W
    return replace(r,label="experimental",reason=(t if r.label=="supported" else r.reason+" "+t))
s.support_for=patched
c=Classification(row.key,{},row)
est=patched(c,"influence_curve")
for k in ("band","bootstrap_band"): print(k,"->",band_support(c,"influence_curve",[est,est],kind=k).reason)
