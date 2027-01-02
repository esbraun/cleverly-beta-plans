"""Review replay plus independent screens. Run once per source tree in scratch."""
import sys,time,warnings
import numpy as np
import pandas as pd
import surface as x
from surface import s,replace
import targeted as review
s.res.attributable=s.original
x.tm._with_arm_components=review.comp0
x.tm.natural_course_mean=x.original
x.base.natural_course_mean=x.original

laws='fold10 fold7 shrink additive weights strata rare response three complete mixed extrap5 regular rareRef partial ordinary few ref_p2 extrap'.split()

def fit(name,i):
    j=laws.index(name)
    wprob=.4
    g=[.65,.35]
    Q=[[.025,.25],[.06,.015]]
    rate=.006
    if name=='regular': rate=.7
    if name=='partial': Q=[[.06,.06],[.06,.14]]; rate=.035
    if name=='rareRef': g=[.08,.92]; Q=[[.02,.35],[.04,.04]]
    if name=='rare': g=[.97,.03]; rate=.08
    if name=='response': rate=.0005
    if name=='mixed': Q=[[.06,.06],[.06,.45]]; rate=.009
    if name=='three': g=[.5,.27,.23]; Q.append([.07,.18])
    if name=='strata': rate=.012
    if name=='complete': rate=1.
    q=np.array(Q)
    pi=np.full_like(q,.9)
    pi[1,1]=rate
    if name=="rareRef": pi[1,1]=.9; pi[0,1]=.045
    if name=='complete': pi[:]=1.
    if j>=15:
        law=review.pole.LAWS[name]
        wprob=law['pw'][1]
        g=[1-law['g'][0],law['g'][0]]
        q,pi=map(np.array,(law['q'],law['pi']))
        rng=np.random.default_rng([424,5501,list(review.pole.LAWS).index(name),i])
    elif name=='extrap5':
        wprob=.5
        g=[.5,.5]
        law=review.LAWS['extrap']
        q,pi=map(np.array,(law['q'],law['pi']))
        rng=np.random.default_rng([399,77003,sorted(review.LAWS).index('extrap'),i])
    else:
        rng=np.random.default_rng([424,80317,j+1,i,51])
    w=rng.choice(2,2000,p=[1-wprob,wprob])
    prob=np.tile(g,(2,1))
    if name=='complete': prob[1]=[.997,.003]
    a=rng.binomial(1,prob[w,1]) if len(g)==2 else rng.choice(3,len(w),p=g)
    d=rng.binomial(1,pi[a,w])
    y=rng.binomial(1,q[a,w])
    data=pd.DataFrame(dict(A=a,R=d,Y=np.where(d,y,np.nan),W=w))
    focus=(a==int(name not in ('rareRef','ref_p2')))&(w==1)&(d==1)
    kw={} if name=='complete' else dict(delta='R')
    cov=['W']
    if name=='weights':
        data['V']=rng.choice([0.,.4,1.,3.],len(w))
        kw['weights']='V'
        focus&=data.V.to_numpy()>0
    if name=='strata':
        data['Z']=rng.binomial(1,.5,len(w))
        kw['strata']='Z'
        cov+=['Z']
        focus&=data.Z.to_numpy()==0
    pw=np.array([1-wprob,wprob])
    truth=1-(q[0]@pw)/((q.T*prob).sum(axis=1)@pw)
    folds={'fold10':10,'fold7':7,'extrap5':5}.get(name)
    o=s.c.ix()
    if name=='shrink': o.steps[-1][1].C=.015
    if name=='additive': o=s.c.lr()
    f=s.c.TMLE(outcome_learner=o,treatment_learner=s.c.lr(),missingness_learner=s.c.ix(),
        cross_fit=bool(folds),n_folds=folds or 5,estimands=('par','paf'),random_state=i,
        simultaneous=False).fit(data,outcome='Y',treatment='A',covariates=cov,**kw).single()
    return f,truth,y[focus]

def one(name,i):
    with x.candidate(),warnings.catch_warnings():
        warnings.simplefilter('ignore')
        f,t,y=fit(name,i)
    es=[e for k,e in f.estimates.items() if k.startswith('paf')]
    j=int(name=='strata')
    e=next(v for v in es if 'Z=0' in v.name) if j else es[0]
    line=next(l for l in x.log if l[2]==e._contrast.bound and abs(l[3]-e.psi)<1e-10)
    if j: assert '0' in e.name,e.name
    z=dict(i=i,m=len(y),ev=y.sum(),psi=e.psi,truth=t)
    for k,b in zip(('main','init','new'),line):
        a=replace(e,_contrast=replace(e._contrast,bound=b))
        lo,hi=a.plugin_interval
        if not np.isfinite([lo,hi]).all():
            assert str(a.inference)=='constant_arm_cell_plugin'
            return dict(i=i,absent=True)
        z[k]=lo<=t<=hi
        z[k+'len']=hi-lo
    if hasattr(e,'cautions'):
        z['quiet']=not e.cautions
        z['few']=any(c.code=='few_events' for c in e.cautions)
        z['added']=e._added>0
        z['codes']=' '.join(c.code for c in e.cautions)
    return z

if __name__=='__main__':
    start=time.process_time()
    for arg in sys.argv[1:]:
        name,n=arg.split(':')
        rows=[]
        for i in range(int(n)):
            rows.append(one(name,i))
            if i%50==49: print(name,i+1,time.process_time()-start,flush=True)
        d=pd.DataFrame(rows)
        tag='c' if 'quiet' in d else 'b'
        d.to_csv(tag+name+'.csv',index=False)
        print(name,d.iloc[0].to_dict(),flush=True)

    if len(sys.argv)==1:
        for name in laws:
            a=pd.read_csv('b'+name+'.csv')
            d=pd.read_csv('c'+name+'.csv')
            pd.testing.assert_frame_equal(a,d[a.columns],atol=1e-10,rtol=1e-9)
            if 'absent' in d:
                print(name,'absent',d.absent.count())
                d=d[d.absent.isna()].infer_objects().copy()
            d['state']=np.select([d.m==0,(d.ev==0)|(d.ev==d.m)],['none','same'],'mixed')
            def pair(g):
                return str(g.new.sum())+'/'+str(len(g))
            def result(k):
                return f"{d[k].sum()}/{d[k+'len'].median():.3f}"
            print(name,len(d),*(result(k) for k in ('main','init','new')),
                  *(pair(d[d.state==k]) for k in ('none','same','mixed')),
                  d.few.sum(),pair(d[d.quiet==True]))
            assert d[d.added==True].few.all()
            print('quiet main/init/new',d[d.quiet==True][['main','init','new']].sum().tolist(),
                  'few by state',d.groupby('state').few.sum().to_dict(),
                  'one each',pair(d[(d.m==2)&(d.ev==1)]))
