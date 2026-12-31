from base import *
for f in (.99,1,1.01):
    w=[1,1,1+3e-9*f]
    x=np.array([[1,-1],[1,0],[1,1.]])
    l=np.linalg.solve(x.T@(x*np.array(w)[:,None]),x.T)[1]
    print('loading',abs(l[1])/max(abs(l)),both(x,w))
for scale in [0.,1e-170,1e-150]:
    try:print('small',scale,new._basis_rows(np.eye(2)*scale))
    except np.linalg.LinAlgError: print('refused',scale)
for a in [np.ones((3,2)),np.ones((3,2),int),np.eye(2,dtype=int)]:
    try:print('direct',new._basis_rows(a))
    except Exception as e:print(type(e).__name__)
    print('wrapped',both(a))
rng=np.random.default_rng(42)
worst=0
for k in (3,4,5,6,8):
 for j in range(500):
    a=rng.normal(size=(k,k))
    a[:,-1]=a[:,0]+10.**(-rng.integers(6,16))*a[:,-1]
    a/=abs(a).max(0)
    c=np.linalg.cond(a)
    r=np.linalg.cond(np.linalg.qr(a,mode='r'))
    if np.isfinite(c) and np.isfinite(r):
        worst=max(worst,abs(c/r-1))
        if (c>=1/(100*np.finfo(float).eps))!=(r>=1/(100*np.finfo(float).eps)):
            print('cross',k,j,c,r,piv(a),both(a));quit()
print('worst',worst)
