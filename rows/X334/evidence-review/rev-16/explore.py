from grid import *
rng=np.random.default_rng(83841)
best=1
for j in range(3000):
 n=int(rng.choice([300,500,1000,2000]))
 g=rng.choice([.03,.05,.08,.1,.15,.2,.3,.5],2)
 if g.prod()*n<1.8:continue
 a,b=rng.choice([.1,.3,.5,.7,.9,1.],(2,2))
 if j%3==0:a[0]=b[0]
 if j%3==1:a[1]=b[1]
 if (a==b).all():continue
 q=10**rng.uniform(-3,-.05,4)
 q[3]=rng.choice([.1,.3,.5,.7,.9])
 x=run(n,g,a,b,q,1500,j)
 f,z,c=x;U=f<=1.3000000013
 if len(f)<1200 or U.sum()<150:continue
 p=(abs(z[U])<=c[U]).mean()
 if p<best:
    best=p;print(j,n,g,a,b,q,flush=True);report(x) 
