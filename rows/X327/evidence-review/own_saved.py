"""A saved and reloaded result: named estimates, contrasts and the model check's refusal."""
import tempfile, cleverly
from common import *
from f4_singletons import panel, one, diff
d=panel(12,binary=True)
for tag,k in (("rows",{}),("singletons",{"id":"id"}),("clusters",{"id":"g"}),("repeats",{"repeats":3})):
    r=fit(d.assign(g=np.arange(len(d))//4),family="binomial",**k)
    l=cleverly.load(r.save(tempfile.mkdtemp()+"/f"))
    same=lambda a,b:(a.inference,a.deciding_df,a.reference_df,a.psi)==(b.inference,b.deciding_df,b.reference_df,b.psi) and (not a.supplies_inference or a.ci==b.ci)
    lv=["ey_regimen[always]","ey_regimen[never]"]
    print(tag, all(same(r[n],l[n]) for n in r), same(r.contrast(one,[MODIFIER]),l.contrast(one,[MODIFIER])), same(r.contrast(diff,lv),l.contrast(diff,lv)))
