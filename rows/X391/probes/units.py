"""Second check. Solve the intercept-only fits directly and cross-check both reports."""
from noise import *
from scipy.stats import binom
V=10
R=8000
q=stdtrit(9,.975)
def check(pt,fold,mu,sd):
    se=fold.std(1,ddof=1)/np.sqrt(V)
    return [np.mean(np.abs(pt-mu)<=q*se),np.sqrt(np.mean(se**2))/sd,np.mean(np.abs(pt-mu)<=q*sd),np.mean(pt-mu),sd]
def pair(b,k,j,pt,c,stack,cs,mu):
    values=[]
    for e,x,d,cv in [(b.estimates[k],pt,c,True),(b.cv_targeting.pooled[k],stack,cs,False)]:
        lo,hi,se=limits(e,x,d.reshape(R,-1),cv)
        assert np.allclose(e.influence_curve[j],d[0],atol=1e-9)
        assert np.allclose([e.psi,*e.ci],[x[0],lo[0],hi[0]],atol=1e-8)
        values.append(np.mean((lo<=mu)&(hi>=mu)))
    return values
def weighted(m,boost):
    z=sample(m,391,pad=m==1)
    j=np.array([j for _,j in random_partition(len(z),V,seed=0)])
    h=j.shape[1]
    rng=np.random.default_rng([3911,m,boost])
    x=rng.integers(2,size=(R,V,h))
    y=5+x+rng.uniform(-.1,.1,x.shape)
    w=(1+boost*x)*z.w.values[j]
    mu=5+(1+boost)/(2+boost)
    z.loc[j.ravel(),['x','y','w']]=np.column_stack([d[0].ravel() for d in (x,y,w)])
    b=fit(z,t='ey_obs',cv_evaluation=True,n_folds=V,g_bounds=(.05,.95)).single()
    mass=w/w.sum(2,keepdims=True)
    fold=(mass*y).sum(2)
    pt=fold.mean(1)
    c=h*mass*(y-fold[:,:,None])
    whole=w/w.sum((1,2),keepdims=True)
    stack=(whole*y).sum((1,2))
    cs=V*h*whole*(y-stack[:,None,None])
    k=np.arange(m+1)
    p=binom.pmf(k,m,.5)
    f=(1+boost)*k/(m+boost*k)
    v=(k*(1+boost)**2+m-k)/(m+boost*k)**2*.01/3
    sd=np.sqrt(p@((f-p@f)**2+v)/V)
    print('weight',m,boost,*np.round(pair(b,'ey_obs',j,pt,c,stack,cs,mu)+check(pt,fold,mu,sd),5))
def flat(m,learn):
    z=sample(m,391,pad=m==1)
    j=np.array([j for _,j in random_partition(len(z),V,seed=0)])
    rng=np.random.default_rng([3912,m])
    a=z.a.values[j]
    if learn:a[:]=np.arange(V)[:,None]%2
    w=z.w.values[j]
    err=rng.uniform(-1,1,(R,*a.shape))
    z.loc[j.ravel(),'y']=(5+a+err[0]).ravel()
    z.loc[j.ravel(),'a']=a.ravel()
    class Means(Flat):
        def fit(self,X,y,sample_weight=None):
            self.fitted_=True
            self.means=[np.average(y,weights=(np.asarray(X)[:,0]==arm)*(1 if sample_weight is None else sample_weight)) for arm in (0,1)]
            return self
        def predict(self,X):
            return np.asarray(self.means)[np.asarray(X)[:,0].astype(int)]
    b=fit(z,estimands=('ey1','ey0','ate'),n_folds=V,cv_evaluation=True,targeting_scheme='fold',
        outcome_learner=Means() if learn else Flat(),fluctuation='linear',
        treatment_learner=DummyClassifier(strategy='uniform'),g_bounds=(.05,.95)).single()
    fold=np.ones((R,V))
    res=np.zeros_like(err)
    sigma=0.
    for arm,sign in [(1,1),(0,-1)]:
        mask=w*(a==arm)
        denom=mask.sum(1)
        delta=(err*mask).sum(2)/np.maximum(denom,1)
        if learn:
            delta[:,denom==0]=(err*mask).sum((1,2))[:,None]/mask.sum()
            sigma+=1/(3*mask.sum())
        else:sigma+=(1/np.maximum(denom,1)*(denom>0)).sum()/(3*V**2)
        fold+=sign*delta
        res+=sign*2*mask*(err-delta[:,:,None])
    pt=fold.mean(1)
    scale=j.shape[1]/m
    c=scale*res
    cs=c+scale*w*(fold-pt[:,None])[:,:,None]
    print('fit',m,learn,*np.round(pair(b,'ate',j,pt,c,pt,cs,1)+check(pt,fold,1,np.sqrt(sigma)),5))
start=time.process_time()
for m in (1,2,3,5,10):
    for boost in (0,3):weighted(m,boost)
    for learn in (False,True):flat(m,learn)
print(time.process_time()-start)
