"""The amended rule of the review, on the plan's own failing inputs and on weighted unequal blocks (ATT with weights)."""
import numpy as np
from scipy.stats import norm
def shows(w,fold,V):
    """w: block masses on the draw (0 outside); fold: fold code of each row."""
    p=w>0; m=np.bincount(fold[p],minlength=V)
    if m.min()<2: return False
    q=w[p]/w[p].mean(); c=(q**2).mean()-1; a=(1/m).sum(); b=(1/m**2).sum()
    return 1-(2*q.max()-1-c)*b/a>=.8649*(1+c*a)
if __name__=='__main__':
    V=10
    for name,m in [('one row in each fold',[1]*10),('ATT counts 1 and 2',[1,2]*5),('seven each',[7]*10),('eight each',[8]*10),('one thin fold 3, others 100',[3]+[100]*9)]:
        f=np.repeat(np.arange(V),m); print(name,shows(np.ones(f.size),f,V))
    f=np.repeat(np.arange(10),1000)
    w=np.ones(10000); w[0]=1e-6; print('10,000 rows, one weight 1e-6:',shows(w,f,V))
    z=norm.ppf(.975)
    for n,p in [(500,.3),(1000,.2),(1000,.4),(2000,.2)]:
        r=np.random.default_rng([394,n,int(10*p)]); f=np.repeat(np.arange(10),n//10); S=[];C=[]
        for _ in range(4000):
            x=r.random(n)<.5; a=r.random(n)<p; w=np.where(x,3.,1.)*a; y=5+x+r.uniform(-1,1,n)
            k=np.bincount(f,w,10); t=np.bincount(f,w*y,10)/k; se=np.sqrt(np.bincount(f,(w*(y-t[f]))**2,10)/k**2).tolist()
            C.append(abs(t.mean()-5.75)<=z*np.linalg.norm(se)/10); S.append(shows(w,f,V))
        S,C=np.array(S),np.array(C); print(f'weights 1 or 3 on a random arm of {p}, n={n}: shown {S.mean():.3f}, cover all {C.mean():.3f}'+(f', shown {C[S].mean():.3f}' if S.sum()>100 else ''))
