from pathlib import Path
import json,sys,warnings,re,inspect
from importlib import import_module
from collections import defaultdict
import numpy as np,pandas as pd
from tests.studies.evidence import replication as rp
from tests.studies.evidence.registry import registered
warnings.filterwarnings("ignore")
D=Path(__file__).parent
class Registry(dict):
    def __missing__(self,k):
        info=json.loads((D/'registry'/f'{k}.json').read_text())
        self[k]=import_module(next(iter(info['modules']))).STUDY
        return self[k]
R=Registry()
if __name__=='__main__' and 'register' in sys.argv:
    sys.argv.remove('register')
    R.update({r.artifacts.name:r for r in registered()})
class Stop(BaseException):pass
def take(keys,fit_one,*args,draw=None,**kw):
    calls.append((list(keys),fit_one,draw,kw))
    if phase=='P':raise Stop
    return []
def loops(k,p):
    global calls,phase
    calls=[];phase=p
    r=R[k]
    for m in list(sys.modules.values()):
        if getattr(m,'__name__','').startswith('tests.studies'):
            for name in ('fit_primary','fit_properties','fit_replicates'):
                if name in vars(m):setattr(m,name,take)
    try:
        if p=='P':r.runner().draw_and_fit(replicates=r.replicates,n=r.n,n_jobs=1)
        else:import_module(r.properties_module).generate_property_rows(n_jobs=1)
    except Stop:pass
    except Exception as e:
        if not calls: print(k,p,type(e).__name__,str(e)[:90],flush=True)
    return calls
def strings(x):
    return [x] if isinstance(x,str) else sum((strings(y) for y in x),[]) if isinstance(x,(tuple,list)) else []
def groups(keys):
    g=defaultdict(list)
    for key in keys:g[tuple(strings(key))].append(key)
    return g
def frame(obj):
    if isinstance(obj,pd.DataFrame):return obj
    if isinstance(obj,(list,tuple,dict)):
        for x in (obj.values() if isinstance(obj,dict) else obj):
            f=frame(x)
            if f is not None:return f
if __name__=='__main__':
    for k,r in R.items():
        modules=[import_module(x) for x in (r.runner_module,r.properties_module) if x]
        flags={m.__name__:sorted(set(re.findall(r'(?i)\b(?:att|atc|gaussian|continuous|adaptiveiptw|assess_score|targeting_curve|mediation|cde)\b',inspect.getsource(m)))) for m in modules}
        rec=dict(slug=r.slug,modules=flags,policy=r.publication_policy,implementation=r.implementation,primary={s:[r.n_of(s),r.replicates_of(r.implementation,s)] for s in r.scenarios},files=[x.name for x in r.artifacts.glob('*parquet')])
        (D/'registry').mkdir(exist_ok=True)
        (D/'registry'/f'{k}.json').write_text(json.dumps(rec,default=str,indent=1),newline='\n')
    print(len(R),'declarations')
    for k in sys.argv[1:]:
        for p in 'PG':
            path=D/f'{k}.{p}.json'
            if path.exists():continue
            rows=[]
            for i,(keys,fit,draw,kw) in enumerate(loops(k,p)):
                for tag,own in groups(keys).items():
                    key=own[0];desc=''
                    try:
                        f=frame(draw(key))
                        desc=' '.join(f.columns)
                        if 'Y' in f:desc+=' y'+str(f.Y.nunique())
                    except Exception as e:desc=repr(e)[:80]
                    rows.append([i,tag,len(own),str(key)[:150],desc,kw.get('cells_of',lambda x:[])(key)])
            path.write_text(json.dumps(rows,default=str),newline='\n')
            print(k,p,len(rows),sum(x[2] for x in rows),flush=True)
