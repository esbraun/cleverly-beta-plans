import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import sim, laws, time
from sim import *
from joblib import Parallel, delayed
def one(name,seed):
    warnings.simplefilter('ignore'); kind,shape,link=name.split('-')
    r=np.random.default_rng(seed); n=1000;k=40 if '40' in shape else 24
    late=shape.startswith('late')
    def vs(n,k):
        if 'dose' in shape: v=r.uniform(0,.02,n); v[:k]=r.uniform(.9,1,k)
        else: v=np.zeros(n); v[:k]=1
        return v
    h=lambda v,t=1: (.15-(0 if t==1 else .1)*v) if late else .25-.2*v
    v=vs(n,k); x=r.normal(size=n)
    a=r.binomial(1,.5,n)*1.; a2=r.binomial(1,.5,n)*1.; y1=r.binomial(1,h(v,1))*1.; y2=r.binomial(1,h(v,2))*1.
    y2[y1==1]=np.nan; a2[y1==1]=np.nan
    f=pd.DataFrame(dict(V=v,X=x,A=a,A2=a2,Y1=y1,Y2=y2))
    # truth: projection of the risk at 2
    vb=vs(200000,4000); R=1-(1-h(vb,1))*(1-h(vb,2)); Z=np.column_stack([np.ones(len(vb)),vb])
    if link=='identity': tv=np.linalg.lstsq(Z,R,rcond=None)[0][1]
    else:
        b=np.zeros(2)
        for _ in range(50):
            m=1/(1+np.exp(-Z@b)); b+=np.linalg.solve((Z*(m*(1-m))[:,None]).T@Z,Z.T@(R-m))
        tv=b[1]
    d=LongitudinalData.from_frame(f,outcome=['Y1','Y2'],treatment=['A','A2'],baseline=['V','X'])
    def des(label,hz,data):
        V=np.asarray(data['V'],float); dose=1. if 'always' in str(label) else 0.
        return np.column_stack([np.ones_like(V),np.full_like(V,dose),V])
    m=MSM(design=des,terms=('1','d','v'),design_kind='known',link=link)
    kw=dict(outcome_learner=LogisticRegression(C=1e6),treatment_learner=LogisticRegression(),n_folds=1,random_state=0,simultaneous=False,msm=m,horizons=[2])
    if kind=='haz': kw.update(survival_model='hazard',targeting='one_step',tol=1e-2)
    else: kw['pseudo_learner']=LinearRegression()
    try:
        z1=v>.5; z2=z1&(y1==0)&(a==a2)
        def G_(m,y): q_=np.quantile(v[m],.25); return np.ptp(y[m])==0,np.ptp(y[m&(v>=q_)])==0
        g1,g2=G_(z1,y1),G_(z2,y2); C1=dict(const=g1[0]|g2[0],top=g1[1]|g2[1])
        res=LTMLE({'never':0,'always':1},**kw).fit(d)
        if kind=='haz':
            es=[e for q,e in res.estimates.items() if '[v]' in q]; e=es[0]
            df=e.deciding[0].deciding_df; crit=stats.t.ppf(.975,df) if 0<df<39 else 1.96
            se=np.sqrt(np.sum(e.influence_curve**2))/n
            ne=int(np.nansum(y1[:k])+np.nansum(y2[:k]))
            return [dict(law=name,coef=0,seed=seed,**C1,shown=e.supplies_inference,A=ne==0,s=0,e=9,rows=0,se=se,est=e.psi,truth=tv,cov=abs(e.psi-tv)<=crit*se)]
        o=summ(res,np.eye(3)[[2]],[tv]); return [dict(law=name,coef=0,seed=seed,**C1,**o[0])]
    except Exception as ex: return [dict(law=name,coef=-1,seed=seed,err=repr(ex)[:160])]
