import json,collections,math,statistics as S,numpy as np
from scipy.optimize import least_squares
P='rows/X138/probes/'
c=collections.defaultdict(list);D={}
for l in open(P+'p02c-records/grid.jsonl'):
    x=json.loads(l)
    if x['filler'] or x['threads']!=1 or x['kind']=='triple': continue
    c[x['cell']].append(x['cpu_s']);D[x['cell']]=x
ext=[json.loads(l) for l in open(P+'attempt4-development-designs.jsonl')]
def rows(m,t):
    g=[(D[k]['rows'],*D[k]['counts'],D[k]['observed_prev'] or .5,S.median(v)) for k,v in c.items() if (D[k]['member'],D[k]['task'])==(m,t)]
    e=[(x['rows'],*x['counts_binary_coded_mid_dense'],x['prevalence'] or .5,x['cpu_s']) for x in ext if x['member']==m and x['task']==t and 'cpu_s' in x]
    return np.array(g,float),np.array(e,float)
def RF(th,A,cl):
    n,b,co,m,d,pi,_=A.T;p=b+co+m+d;L=np.log2(np.maximum(n,20)/10)
    f0,f1,ab,ac,am,ad=np.exp(th[:6]);be,eb,ec,ed=th[6:10]
    u,h=(th[10],th[11]) if cl else (0,0)
    q=np.maximum(.0784,4*pi*(1-pi)) if cl else np.ones_like(n)
    return q**h*(f0+f1*n+n*p**(be-1)*(ab*b*L**eb+ac*co*L**ec+am*m*L+ad*d*L**ed*(1-u*np.sqrt(d/106)*np.log(q))))
def LB(th,A,_):
    n,b,co,m,d,pi,_=A.T;p=b+co+m+d;k=.8*n/p;f0,a,B,G,J,E=np.exp(th)
    return f0+n*(a+B*p+G*p*p)+J*p*p+E*p*(p+b)/(k-1)
rng=np.random.default_rng(7)
def fit(f,G,lo,hi,c0,cl,N=20):
    best=[]
    for i in range(N):
        x0=np.where(np.isnan(c0),lo+(hi-lo)*rng.random(len(lo)),c0+rng.uniform(-3,3,len(lo)))
        x0=np.clip(x0,lo+1e-6,hi-1e-6)
        r=least_squares(lambda t:np.log(f(t,G,cl)/G[:,-1]),x0,bounds=(lo,hi),max_nfev=4000); best.append((r.cost,r.x))
    best.sort(key=lambda z:z[0]);return best

nan=np.nan
G,E=rows('lasso','regression');G=G[.8*G[:,0]/G[:,1:5].sum(1)>=1.25]
lo=np.full(6,-40.);hi=np.full(6,5.);c0=np.array([-3.6,-13.9,-16.9,-23,-15.4,-14.5])
base=fit(LB,G,lo,hi,c0,0,6)[0][1]
add=[]
for p in (324,352):
  for t,rb,rh in ((1.5625,1.28,1.25),(1.8,1.05,1.0)):
    n=math.ceil(t*p);d=LB(base,np.array([(n,0,0,0,p,.5,1)],float),0)[0]
    add+=[(n,0,0,0,p,.5,d),(n,p/2,0,0,p/2,.5,d*rh),(n,p,0,0,0,.5,d*rb)]
H=np.vstack([G,add]);b=fit(LB,H,lo,hi,c0,0,6)[0][1]
def r(A): return LB(b,A,0)/A[:,-1]
near=G[.8*G[:,0]/G[:,1:5].sum(1)<2]
print('one-hot grid near limit',[(int(a[0]),a[1:5].tolist(),round(float(x),2)) for a,x in zip(near,r(near))])
print('added',np.round(r(np.array(add)),2),'spent worst',np.exp(np.abs(np.log(r(E)))).max(),'grid worst',np.exp(np.abs(np.log(r(G)))).max())
from math import erf,log,sqrt
Ph=lambda x:.5*(1+erf(x/sqrt(2)));Hh=lambda x:3*Ph(x)**2-2*Ph(x)**3
for sg in (.0089,.0392,.1):
  print('sd',sg,{f:[round((Hh(log(1.5*q)/sg)-Hh(log(q/1.5)/sg))**N,4) for q in (f,1/f)] for f in (1.3,1.45,1.55,1.6,1.7) for N in (16,)})
