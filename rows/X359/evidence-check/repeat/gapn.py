# finding 2: does the loss go away with n; which measure of the substitution separates the bad case
from form import *
import measure as m
rng=np.random.default_rng(5)
def sub(p,a):
    big=[];share=[];mean=[]
    for g,t in((1-p,a==0),(p,a==1)):
        d=abs(near(g[t],g)-g);big.append(d.max());share.append((d>.05).mean());mean.append((d>0).mean())
    return max(big),max(share),max(mean)
def one(n):
    p=rng.uniform(.45,.8,n);rare=rng.random(n)<.04;p[rare]=.05
    a=rng.binomial(1,p);y=.5+.6*(.6-p)+rng.uniform(-.1,.1,n);g=np.c_[1-p,p];x=np.c_[np.ones(n),rng.normal(size=n)]
    b,t,d,u,_,Q=fit(x,a,y,g,np.full_like(g,.5),np.ones(n));_,r,_,v,*_=fit(x,a,y,g,Q,np.ones(n),nearest=False,solve=False)
    return [not a[rare].any(),b[0],t[0],r[0],*np.array([d,u,v])[:,:,0].std(1)/np.sqrt(n),*sub(p,a)]
for n,R in((300,1500),(1000,1500),(2000,1000),(4000,700)):
    z=np.array([one(n) for _ in range(R)]);b=z[:,1:4];s=z[:,4:7];miss=z[:,0]>0
    print(n,'missing',miss.mean().round(3),'cover ordinary nearest raw',np.mean(abs(b)<1.96*s,0).round(3),'RMSE',np.sqrt((b*b).mean(0)).round(4))
    for l,k in(('missing',miss),('not',~miss)):
        if k.any():print('   ',l,'largest distance, share beyond .05, share replaced',np.median(z[k,7:],0).round(3),'5-95% of largest',np.quantile(z[k,7],[.05,.95]).round(3),flush=True)
for law in('trial','strata','score','two'):
    q=[]
    for i in range(200):
        f,_=m.draw(law,'continuous',1000,np.random.default_rng(i));q.append(sub(f.p1.to_numpy(),f.A.to_numpy(int)))
    print(law,'median',np.median(q,0).round(4),'95%',np.quantile(q,.95,0).round(4))
