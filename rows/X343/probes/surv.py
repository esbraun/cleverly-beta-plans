import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import sim, laws, time
from sim import *
from joblib import Parallel, delayed
def comp(name,seed):
    """competing causes, hazard fit, the v coefficient of cause R; cr-<k>_<n>_<risk>_<own fall>_<other fall>"""
    _,shape,link=name.split('-'); T,k,n,rk,f1,f2=shape.split('_'); T,k,n=int(T),int(k),int(n); rk,f1,f2=float(rk),float(f1),float(f2)
    r=np.random.default_rng(seed); v=np.zeros(n); v[:k]=1; x=r.normal(size=n); a=r.binomial(1,.5,n)*1.; al=np.ones(n,bool); f=dict(V=v,X=x)
    F=np.zeros(2); S=np.ones(2)
    for t in range(1,T+1):
        if t>1: a=np.where(r.uniform(size=n)<(.98 if T>2 else .5),a,1-a)
        q1=rk*np.where(v==1,f1,1.); q2=rk*np.where(v==1,f2,1.); u=r.uniform(size=n); y=(u<q1)*1.; z=((u>=q1)&(u<q1+q2))*1.
        f['A%d'%t]=np.where(al,a,np.nan); f['R%d'%t]=np.where(al,y,np.nan); f['D%d'%t]=np.where(al,z,np.nan); al=al&(y+z==0)
        h1=rk*np.array([1,f1]); h2=rk*np.array([1,f2]); F+=S*h1; S*=1-h1-h2
    d=LongitudinalData.from_frame(pd.DataFrame(f),outcome={c:['%s%d'%(c,t) for t in range(1,T+1)] for c in 'RD'},treatment=['A%d'%t for t in range(1,T+1)],baseline=['V','X'])
    def des(label,hz,data):
        V=np.asarray(data['V'],float); return np.column_stack([np.ones_like(V),np.full_like(V,1. if 'always' in str(label) else 0.),V])
    res=LTMLE({'never':0,'always':1},outcome_learner=LogisticRegression(C=1e6),treatment_learner=LogisticRegression(),n_folds=1,random_state=0,simultaneous=False,msm=MSM(design=des,terms=('1','d','v'),design_kind='known',link=link),horizons=[T],survival_model='hazard',targeting='one_step',tol=1e-2).fit(d)
    es=[(q,e) for q,e in res.estimates.items() if '[v' in q]; q,e=es[0]; tv=F[1]-F[0]
    df=e.deciding[0].deciding_df; crit=stats.t.ppf(.975,df) if 0<df<39 else 1.96; se=np.sqrt(np.sum(e.influence_curve**2))/n
    return [dict(law=name,coef=0,seed=seed,key=str([q for q,_ in es]),shown=e.supplies_inference,A=False,s=0,e=9,rows=0,se=se,est=e.psi,truth=tv,cov=abs(e.psi-tv)<=crit*se)]
def rept(name,seed):
    """a repeated yes/no outcome: rp-<horizons>_<k>_<n>_<risk in the group>_<elsewhere>; the average over horizons"""
    from cleverly.longitudinal import Repeated
    _,shape,link=name.split('-'); T,k,n,p1,p0=shape.split('_'); T,k,n,p1,p0=int(T),int(k),int(n),float(p1),float(p0); r=np.random.default_rng(seed)
    v=np.zeros(n); v[:k]=1; f=dict(V=v,X=r.normal(size=n)); a=r.binomial(1,.5,n)*1.
    for t in range(1,T+1):
        if t>1: a=np.where(r.uniform(size=n)<(.98 if T>2 else .5),a,1-a)
        f['A%d'%t]=a; f['Y%d'%t]=r.binomial(1,np.where(v==1,p1,p0))*1.
    try:
        d=LongitudinalData.from_frame(pd.DataFrame(f),outcome=Repeated(['Y%d'%t for t in range(1,T+1)]),treatment=['A%d'%t for t in range(1,T+1)],baseline=['V','X'],time_varying=[[] for _ in range(T)])
        def des(label,hz,data):
            V=np.asarray(data['V'],float); return np.column_stack([np.ones_like(V),np.full_like(V,1. if 'always' in str(label) else 0.),V])
        res=LTMLE({'never':0,'always':1},outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=1,random_state=0,simultaneous=False,msm=MSM(design=des,terms=('1','d','v'),design_kind='known',link=link)).fit(d)
        return [dict(law=name,coef=0,seed=seed,**summ(res,np.eye(3)[[2]],[p1-p0])[0])]
    except Exception as ex: return [dict(law=name,coef=-1,seed=seed,err=repr(ex)[:200])]
import os
def nodes(name,seed):
    kind,shape,link=name.split('-'); T,n,rk,pv=shape[5:].split('_'); T,n,rk,pv=int(T),int(n),float(rk.replace('m','-')),float(pv); r=np.random.default_rng(seed)
    late=rk<0; rk=abs(rk)   # a negative risk: 24 thin rows, no event there from the second half on
    v=r.binomial(1,min(pv,1),n)*1.; x=r.normal(size=n)
    if late: v=np.zeros(n); v[:int(pv)]=1
    f=dict(V=v,X=x); a=r.binomial(1,.5,n)*1.; al=np.ones(n,bool); S0=np.ones(2)
    for t in range(1,T+1):
        if t>1: a=np.where(r.uniform(size=n)<.98,a,1-a)
        q=rk*np.where((v==1)&late&(t>T/2),.1,1.); y=r.binomial(1,q)*1.; f['A%d'%t]=np.where(al,a,np.nan); f['Y%d'%t]=np.where(al,y,np.nan); al=al&(y==0)
        S0*=1-np.array([rk,rk*(.1 if late and t>T/2 else 1.)])
    f=pd.DataFrame(f)
    for t in range(2,T+1): f['Y%d'%t]=np.where(f['Y%d'%(t-1)].isna()|(f['Y%d'%(t-1)]==1)&False,np.nan,f['Y%d'%t])
    d=LongitudinalData.from_frame(f,outcome=['Y%d'%t for t in range(1,T+1)],treatment=['A%d'%t for t in range(1,T+1)],baseline=['V','X'])
    def des(label,hz,data):
        V=np.asarray(data['V'],float); return np.column_stack([np.ones_like(V),np.full_like(V,1. if 'always' in str(label) else 0.),V])
    kw=dict(outcome_learner=LogisticRegression(C=1e6),treatment_learner=LogisticRegression(),n_folds=1,random_state=0,simultaneous=False,msm=MSM(design=des,terms=('1','d','v'),design_kind='known',link=link),horizons=[T])
    if kind=='haz': kw.update(survival_model='hazard',targeting='one_step',tol=1e-2)
    else: kw['pseudo_learner']=LinearRegression()
    tv=0. if os.environ.get('COEF')=='d' else S0[0]-S0[1]
    try:
        res=LTMLE({'never':0,'always':1},**kw).fit(d)
        if kind=='haz':
            e=[e for q,e in res.estimates.items() if ('[d]' if os.environ.get('COEF')=='d' else '[v]') in q][0]; df=e.deciding[0].deciding_df; crit=stats.t.ppf(.975,df) if 0<df<39 else 1.96
            se=np.sqrt(np.sum(e.influence_curve**2))/n
            return [dict(law=name,coef=0,seed=seed,shown=e.supplies_inference,A=False,s=0,e=9,rows=0,se=se,est=e.psi,truth=tv,cov=abs(e.psi-tv)<=crit*se)]
        return [dict(law=name,coef=0,seed=seed,**summ(res,np.eye(3)[[2]],[tv])[0])]
    except Exception as ex: return [dict(law=name,coef=-1,seed=seed,err=repr(ex)[:160])]
def one(name,seed):
    warnings.simplefilter('ignore'); kind,shape,link=name.split('-')
    if kind=='rp': return rept(name,seed)
    if shape.startswith('nodes'): return nodes(name,seed)
    r=np.random.default_rng(seed); n=1000;k=int(shape[5:].split('_')[0]) if shape.startswith('early') else 40 if '40' in shape else 24
    late=shape.startswith('late')
    def vs(n,k):
        if 'dose' in shape: v=r.uniform(0,.02,n); v[:k]=r.uniform(.9,1,k)
        else: v=np.zeros(n); v[:k]=1
        return v
    h=lambda v,t=1: (.15-(0 if t==1 else .1)*v) if late else .25-.2*v
    if shape.startswith('early'):  # early<k>_<node 1, group>_<elsewhere>_<node 2, group>_<elsewhere>
        q_=[float(z) for z in shape.split('_')[1:]]; h=lambda v,t=1: np.where(v>.5,q_[2*t-2],q_[2*t-1])
    v=vs(n,k); x=r.normal(size=n)
    a=r.binomial(1,.5,n)*1.; a2=r.binomial(1,.5,n)*1.; y1=r.binomial(1,h(v,1))*1.; y2=r.binomial(1,h(v,2))*1.
    y2[y1==1]=np.nan; a2[y1==1]=np.nan
    f=pd.DataFrame(dict(V=v,X=x,A=a,A2=a2,Y1=y1,Y2=y2))
    # truth: projection of the risk at 2
    vb=vs(200000,200*k); R=1-(1-h(vb,1))*(1-h(vb,2)); Z=np.column_stack([np.ones(len(vb)),vb])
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
