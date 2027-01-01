"""BASE and X413 source copy separately. Save rows on stdout as CSV."""
from repro import *
from importlib import import_module
mod = import_module("cleverly.estimators.tmle")
from unittest.mock import patch

original = mod._point_records
raw = {}
def record(ctx, nuisance, index, intermediate, settings, variance=None):
    raw.update(original(ctx,nuisance,index,intermediate,settings))
    return original(ctx,nuisance,index,intermediate,settings,variance)


def codes(e):
    return set(x.code for x in e.cautions if x.code not in {"poor_overlap","limits_bind"})


def read(f,e,keys):
    from cleverly.inference._readings import read_record
    final = codes(e)
    for k in keys:
        parent = f["ey_obs" if k is None else f"ey{k}"]
        final |= codes(parent)
        found,_ = read_record(raw[k],"arm",parent.plugin_std_error,1.,True,None)
        final.update(x.code for x in found)
    return "+".join(sorted(final)) or "-"


def run(n,mode):
    warnings.simplefilter("ignore")
    print("law,i,key,point,lo,hi,hit,added,label,actual,plan")
    for law in ("ordinary","few","extrap","ref_p2"):
        for i in range(n):
            d,t=sample(law,i)
            if mode=="cluster":
                d["Z"]=np.arange(len(d))//4
                f=fit(d,id="Z")
            else:
                f=fit(d)
            for key,e,u,keys in zip(("rr","natural","or","paf"),ratios(f),t,
                                     ((0,1),(0,None),(0,1),(0,None))):
                l,h=e.ci
                actual=plan="-"
                if mode=="branch":
                    actual="+".join(sorted(set(x.code for x in e.cautions))) or "-"
                    plan=read(f,e,keys)
                print(law,i,key,e.psi,l,h,int(l<=u<=h),e._added,e.support.label,actual,plan,sep=",")


if __name__=="__main__":
    with patch.object(mod,"_point_records",record):
        run(int(sys.argv[1]),sys.argv[2])
