import sys; import wide as w, check as ck, cleverly as c, numpy as np, warnings
from unittest.mock import patch
warnings.simplefilter('ignore')
def go(route,ch,side):
    owner=ck.seams.get(route,c.CausalStudy); attr='__init__' if owner is c.CausalStudy else 'fit'
    o=getattr(owner,attr); B={}
    def f(*a,**k):
        i=int(owner is not c); d=a[i].copy(); B['bin']=set(d.Y.dropna().unique())<={0,1}
        if side and ch=='Y': d.Y=7+4*d.Y
        if side and ch=='N': d.A=d.A.map({0:'a',1:'b',0.:'a',1.:'b'})
        return o(*a[:i],d,*a[i+1:],**k)
    with patch.object(owner,attr,f):
        from tests.unit import _capability_sweep_support as s,_riesz_kinds as r
        return getattr(r if route.startswith(('analytic','direct')) else s,'fit_'+route)(),B['bin']
for r in sys.argv[1].split(','):
  for ch in 'YN':
    try:
        a,b=go(r,ch,0)
        if ch=='Y' and b: print(r,ch,'binary outcome'); continue
        z,_=go(r,ch,1)
    except Exception as e: print(r,ch,type(e).__name__,str(e)[:140]); continue
    u,v=list(ck.read(a).items()),list(ck.read(z).items()); G=[]
    for (k,x),(j,y) in zip(u,v):
        m,n=w.vec(x),w.vec(y); sc=m[1] if m[1]>0 else 1
        t=4. if ch=='Y' else 1.
        if ch=='Y' and k.startswith('ey'): n=n-np.array([7,0,7,7])
        G.append('%s>%s %.1g'%(k,j,np.nanmax(abs(m-n/t))/sc))
    print(r,ch,G[:6],[x.inference for _,x in u]==[x.inference for _,x in v],flush=True)
