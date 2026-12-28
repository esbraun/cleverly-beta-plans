"""Finding 6: on an iterated survival fit with two horizons, eta r with one residual a row, against the sum over the cells."""
import sys; sys.path.insert(0,sys.argv[1])
from sim import *
r=np.random.default_rng(1); n=1000; v=np.zeros(n); v[:40]=1; f=dict(V=v,X=r.normal(size=n)); al=np.ones(n,bool)
for t in (1,2):
    a=r.binomial(1,.5,n)*1.; y=r.binomial(1,.25-.2*v)*1.; f['A%d'%t]=np.where(al,a,np.nan); f['Y%d'%t]=np.where(al,y,np.nan); al=al&(y==0)
d=LongitudinalData.from_frame(pd.DataFrame(f),outcome=['Y1','Y2'],treatment=['A1','A2'],baseline=['V','X'])
def des(label,h,data):
    V=np.asarray(data['V'],float); s=1. if 'always' in str(label) else 0.; e=float(h==2); return np.column_stack([np.ones(n),np.full(n,s),V,np.full(n,e),V*e])
LTMLE({'never':0,'always':1},outcome_learner=LogisticRegression(C=1e6),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=1,random_state=0,simultaneous=False,msm=MSM(design=des,terms=('1','d','v','h','vh'),design_kind='known',link='identity'),horizons=[1,2]).fit(d)
data,model,fits=CAP['a']; G=np.linalg.inv(CAP['p'][1]).T
for nm,j in (('v',2),('vh',4)):
    for t in (1,2):
        e=[];q=[]
        for k,s in enumerate(fits):
            if s.horizon<t: continue
            nd=[z for z in s.scored_nodes if z.time==t][0]; m=nd.trained_on&(nd.clever!=0); e.append(model.weights[:,k]*nd.clever*(model.design[:,k]@G[:,j])*m); q.append((s.steps[t-1].pseudo_outcome-s.steps[t-1].targeted)*m)
        e,q=np.array(e),np.array(q); c=(e*q).sum(0); one=e.sum(0)*np.where((e!=0).any(0),np.take_along_axis(q,np.abs(e).argmax(0)[None],0)[0],0)
        print(nm,'node',t,'sum of squares, by cell %.1f, one residual a row %.1f, largest row gap %.2f'%((c**2).sum(),(one**2).sum(),np.abs(c-one).max()))
