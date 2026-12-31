"""Run the plan's three probe lists once per checkout. Observe only the new helper."""
from pathlib import Path
import sys, types, json
import cleverly
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/"probes"))
tree=Path.cwd().name
assert Path(cleverly.__file__).is_relative_to(Path.cwd())
results=[]
def observe(B,X,e,w,D):
    J=actual(B,X,e,w,D)
    ref=ns["blend"](B,X,e,w,D)
    np.testing.assert_allclose(J,ref,rtol=1e-9,atol=1e-12)
    return J
def record(label,proj,a):
    results.append((label,proj,[(float(x.psi).hex(),x.support.label,x.inference,
        [float(y).hex() for y in (*x.ci,x.std_error)] if x.supplies_inference else []) for x in a],list(ns["history"])))
src=(root/"probes/routes.py").read_text()
src=src[:src.index("def gate")]+src[src.index("def blend"):src.index("def project")]+src[src.index("def studyfit"):]
src=src.replace("for enabled in (False,True):","for enabled in (True,):").replace("a=rows(z,proj)","a=rows(z,proj);record(label,proj,a)").replace("prefix=(label","both*=2;prefix=(label").replace("z2.effect_curve","z.effect_curve({'S':[-.1,.1]},n_replicates=200,random_state=392);z2.effect_curve")
module=sys.modules["routes"]=types.ModuleType("routes")
ns=module.__dict__
ns.update(record=record)
import numpy as np
import cleverly.inference.influence as inf
if tree=="tmle":
    actual=inf._ratio_jacobian
    inf._ratio_jacobian=observe
head,tail=src.split('if __name__=="__main__":')
exec(head,ns)
exec("if True:"+tail,ns)
for name in ("limits","readers"):
    code=(root/("probes/"+name+".py")).read_text().replace("in (False,True):","in (True,):").replace("in [False,True]:","in [True,]:")
    code=code.replace("print(test.enabled,label","record(label,True,list(estimates.values()));print(test.enabled,label").replace("print(\"event\",","record('event',proj,rows(z,proj));print(\"event\",")
    exec(code,{"__name__":name,"record":record})
path=root/"evidence/build"
(path/(tree+".json")).write_text(json.dumps(results)+"\n",newline="\n")
if tree=="tmle":
    other=json.loads((path/"base.json").read_text())
    points=outside=0
    for (key,p,a,h),(label,proj,d,_) in zip(results,other,strict=True):
        assert (key,p)==(label,proj)
        for x,y in zip(a,d,strict=True):
            assert list(x[:2])==y[:2],(key,x,y)
            points+=1
            if not h:
                assert list(x)==y
                outside+=bool(x[-1])
    print("identical points and labels",points,"unchanged excluded intervals",outside)
