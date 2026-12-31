"""Run once per tree from its root. Compare every parameter of these witnesses."""
import ast,sys,warnings,json,struct
from pathlib import Path
import cleverly
from cleverly.longitudinal import LTMLE, SDR, IPSI, SequentialGComputation, SequentialIPW
from cleverly.estimators import TMLE,AdaptiveIPTW
from cleverly.longitudinal import SurvivalCTMLE, SurvivalDRTMLE
from cleverly.riesz.longitudinal import RieszLTMLE
import pytest
root=Path.cwd()
assert Path(cleverly.__file__).resolve().is_relative_to(root/'src')
print(root.name+"/src/cleverly/__init__.py")
here=Path(__file__).resolve().parent
warnings.simplefilter("ignore")
path=root.parent/"tmle/tests/unit/test_constant_level.py"
tree=ast.parse(path.read_text(encoding="utf8").replace("next(iter(held(r)))","next(iter(held(r)),None)"))
# Remove status assertions only. Capture fitted objects independently at fit return.
class NoAssert(ast.NodeTransformer):
    def visit_Assert(self,node): return ast.Pass()
    def visit_Attribute(self,node):
        if node.attr=="_stacked_rows":return ast.Constant(None)
        return self.generic_visit(node)
    def visit_Expr(self,node):
        if "assert_array_equal" in ast.unparse(node):return ast.Pass()
        if ".setattr" in ast.unparse(node):return ast.Pass()
        return self.generic_visit(node)
ns={}
exec(compile(ast.fix_missing_locations(NoAssert().visit(tree)),path.name,"exec"),ns)
out={}
last=[None]
active=[False]
repeats=0
def bits(x):
    return struct.pack('>d',x).hex()
def watch(cls):
    original=cls.fit
    def fit(self,*a,**kw):
        if active[0]:return original(self,*a,**kw)
        active[0]=True
        try:res=original(self,*a,**kw)
        finally:active[0]=False
        r=res.single() if hasattr(res,"single") else res
        global repeats
        repeats=1+repeats if route==last[0] else 0
        last[0]=route
        for name,e in r.estimates.items():
            key=f"{route}#{repeats}|{name}"
            out[key]=[bits(e.psi),bits(e.plugin_std_error),list(map(bits,e.ci)) if e.supplies_inference else None,e.inference,e.support.label,e.support.row]
        return res
    cls.fit=fit
for cls in [RieszLTMLE, SurvivalCTMLE, SurvivalDRTMLE, AdaptiveIPTW,TMLE,SDR,IPSI,LTMLE,SequentialGComputation,SequentialIPW]:
    watch(cls)
for eng in [LTMLE,SDR,IPSI]:
    for varying in [False,True]:
        d=ns["panel"]()
        if eng is IPSI:d.loc[d.A==1,"Y"]=5.
        if varying:d.loc[d.index[(d.A==1)&(d.W==1)][0],"Y"]=4.
        route=f"{eng.__name__}/{varying}"
        ns["fit"](d,eng,folds=5)
for method in ['ipw','gcomp','iterated','hazard']:
    route=f"survival/{method}"
    ns["test_early_visit"](method)
for case in ns["cost"]+ns["events"]+ns["smooth"]:
    for i in ([0] if case in ns["smooth"] else [0,1]):
        route=f"model/{case}/{i}"
        ns["check_case"](case,i)
for form in (None,"targeted","one_step"):
    for stochastic in [False,True]:
        route=f"point/{form}/{stochastic}"
        ns["test_point"](form,stochastic)
for route in ["riesz","separable","real_projection_band","unpooled_slope","repeated","fold_separation","weighted_policy","whole_node"]:
    ns["test_"+route]()
for option in (True,False):
    for kind in ["natural_visit","stacked","bootstrap","cluster_refits","design_refits","static_survival"]:
        route=f"{kind}/{option}"
        if kind in ("static_survival","design_refits"):
            with pytest.MonkeyPatch.context() as mp:
                ns["test_"+kind](option,mp)
        else:ns["test_"+kind](option)
    for method in ["iterated_mean","hazard"]:
        route=f"causes/{method}/{option}"
        ns["test_causes"](method,option)
    for j in range(6):
        route=f"policy/{j}/{option}"
        ns["test_course"](j,option)
for cal in [True,False]:
    route=f"retarget/{cal}"
    ns["test_retarget"](cal)
for kind in ["targeted","one_step"]:
    route=f"missing/{kind}"
    ns["test_missing_point"](kind)
for route in ["early_empty","learned"]:
    ns["test_"+route]()
for cls in (LTMLE,SDR,IPSI):
    for indicator in (True,False):
        route=f"projection/{cls.__name__}/{indicator}"
        ns["test_projection"](cls,indicator)
dest=here/(root.name+".json")
dest.write_text(json.dumps(out,indent=1,sort_keys=True)+"\n",newline="\n")
print("estimates",len(out))
if root.name=="tmle":
    old=json.loads((here/"base.json").read_text())
    assert out.keys()==old.keys()
    diff=[]
    retained=lost=labels=0
    for key,(psi,se,ci,status,label,row) in out.items():
        a,b,c,s,l,r=old[key]
        if (l,r)!=(label,row): print("support",key,l,r,label,row)
        if psi!=a or ci is not None and (se!=b or ci!=c or (l,r)!=(label,row)): diff.append(key)
        if ci is None and se!=b:print("withheld diagnostic changed",key)
        if ci is not None:retained+=1
        if c is not None and ci is None:
            print("withheld",key,status)
            lost+=1
        elif status!=s:
            labels+=1
            print("label",key,s,status)
    print("retained",retained,"lost",lost,"label",labels,"numerical differences",diff)
    assert not diff

