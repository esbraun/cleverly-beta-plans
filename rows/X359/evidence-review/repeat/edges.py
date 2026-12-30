from form import *
import itertools
rng=np.random.default_rng(359)
print('tie',near([.25,.75],np.array([.5])),near([.4],np.array([.01,.99])))
p=np.array([.2,.3,.4,.5,.6,.7,.8]);n=len(p)
g=np.c_[1-p,p];x=np.ones((n,1));w=np.ones(n)
tot=mass=post=0.
for conf in itertools.product([0,1],repeat=n):
    a=np.array(conf);pr=np.prod(g[np.arange(n),a])
    if a.min()==a.max():continue
    y=.5+a*(p-.5)
    *_,c,q=fit(x,a,y,g,.5+0*g,w,solve=False)
    tot+=pr*c.mean();mass+=pr
    post+=pr*fit(x,a,y,g,.5+0*g,w)[4].mean()
print('own linear unconditional empty=0',tot,mass,post)
n=1500;clusters=np.arange(n)//5; v=rng.normal(size=n)
x=np.c_[np.ones(n),v];w=rng.uniform(.5,2,n);w[0]=0
p=rng.uniform(.15,.55,n);p[:4]=[.301,.01,.79,.3];g=np.c_[.8-p,p,np.full(n,.2)]
a=(rng.random((n,1))>g.cumsum(1)).sum(1);a[0]=1
y=rng.binomial(1,expit(v+.2*a));q=np.full_like(g,.5)
B=[];V=[]
for i in range(3):
    fold=rng.permutation(300)[clusters]%5
    b,r,d,u,c,Q=fit(x,a,y,g,q,w,fold)
    M=x.T@(w[:,None]*x)/w.sum()
    aug=Q[:,1]-Q[:,0]+((a==1)/p-(a==0)/g[:,0])*(y-Q[np.arange(n),a])
    point=np.linalg.solve(M,(w[:,None]*(x*aug[:,None]-c)).sum(0)/w.sum())
    sums=u.reshape(-1,5,2).sum(1)
    B.append(r);V.append((sums**2).sum(0)/n**2)
    print('aug,mean,cluster',max(abs(point-r)),max(abs(u.mean(0))),max(abs(sums.sum(0)/n)))
    if i==0:
        keep=w>0
        print('zero row',max(abs(fit(x[keep],a[keep],y[keep],g[keep],q[keep],w[keep],fold[keep])[1]-r)))
        yy=y.copy();yy[1]=1-yy[1]
        R=fit(x,a,yy,g,q,w,fold)
        print('changed heldout C',np.max(abs(R[4][fold==fold[1]]-c[fold==fold[1]])))
        cf=fit(x,a,yy,g,q,w,fold,solve=False)
        fixed=fit(x,a,y,g,q,w,fold,solve=False)
        def honest(response):
            tr=fold!=fold[1]
            Q0=fit(x[tr],a[tr],response[tr],g[tr],q[tr],w[tr])[-1]
            q1=q.copy();q1[tr]=Q0
            return fit(x,a,response,g,q1,w,fold,solve=False)[4][~tr]
        print('train only',np.max(abs(honest(y)-honest(yy))))
        print('frozen',np.max(abs(cf[4][fold==fold[1]]-fixed[4][fold==fold[1]])))
med=np.median(B,0)
print('median',med,np.sqrt(np.median(V+(B-med)**2,0)))
