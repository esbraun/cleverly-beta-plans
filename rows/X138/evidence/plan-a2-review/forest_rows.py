import sys,time,math,numpy as np,pathlib
sys.path.insert(0,'rows/X138/probes')
from sklearn.ensemble import RandomForestClassifier as C,RandomForestRegressor as R
rng=np.random.default_rng(20270102)
def data(n,p,K,pi):
    Z=rng.normal(size=(n,p)); X=Z.copy()
    if K: 
        r=Z.argsort(0).argsort(0); X=np.floor(r*K/n)
    s=Z[:,0]+.5*Z[:,1]*Z[:,2]+.5*Z[:,3]
    y=s+rng.normal(size=n); 
    t=np.quantile(y,1-pi); return X,y,(y>t).astype(float)
L=lambda n: math.log2(n/10)
def t(m,X,y):
    a=time.process_time(); m.fit(X,y); return time.process_time()-a
T=20
for p in (12,48):
  for K in (40,200,0):
    base={}
    for n in (2500,10000,20000,40000,80000):
      X,y,b=data(n,p,K,.5)
      c=min(t(C(T,min_samples_leaf=10,random_state=i,n_jobs=1),X,b) for i in range(2)); 
      r=t(R(max(4,T//4),min_samples_leaf=10,random_state=0,n_jobs=1),X,y) if p==12 or n<=40000 else float('nan')
      base[n]=(c,r)
    f=lambda n:n*L(n)
    print(p,K,'measured/nL scaled to 10k, class',[round(base[n][0]/base[10000][0]*f(10000)/f(n),2) for n in base],'reg',[round(base[n][1]/base[10000][1]*f(10000)/f(n),2) for n in base],flush=True)
print('rare')
for p in (106,300):
  for K in (64,0):
    o=[]
    for pi in (.5,.1,.02):
      X,y,b=data(10000,p,K,pi); o.append(min(t(C(T,min_samples_leaf=10,random_state=i,n_jobs=1),X,b) for i in range(2)))
    print(p,K,'rel to pi .5',[round(x/o[0],2) for x in o],flush=True)
