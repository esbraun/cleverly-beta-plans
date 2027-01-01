from replay import *
warnings.simplefilter('ignore')
d=pd.DataFrame(dict(A=np.repeat([1,0],[12,288]),Y=[0,1]*6+[0,0,0,1]*72,X=[0,0,1,1]*3+[0]*144+[1]*144))
for known in (True,False):
    m=TMLE(g_bounds=(.01,.99),estimands=('ate',),cross_fit=False,simultaneous=False,
           random_state=427190731,outcome_learner=LogisticRegression(C=1e8,tol=1e-12),
           treatment_learner=LogisticRegression(C=1e8,tol=1e-12))
    r=m.fit(d,outcome='Y',treatment='A',covariates=['X'],
            treatment_probabilities=np.tile([.96,.04],(300,1)) if known else None).single()
    a_,w,b=replay(r)
    for v in (r.estimates,a_,b):
        e=v['ate']
        print(known,e.psi,e.variance,e.ci,e.leverage)
    assert abs(e.psi-.25)<1e-7 and e.ci==r.estimates['ate'].ci
    target=(1875*13/11+58.59375*289/287)/(300*299)
    assert abs(target-e.variance)<1e-10
