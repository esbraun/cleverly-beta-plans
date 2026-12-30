from pathlib import Path
import sys,importlib.util,json
root=Path("scratch/base")
class Old:
    def find_spec(self,name,*args):
        f=root/(name+'.py')
        if f.exists(): return importlib.util.spec_from_file_location(name,f)
if 'old' in sys.argv: sys.meta_path.insert(0,Old())
from tests.unit.test_boundary_node_variance import _fit,_frame
from tests.unit.test_boundary_node_mass import _routed,LATE,_two_causes,_path_policy,_few_treated
from cleverly.estimators.serialize import dumps,loads
if 'old' in sys.argv:
    Path("scratch/blob").write_bytes(dumps(_routed('plain')))
else:
    y=loads(Path("scratch/blob").read_bytes())
    try: y.contrast(lambda p:p[0],[LATE])
    except AttributeError as e: print(e)
    b=y[LATE].node.loadings
    object.__setattr__(b,'decision',b.loadings)
    print(y.contrast(lambda p:p[0],[LATE]).inference)
res={}
for key,get in [('plain',lambda:_fit(_frame())),('haz',lambda:_fit(_frame(),hazard=True)),('id',lambda:_fit(_frame(quiet={1:(2,3)},cluster_size=10,weighted=True),hazard=True,n_folds=2)),('repeat',lambda:_fit(_frame(quiet={1:(2,3)}),hazard=True,n_folds=2,repeats=2)),('few',_few_treated),('policy',_path_policy),('full',lambda:_two_causes(True)),('none',lambda:_two_causes(False))]:
    r=get()
    res[key]=[[a.psi,a.variance,a.inference,a.reference_df,a.support.label,list(a.ci) if a.supplies_inference else []] for a in r.estimates.values()]
if 'old' in sys.argv: Path("scratch/old.json").write_text(json.dumps(res))
else:
    old=json.loads(Path("scratch/old.json").read_text())
    for k,v in res.items():
        print(k,len(v),v==old[k],sum(a[1]<b[1] for a,b in zip(v,old[k])),sum(a[2:5]!=b[2:5] for a,b in zip(v,old[k])))
