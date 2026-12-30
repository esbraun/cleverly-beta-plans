"""Run time of the exact support calculation beside the fit."""
from h import *; import time
for n,p in ((1000,4),(5000,4),(20000,4),(20000,8)):
    g=np.random.default_rng(1); a,v=g.integers(2,size=(2,n)); w=g.random(n); z=g.uniform(-1,1,n)
    df=pd.DataFrame(dict(A=a,V=v,W=w,Z=z,Y=g.gamma(2,2.5,n)))
    def design(l,t,h):
        Z=np.asarray(h["Z"]);V=np.asarray(h["V"],float);I=np.ones_like(Z);k=1.*(l=="r")
        x=np.c_[I,k*I,Z,k*Z]
        return x if p==4 else np.c_[x,x*V[:,None]]
    t=time.time(); fit(df,design,tuple("abcdefgh"[:p]),plans={"r":rule,"n":(0,)}); t1=time.time()
    projection(C["d"],C["m"]); t2=time.time(); fparts(C["d"],C["m"]); t3=time.time()
    print(n,p,"fit",round(t1-t,2),"exact",round(t2-t1,2),"float",round(t3-t2,3),flush=True)
