# Law DL-mtp (rev 2): bounded density ratio of a smooth bijection of [0,1] and of a capped shift;
# exact bound and relative L2(g) error of the projection onto the dense tensor sieve per k.
import numpy as np
exec(open('dense.py').read().split("x,wq=leggauss(64)")[0])
x,wq=leggauss(96); a,b=np.meshgrid(x,x,indexing='ij')
W1=np.tile(a.ravel(),2); A=np.tile((b.ravel()+1)/2,2); W3=np.repeat([0.,1.],a.size)
pw=np.tile(np.outer(wq,wq).ravel()/4,2)*0.5   # W1 density 1/2 on [-1,1], A uniform measure on [0,1]
th=1.2*np.tanh(0.9*W1+0.6*W3-0.3); g=lambda v: 1+th*(v-0.5)
w=pw*g(A)                                       # joint law of (W, A)
ainv=1.5-np.sqrt(2.25-2*A); h_smooth=g(ainv)/np.sqrt(2.25-2*A)/g(A)
h_shift=np.where(A>=0.2,g(A-0.2),0)/g(A)+(A>0.8)
u1=(W1+1)/2
def proj(q,y,w):
    c,*_=np.linalg.lstsq(q*np.sqrt(w)[:,None],y*np.sqrt(w),rcond=None); return q@c
for name,h in (("smooth d(a)=a+0.5a(1-a)",h_smooth),("Shift(0.2,cap=1.0)",h_shift)):
    print(f"{name}: sup alpha0={h.max():.3f}  E[alpha0]={np.sum(w*h):.4f}")
    for k in (0,1,3,5,8):
        B1=bs(A,k,False);B2=bs(u1,k,False); T=np.einsum('ni,nj->nij',B1,B2).reshape(len(A),-1)
        q=np.column_stack([T*(W3==0)[:,None],T*(W3==1)[:,None]])
        hb=proj(q,h,w); print(f"   k={k} p={q.shape[1]} rel err={np.sqrt(np.sum(w*(hb-h)**2)/np.sum(w*h**2)):.4f}")
