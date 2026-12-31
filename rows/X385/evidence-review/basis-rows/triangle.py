from base import *
from decimal import Decimal,getcontext
getcontext().prec=70
limit=1/(100*np.finfo(float).eps)
def oracle(a):
    b=np.array([[Decimal(float(x)) for x in row] for row in a])
    aug=np.c_[b,np.eye(len(a),dtype=int)]
    for i in range(len(a)):
        aug[i]=aug[i]/aug[i,i]
        for j in range(len(a)):
            if i!=j:aug[j]=aug[j]-aug[i]*aug[j,i]
    def norm(x):
        v=np.arange(1,len(a)+1,dtype=object)
        for _ in range(150):
            v=x.T@(x@v)
            v=v/max(abs(v))
        return (sum((x@v)**2)/sum(v**2)).sqrt()
    return float(norm(b)*norm(aug[:,len(a):]))
rng=np.random.default_rng(54)
for j in range(1000):
    x=rng.normal(size=(4,4))
    d=1e-10
    for _ in range(6):
        a=x.copy()
        a[:,3]=x[:,0]+d*x[:,3]
        a/=abs(a).max(0)
        c=np.linalg.cond(a)
        r=np.linalg.cond(np.linalg.qr(a,mode='r'))
        if (c>=limit)!=(r>=limit) and piv(a)[0]==piv(a)[1]:
            print(j,d,c,r,limit,oracle(a),piv(a),both(a))
            quit()
        d*=c/limit
