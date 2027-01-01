"""Fresh screens. Load four.py from X399 rev 4 and replay from X399 probes."""
import inspect
import sys
import time
import warnings
from unittest.mock import patch

import four
import numpy as np
import pandas as pd

c = four.r.c
for j, name in enumerate(['rare', 'plain', 'edge']):
    law = dict(c.L['few' if j == 2 else 'pm_p2'])
    if j == 1:
        law.update(g=[.3]*2, q=np.outer([.1,.2],[.7,1.3]))
    if j != 2:
        law.update(grid=[-1.,1.,2.])
    c.L[name], c.SEED[name] = law, 173+j

for j, name in enumerate(['negative','wrong','three','weighted']):
    law = dict(c.L['multi'])
    if name == 'negative':
        law.update(t=-2, q=1-np.asarray(law['q']))
    if name == 'three':
        for key in ['q','pi']:
            law[key] = law[key]+[law[key][1]]
    c.L[name], c.SEED[name] = law, 230+j

# Reuse only generation and fit, with private keys and explicit fit warnings.
s = inspect.getsource(c.one).split("            T =")[0]
s = s.replace("[399, 77001, SEED[name], i]", "[42581739, 131, SEED[name], i, 7]")
s = s.replace("random_state=i", "random_state=187311000+i")
s = s.replace('warnings.simplefilter("ignore")','warnings.simplefilter("always")')
s = s.replace("catch_warnings():","catch_warnings(record=True) as log:")
s = s.replace("    r = rng.binomial", """    if name=="three":
        a = a*(1+rng.binomial(1,.5,n))
    r = rng.binomial""")
s = s.replace("    out = []", """    if name=="wrong":
        o=lr()
    if name=="weighted":
        d["wt"]=rng.choice([0.,.5,1.,2.],n)
    out = []""")
s = s.replace("covariates=cov)", 'covariates=cov, weights="wt" if name=="weighted" else None)')
s += """            return f, m, ev, w, {item.category.__name__ for item in log}
        except Exception:
            raise"""
exec(s, vars(c))
fit = c.one
s = s.replace('rng.choice(len(l["pw"]), n, p=l["pw"])','rng.binomial(1,l["pw"][1],n)')
s = s.replace('rng.binomial(1, np.array(l["g"])[w])','rng.binomial(1,l["g"][0],n)')
s = s.replace('("par", "paf")','("ey0","ey_obs","paf","par")')
exec(s, vars(c))
study_fit = c.one


def variant(mode, w=None):
    src = inspect.getsource(four.new)
    src = src.replace('    assert total+1e-10>=x._contrast.exact','')
    assert 'H._reach(*args)/W,' in src
    src = src.replace('H._reach(*args)/W,','')
    if mode == 'cap':
        src = src.replace('            def parts','''            S=q*np.cumsum((h*k)[at])[end]
            best=max(best,np.minimum(S,np.cumsum(h[at])[end]).max()/W)
            def parts''')
    if mode == 'oracle':
        src = src.replace('            best=max(best,H._reach(*args,exact=(h[use],P[use],t))/W)','')
        src = src.replace('            def parts','''            for i0 in range(len(end)):
                cut=at[:end[i0]+1]
                if j==1 and seen[i0]==0 and np.array_equal(np.sort(cut),np.flatnonzero(strata==1)):
                    assert np.isfinite(y[idx[:end[i0]+1]]).sum()==2
                    q[i0]=.22
                    print("oracle cut",len(cut))
            sign=np.where(seen==1,-t,t)
            E=q*np.cumsum((h*P)[at])[end]+expit(logit(q)+sign)*np.cumsum((h*(1-P))[at])[end]
            best=max(best,E.max()/W)
            def parts''')
    ns = dict(vars(four), strata=w)
    exec(src, ns)
    return ns['new']


def trial(name, i, rules):
    make = study_fit if name in ('rare','plain','edge') else fit
    f,m,ev,w,log = make((name,i))
    law = c.L[name]
    if rules is None:
        print(m,ev,f['par'].support.label,sorted(log))
        with warnings.catch_warnings(record=True) as seen:
            warnings.simplefilter("always")
            print(c.missingness_tilt(f,[2.]).to_frame().to_string())
            print(sorted({v.category.__name__ for v in seen}))
        print(four.trial(f,[2.]).to_string())
        rules = [('oracle',variant('oracle',w)),('finite',variant('finite'))]
    rows = []
    def capture(e,a,n,B,O,**kw):
        x = four.r.attr(e,a,n,B,O,**kw)
        k,t = e.name[:3],n.tilt[0]
        truth = c.means(dict(law,t=t))[k]
        row = dict(i=i,m=m,ev=ev,key=k,t=t,truth=truth,psi=e.psi)
        for label,fn in [('s',None),('r',four.new),*rules]:
            v = x if fn is None else fn(e,a,n,B,O,**kw)
            lev = f[e.name].leverage
            lo,hi = (four.apply_leverage(v,lev) if lev is not None else v).ci
            row.update({label:hi-lo,label+'hit':lo<=truth<=hi,label+'lo':lo})
        rows.append(row)
        return x
    keys = [k for k in f.estimates if k.startswith(('par','paf'))]
    grid = law.get('grid',[float(law['t'])])
    with warnings.catch_warnings(), patch.object(four.r.results,'attributable',capture):
        warnings.simplefilter("ignore")
        tab = c.missingness_tilt(f,grid,estimands=keys).to_frame()
    assert len(rows)==2*len(grid)
    for row in rows:
        a = tab[(tab.estimand.str[:3]==row['key']) & (tab.gamma==row['t'])].iloc[0]
        row['hide'] = a.interval_status=='few_responders'
        assert row['hide'] or abs(a.ci_upper-a.ci_lower-row['s'])<1e-8
    return rows


if __name__ == '__main__':
    start = time.process_time()
    rules = [(k,variant(k)) for k in ('finite','cap')]
    for arg in sys.argv[1:]:
        if arg == 'repro':
            print(pd.DataFrame(trial('few',0,None)).to_string(),flush=True)
            continue
        name,N = arg.split(':')
        data = []
        for i in range(int(N)):
            data.extend(trial(name,i,rules))
        d = pd.DataFrame(data)
        d.to_csv(name+'.csv',index=False)
        for (k,t),x in d.groupby(['key','t']):
            print(name,k,t,len(x),x.hide.sum(),x.rhit.sum(),round(x.r.median(),5),end=' ')
            for key in ('finite','cap'):
                lost = x[x.rhit & ~x[key+'hit']]
                assert (x[key]<=x.r+1e-9).all()
                print(key,(x[key]<x.r-1e-9).sum(),round(x[key].median(),5),
                      round((x[key]-x.r).mean(),6),len(lost),lost.i.tolist()[:6],end=' ')
            print(round(time.process_time()-start,2),flush=True)
