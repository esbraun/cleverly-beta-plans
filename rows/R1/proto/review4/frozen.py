# Review 4: the rate check's strict fall with the knots frozen at k = 0 (only the vanishing penalty moves).
src=open('/home/user/cleverly-beta-plans/rows/R1/proto/rev4/kink.py').read().split('CANDS=')[0]
import sys; sys.argv=sys.argv[:1]; exec(src)
f=lambda w1,w2: 1.6*np.maximum(0,w1-0.2)
setgrid(0.2,None); g1=ex(lg()); PA={1:g1,0:1-g1}; Q0={a:ex(lq(a)+f(W1,W2)) for a in (1,0)}
for lab,kk in (("declared",(0,1,2)),("frozen k=0",(0,0,0)),("frozen k=1",(1,1,1))):
    out=[]
    for m,k in zip((900,1800,3600),kk):
        D=popdense(k); out.append([np.sqrt(np.sum(pw*PA[a]*(ex(D@ridge_logit(D,Q0[a],pw*PA[a],1e-3/m))-Q0[a])**2)) for a in (1,0)])
    e=np.array(out); print(lab, " ".join(f"{x[0]:.8f}/{x[1]:.8f}" for x in out), "strict fall:", bool(np.all(e[:-1]>e[1:])), "last/first:", np.round(e[-1]/e[0],3))
