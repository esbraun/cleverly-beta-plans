from pathlib import Path
exec(Path('scratch/models.py').read_text().split('for case,draws')[0].replace(
    'z=yy[rows & (a==b)]','z=yy[rows & (a==b) & np.isfinite(yy)]'))
est=LTMLE
last=2
for mode in ('saturated','partial'):
    counts=np.zeros(6,int)
    def design(l,t,h):
        V,Z=np.asarray(h['V']),np.asarray(h['Z'])
        I=np.ones_like(V)
        return np.c_[I,V*(t==2),I*(t==1),(V if mode=='saturated' else Z)*(t==1)]
    msm=MSM(design=design,terms=tuple('abcd'),link='logit',design_kind='known')
    for s in range(30):
        g=np.random.default_rng(38500+s)
        a,v=g.integers(2,size=(2,400))
        w,z=g.random((2,400))
        early=g.binomial(1,.15,400)
        hot=(v==1)&(a==1)&(w>.5)
        y=np.where(early,np.nan,g.binomial(1,np.where(hot,.01,.25)))
        r=est({'r':rule},msm=msm,n_folds=1,random_state=0,survival_model='hazard',
            targeting='one_step',outcome_learner=LogisticRegression(),
            treatment_learner=LogisticRegression()).fit(
            pd.DataFrame(dict(A=a,V=v,W=w,Z=z,B=early,Y=y)),outcome=['B','Y'],
            baseline=['V','W','Z'],treatment='A',time_varying=[[],[]])
        e=r.estimates['msm_regimen[b]']
        def logit(p): return np.log(p/(1-p))
        truth=logit(.15+.85*.13)-logit(.15+.85*.25)
        flat=not np.ptp(y[hot & (early==0)])
        shown=e.supplies_inference
        hit=shown and e.ci[0]<=truth<=e.ci[1]
        if flat: counts[:5]+=[1,shown,hit,*flags(1)[1:]]
        counts[5]+=hit
    print(mode,*counts)
