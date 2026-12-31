from noise import *
for m in [16,80]:
    z=sample(m,391)
    j=np.array([j for _,j in random_partition(len(z),10,seed=0)])
    a=z.a.values[j]
    a[:]=0
    a[:5,:8]=1
    a[5:,8:]=1
    rng=np.random.default_rng([39126,m,10,1])
    hits=[]
    for b in range(16):
        err=rng.uniform(-1,1,(250,10,m))
        if b==0:
            z.loc[j.ravel(),'a']=a.ravel()
            z.loc[j.ravel(),'y']=(5+a+err[0]).ravel()
            e=fit(z,estimands=('ey1','ey0','ate'),n_folds=10,cv_evaluation=True,targeting_scheme='fold',
                outcome_learner=Flat(),fluctuation='linear',treatment_learner=DummyClassifier(strategy='uniform'),
                g_bounds=(.05,.95)).single().estimates['ate']
        pt=np.ones(len(err))
        c=np.zeros_like(err)
        for sign,mask in [(1,a),(-1,1-a)]:
            change=(err*mask).sum(2,keepdims=True)/mask.sum(1)[:,None]
            pt+=sign*change.mean((1,2))
            c+=sign*2*mask*(err-change)
        lo,hi,se=limits(e,pt,c.reshape(len(pt),-1),True)
        if b==0:
            assert np.allclose(c[0],e.influence_curve[j],atol=1e-8)
            assert np.allclose([pt[0],lo[0],hi[0]],[e.psi,*e.ci],atol=1e-8)
        hits.extend((lo<=1)&(hi>=1))
    print(m,4*(m-2)/m**2/(1/8+1/(m-8)),np.mean(hits))
