"""silent2's inputs under the rule of rev 2, its flags against rev 1 on the silent laws, and coverage with a continuous blip feature."""
import warnings; warnings.simplefilter('ignore')
import sys, numpy as np, pandas as pd, multiprocessing as mp, proto2 as P, laws, silent2 as s2
from one_value import one_value
from cleverly.longitudinal import structural as S
s2.exact=one_value
def cover(r):
    warnings.simplefilter('ignore'); rng=np.random.default_rng([77,r]); f,tr=laws.draw(rng,K=12,rare=1,kind='bin',base=.05,scale=.2)
    try: res=s2.fit(f,{1:[],2:['A1','L2']},'bin')
    except Exception: return None
    F,d=s2.drop(res); e=res['blip[A2:1:A1]']; thin=(f.A1==1)&(f.A2==1)
    return d['A2:1:A1'] if 'A2:1:A1' in d else d['blip[A2:1:A1]'], e.ci[0]<=tr['modifier']<=e.ci[1], f.Y[thin].nunique()==1
def same(r):
    warnings.simplefilter('ignore'); rng=np.random.default_rng(r); f,_=laws.draw(rng,K=12,rare=r%2,kind='bin',base=.05,scale=.2)
    try: laws.fit(f,'bin',r)
    except Exception: return []
    st,sol,data=P.CAP['stage'],P.CAP['sol'],P.CAP['data']; out=[]
    for nd in P.CAP['nodes']:
        D=np.hstack([S._phi(data,nd),st.z[nd.time-1]]); a=P.silent_flags(D,sol.weights,st.y); out.append((a.any(),np.array_equal(a,one_value(D,sol.weights,st.y))))
    return out
if __name__=='__main__':
    s2.LF; t=s2.t
    s2.case('zero-inflated, 12 rows 0, continuous feature',s2.put(s2.zi,0),s2.LF,'gau')
    s2.case('binary, separated by L2, not constant',s2.put(s2.b,(s2.L2[t]>0)*1.),s2.LF,'bin')
    s2.case('counts 0 to 2, 12 rows 0, additive features',s2.put(s2.cnt,0),['A1','L2'],'gau')
    s2.case('binary, one event in 12, continuous feature',s2.put(s2.b,np.r_[1.,np.zeros(11)]),s2.LF,'bin')
    s2.case('binary, one event in 12, additive features',s2.put(s2.b,np.r_[1.,np.zeros(11)]),['A1','L2'],'bin')
    y=s2.b.copy(); k=s2.A1==1; y[k]=s2.A2[k]; s2.case('Y = A2 wherever A1 = 1',y,['A1'],'bin')
    s2.case('continuous outcome',np.random.default_rng(1).normal(size=2000)+s2.A2,s2.LF,'gau')
    with mp.Pool(4) as p:
        q=sum(p.map(same,range(60)),[]); print('silent laws: designs',len(q),'with a flag',sum(a for a,_ in q),'same flags as rev 1',sum(b for _,b in q),flush=True)
        o=[x for x in p.map(cover,range(700)) if x]
    d=np.array([x[0] for x in o]); c=np.array([x[1] for x in o]); s=np.array([x[2] for x in o]); h=d>.01
    print(f'additive continuous feature, 12 rows, low risk: returned {len(o)}, constant cell {s.sum()}, withheld {h.sum()}, both {(h&s).sum()}; today covers all {c.mean():.3f}, withheld {c[h].mean():.3f}, shown {c[~h].mean():.3f}')
