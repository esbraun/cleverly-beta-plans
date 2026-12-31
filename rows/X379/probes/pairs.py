from retry import *
import pandas as pd
import csv, importlib, os, time
from pathlib import Path
from collections import Counter
def funcs():
    return M.fit,M.predict,st.FoldCoefficients.__dict__['from_entries'],st.FoldStackProblem._arm_state,st.stack_from_fit
orig=funcs()
install()
trial=funcs()
def choose(group):
    M.fit,M.predict,st.FoldCoefficients.from_entries,st.FoldStackProblem._arm_state,st.stack_from_fit=group
    ctmle.stack_from_fit=st.stack_from_fit
def freeze(x):
    if isinstance(x,(float,np.floating)): return float(x).hex()
    if isinstance(x,np.ndarray): return (x.dtype.str,x.shape,x.tobytes())
    if isinstance(x,dict): return {k:freeze(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)): return list(map(freeze,x))
    return x
def paired(fn,key):
    values=[]
    for group in (orig,trial):
        choose(group)
        for module in (a,b,getattr(a,"quad",None),getattr(a,"mq",None)):
            if module:
                for fn0 in vars(module).values():
                    if hasattr(fn0,"cache_clear"): fn0.cache_clear()
        rescues.clear()
        vals=[]
        def observe(z,y,w,**kw):
            b,d=solver(z,y,w,**kw)
            vals.append((kw['label'],b.tobytes(),d))
            return b,d
        solver=p.logistic_newton
        p.logistic_newton=observe
        try:
            rows=fn(key)
        finally: p.logistic_newton=solver
        values.append(freeze(rows))
        if group is orig: first=vals
        else: assert not rescues and first==vals,(key,len(first),len(vals),rescues)
    assert values[0]==values[1],key
    return rows,Counter(a[0] for a in first)
for suffix in ('','_crossfit','_extensions'):
    name='ctmle_oat_per_arm_parametric'+suffix
    a=importlib.import_module('tests.studies.canonical_'+name)
    b=importlib.import_module('tests.studies.'+name+'_properties')
    r=a.STUDY
    print(r.slug,flush=True)
    def cells(f):
        with (r.artifacts/(f+'.csv')).open(encoding='utf8') as h: return list(csv.DictReader(h))
    prim={(v['scenario'],v['estimand']) for v in cells('summary')}
    prop={v['cell'] for v in cells('properties')}
    derived=[]
    for main,names in [(True,sorted({i for i,j in prim})),(False,list(a.GROUPS))]:
        for name in names:
            t=time.process_time()
            cnt=Counter()
            covered=set()
            N=int(os.getenv('REPS','1'))
            for rep in range(N):
                if main:
                    key=(name,rep,r.n_of(name))
                    rows,c=paired(lambda k:a._replicate(k,a._draw(k)),key)
                    for v in rows: prim.discard((name,v['estimand']))
                else:
                    g=a.GROUPS[name]
                    key=(name,rep,g.replicates)
                    rows,c=paired(lambda k:b._replication(k,b._draw(k)),key)
                    covered.update(v['cell'] for v in rows)
                    prop-=covered
                    derived.extend(rows)
                cnt+=c
            print(name, r.n_of(name) if main else g.n, N,len(rows),dict(cnt),round(time.process_time()-t,4),'equal',flush=True)
    t=time.process_time()
    rows,c=paired(lambda k:b._controls(pd.DataFrame(derived)).to_dict('records'),('controls',))
    prop-={v['cell'] for v in rows}
    print('controls',len(rows),dict(c),round(time.process_time()-t,4),'equal',flush=True)
    print('remaining',sorted(prim),sorted(prop),flush=True)


