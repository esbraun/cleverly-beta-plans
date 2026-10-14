import numpy as np, sys
from scipy.special import expit, logit
from scipy.optimize import minimize_scalar
from sklearn.linear_model import LogisticRegression
rng=np.random.default_rng(1)
def tmle(y,a,q0,q1,g):
    g=np.clip(g,0.025,0.975)
    qa=np.where(a==1,q1,q0)
    h=a/g-(1-a)/(1-g)
    off=logit(np.clip(qa,1e-6,1-1e-6))
    def nll(e):
        p=expit(off+e*h); return -np.mean(y*np.log(p)+(1-y)*np.log(1-p))
    e=minimize_scalar(nll,bounds=(-5,5),method='bounded',options={'xatol':1e-12}).x
    q1s=expit(logit(q1)+e/g); q0s=expit(logit(q0)-e/(1-g))
    return np.mean(q1s-q0s)
def draw(n, law):
    w=rng.standard_normal((n,3))
    if law=='binary':
        g=expit(0.4*w[:,0]-0.3*w[:,1]+0.2*w[:,2])
        a=rng.binomial(1,g)
        m=lambda aa: expit(-0.6+0.9*aa+0.7*w[:,0]-0.5*w[:,1]+0.4*w[:,2])
    y=rng.binomial(1,m(a))
    return w,a,y,m(1)-m(0)
R=int(sys.argv[1]) if len(sys.argv)>1 else 400
n=2000
res=[]
for r in range(R):
    w,a,y,cate=draw(n,'binary')
    X=np.column_stack([a,w])
    Q=LogisticRegression(C=1e6,max_iter=2000).fit(X,y)
    q1=Q.predict_proba(np.column_stack([np.ones(n),w]))[:,1]
    q0=Q.predict_proba(np.column_stack([np.zeros(n),w]))[:,1]
    gfull=LogisticRegression(C=1e6,max_iter=2000).fit(w,a).predict_proba(w)[:,1]
    g0=np.full(n,a.mean())
    gw1=LogisticRegression(C=1e6,max_iter=2000).fit(w[:,:1],a).predict_proba(w[:,:1])[:,1]
    res.append([tmle(y,a,q0,q1,gfull),tmle(y,a,q0,q1,g0),tmle(y,a,q0,q1,gw1),np.mean(q1-q0)])
res=np.array(res)
# truth approx
w=rng.standard_normal((2_000_000,3))
m=lambda aa: expit(-0.6+0.9*aa+0.7*w[:,0]-0.5*w[:,1]+0.4*w[:,2])
truth=np.mean(m(1)-m(0))
names=['full','intercept','W1only','plugin']
sd=res[:,0].std(ddof=1)
print('truth',truth,'sd_full',sd)
for j in range(1,4):
    d=res[:,0]-res[:,j]
    pooled=np.sqrt(0.5*(res[:,0].var(ddof=1)+res[:,j].var(ddof=1)))
    print(names[j],'mean_d/pooled %.4f sd_d/pooled %.4f  99%%halfwidth@800 /pooled %.4f  rmse ratio %.4f bias_std %.4f'%(d.mean()/pooled,d.std(ddof=1)/pooled,2.58*d.std(ddof=1)/np.sqrt(800)/pooled, np.sqrt(np.mean((res[:,j]-truth)**2))/np.sqrt(np.mean((res[:,0]-truth)**2)), (res[:,j].mean()-truth)/res[:,j].std(ddof=1)))
