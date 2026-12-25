"""candidate rule: a row is silent when the least-squares fit of Y on [phi, coding x phi] passes through it exactly"""
import re, numpy as np, proto2 as P
from cleverly.longitudinal import structural as S
from cleverly.inference import _projection_leverage as L
def exact(design,w,y):
    k=w>0; s=np.sqrt(np.average(design[k]**2,axis=0,weights=w[k])); d=design/np.where(s>0,s,1); q=np.sqrt(w)
    b=np.linalg.lstsq(q[:,None]*d,q*y,rcond=None)[0]; e=np.abs(y-d@b); z=k&(e<1e-8*np.ptp(y[k]))
    N=L._null_space(d[k&~z]); return z&(np.linalg.norm(d@N,axis=1)>1e-6*np.linalg.norm(d,axis=1)) if N.shape[1] else np.zeros(len(y),bool)
if __name__=='__main__':
    src=open('silent.py').read().replace("    for k in names: print('   %-28s est","    st_,data=P.CAP['stage'],P.CAP['data']\n    for nd in P.CAP['nodes']:\n        D=np.hstack([S._phi(data,nd),st_.z[nd.time-1]]); a=P.silent_flags(D,sol.weights,st_.y); b=exact(D,sol.weights,st_.y); print('   node',nd.time,'flagged by the plan rule',a.sum(),'by the exact-fit rule',b.sum(),'thin rows among them',(b&rows).sum())\n    for k in []: print('   %-28s est").replace('import numpy as np, pandas as pd','from cleverly.longitudinal import structural as S\nfrom alt import exact\nimport numpy as np, pandas as pd')
    exec(compile(src,'s','exec'))
    import laws,warnings; warnings.simplefilter('ignore'); same=0; tot=0; hit=0
    for r in range(60):
        rng=np.random.default_rng(r); f,_=laws.draw(rng,K=12,rare=r%2,kind='bin',base=.05,scale=.2)
        try: laws.fit(f,'bin',r)
        except Exception: continue
        st,data,sol=P.CAP['stage'],P.CAP['data'],P.CAP['sol']
        for nd in P.CAP['nodes']:
            D=np.hstack([S._phi(data,nd),st.z[nd.time-1]]); a=P.silent_flags(D,sol.weights,st.y); b=exact(D,sol.weights,st.y); tot+=1; same+=np.array_equal(a,b); hit+=a.any()
    print('silent laws: designs',tot,'with a flag',hit,'same flags under both rules',same)
