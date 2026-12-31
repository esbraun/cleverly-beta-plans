from base import *
eps=100*np.finfo(float).eps
def cond(a):
    c=np.linalg.cond(a)
    r=np.linalg.cond(np.linalg.qr(a,mode='r'))
    return c,r,max(1e-9,eps*c)
for x in [np.empty((0,2)),[[1,1]],[[1]],np.empty((2,0)),np.empty((0,0)),[[1,1]]*3,[[1,0],[1,1]]*2,[[1,0],[1,0]],[[1,1,1],[1,1,0]]]:
    print(np.shape(x),both(x))
for key in ('w','m'):
    for z in (0,1e-25):
        print(key,z,both([[1,0],[1,1]],**{key:[1,z]}))
for f in (.99,1,1.01):
    d=f*1e-9
    for x in ([[1,0],[0,1],[1,d]],[[1,d],[0,1]],[[1,0],[0,1],[d,1],[1,-d]]):
        print(f,both(x))
    print('slope',both([[1,0],[1,1],[1,2]],s=[1,(f-1)*1e-8,1]))
    for threshold in (1e-9,1):
        a=np.array([[1.,1],[1,1-4*eps/(threshold*f)]])
        print('cond',cond(a),both(a))
for j in range(6,16):
    delta=10.**-j
    a=np.array([[1.,1],[1,1-delta]])
    c,r,tol=cond(a)
    d=.75*tol
    h=np.sqrt(max(0,1-d*d))
    x=np.array([[1,0,0,0],[h,d,0,0],[h,-d,0,0],[0,1,0,0],[0,0,1,1],[0,0,1,1-delta]])
    b=both(x)
    print(j,cond(x),piv(x),[i[0] for i in b],[i[2] for i in b],b[0]==b[1])
rng=np.random.default_rng(33)
stats=np.zeros(6,int)
worst=0
for j in range(6,16):
 for i in range(100):
    a=rng.integers(-2,3,(9,4)).astype(float)
    a[:,0]=1
    if i%2:a[:,1:3]=(a[:,1:3]>0)
    a[:,3]=a[:,1]+a[:,3]*10.**-j
    if not abs(a).max(0).all():continue
    a*=([1e-80,1e80,1e-40,1] if i%3 else 1)
    w=np.ones(9)
    if i%4==0:w[0]=0
    x=a[w>0]
    if not abs(x).max(0).all():continue
    x/=abs(x).max(0)
    c,r,t=cond(x)
    if np.isfinite(c):worst=max(worst,abs(r/c-1))
    b,k=both(a,w)
    try: p,q=piv(x)
    except np.linalg.LinAlgError:continue
    stats+=[1,p!=q,b[0]!=k[0],b[1]!=k[1],b[2]!=k[2],b!=k]
print(stats,worst)
