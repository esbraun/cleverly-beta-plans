import warnings,sys
warnings.filterwarnings('ignore')
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier,DummyRegressor
from sklearn.linear_model import LogisticRegression
from cleverly.longitudinal import LTMLE,DynamicRegimen
from prototype import install,seen,constant,eligible
install()
root=Path(__file__).parent
def fit(route,thin,i,cluster=False,repeats=1):
    seen.clear()
    rng=np.random.default_rng(312385+i+100000*thin)
    p=(.009 if rng.random()<.5 else .105) if thin else .24
    event=route in ['hazard','iterated']
    k={'one':1,'cancel':1,'dynamic3':3}.get(route,2)
    n=600*2**k
    j=np.arange(n)
    s=j//(2**k)%2
    a=j%2
    first=rng.binomial(1,.08,n) if event else np.zeros(n)
    y=rng.binomial(1,p*(1+.25*a),n)
    d=pd.DataFrame(dict(S=s,Y=np.where(first,np.nan,y)))
    cols=[]
    for m in range(k):
        col='A'+str(m)
        cols.append(col)
        d[col]=np.where(first if m==k-1 else False,np.nan,j//2**(k-1-m)%2)
    args=dict(outcome='Y',baseline=['S'],treatment=cols,time_varying=[[]]*k)
    if event:
        d['E']=first
        args['outcome']=['E','Y']
    ref=int(route=='cancel')
    plans={'mix':DynamicRegimen('mix',(1,)*(k-1)+(lambda h:np.asarray(h['S']),),rule_kind='known'),'ref':(1,)*(k-1)+(ref,)}
    opts=dict(n_folds=1,random_state=3,outcome_learner=DummyClassifier(),pseudo_learner=DummyRegressor(),treatment_learner=DummyClassifier(),simultaneous=False)
    if route=='hazard':opts.update(pseudo_learner=None,survival_model='hazard',targeting='one_step',outcome_learner=LogisticRegression())
    if cluster:
        d['group']=j//4
        args['id']='group'
    if repeats>1:opts.update(n_folds=5,repeats=repeats)
    args.update(treatment_probabilities={col:{v:np.full(n,.5) for v in (0,1)} for col in cols})
    if route=='hazard':args.pop('treatment_probabilities')
    r=LTMLE(plans,reference='ref',**opts).fit(d,**args)
    t=p*.125*(.92 if event else 1)*(1-2*ref)
    live=(first==0)&((j//2)%(2**(k-1))==2**(k-1)-1)
    def rare(mask):
        u=y[live&mask]
        return min(u.sum(),len(u)-u.sum())
    counts=[rare((s==b)&(a==v)) for b in (0,1) for v in (0,1) if b==v or v==ref]
    if event:
        counts.extend([first[j//2%2==1].sum(),first[j//2%2==0].sum()])
    return r,t,min(counts)
def late(r,e):
    return r.contrast(lambda x:x[0]-x[1],[a.name for a in e.components],gradient=lambda x:np.array([1.,-1.]),scale='difference')
def draw(route,thin,i):
    r,t,m=fit(route,thin,i)
    e=[x for x in r.estimates.values() if x.scale=='difference'][-1]
    hit=any(x.inference in constant and ('@' not in x.name or 't=2' in x.name) for x in r.estimates.values() if x.scale=='level')
    z=late(r,e)
    kept=e.supplies_inference
    if hit and kept:assert eligible(e)
    agree=(z.inference==e.inference and (not kept or np.allclose([*e.ci,e.std_error,e._added],[*z.ci,z.std_error,z._added],atol=1e-12,rtol=0)))
    why='paid' if e._added else 'plain' if kept else 'gap' if any(x._hidden>x._added for x,_ in seen) else e.inference
    return [i,t,int(hit),int(kept),int(kept and not hit and m>=10 and not e._flag),int(kept and e.ci[0]<=t<=e.ci[1]),why,e.psi,e.std_error if kept else np.nan,e.interval_scale if kept else '-',int(agree),int(z.supplies_inference and z.ci[0]<=t<=z.ci[1])]
def run(route,thin,stop):
    path=root/f'{route}-{thin}.csv'
    start=len(path.read_text().splitlines())-1 if path.exists() else 0
    with path.open('a',newline='\n') as h:
        if not path.stat().st_size:print('i,t,hit,keep,clean,cover,reason,psi,se,scale,agree,late',file=h)
        for i in range(start,stop):
            print(*draw(route,thin,i),file=h,sep=',',flush=True)
    print(route,thin,stop,flush=True)
if __name__=='__main__':
    for r in sys.argv[2:] or ['one','cancel','dynamic2','dynamic3','iterated','hazard']:
        for t in [0,1]:run(r,t,int(sys.argv[1]))
