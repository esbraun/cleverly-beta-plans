"""Selection attack and confirmation. Independent blocks. Run from probes."""
from noise import sample,fit,limits,np,random_partition,time,Path
from scipy.stats import binom
def test(m,V):
    start=time.process_time()
    j=np.array([j for _,j in random_partition(m*V,V,seed=0)])
    z=sample(m,391,V)
    stats=[]
    for t in range(160):
        rng=np.random.default_rng([39125,m,V,t])
        x=rng.integers(2,size=(25,V,m))
        y=5+x+rng.uniform(-.1,.1,x.shape)
        w=1+3*x
        if t==0:
            z.loc[j.ravel(),['x','y','w']]=np.column_stack([d[0].ravel() for d in (x,y,w)])
            e=fit(z,t='ey_obs',cv_evaluation=True,n_folds=V,g_bounds=(.05,.95)).single().estimates['ey_obs']
        h=w/w.sum(2,keepdims=True)
        f=(h*y).sum(2,keepdims=True)
        pt=f.mean((1,2))
        c=(m*h*(y-f)).reshape(len(pt),-1)
        lo,hi,se=limits(e,pt,c,True)
        if t==0:
            assert np.allclose(e.influence_curve[j.ravel()],c[0],atol=1e-8)
            assert np.allclose([e.psi,*e.ci],[pt[0],lo[0],hi[0]],atol=1e-8)
        local=((2*h.max(2)-(h*h).sum(2))<=.1351).all(1)
        ratio=w.max((1,2))/w.min((1,2))
        safe=10000*m*(m-1)>=8649*(m-1+ratio)**2*(1+V*(ratio-1)**2/(4*ratio*m))
        stats.append(np.stack([local,safe,(lo<=5.8)&(hi>=5.8),pt-5.8,se],1))
    d=np.concatenate(stats)
    k=np.arange(m+1)
    print(m,V,'bias',binom.pmf(k,m,.5)@(4*k/(m+3*k))-.8,'seconds',time.process_time()-start)
    for i in [0,1]:
        for flag in [0,1]:
            b=d[d[:,i]==flag]
            if len(b):print(i,flag,len(b),*np.round([b[:,2].mean(),b[:,3].mean(),np.sqrt(np.mean(b[:,4]**2))/b[:,3].std()],6))
for m,V in [(85,10),(86,10),(230,50),(231,50)]:
    import contextlib,io
    path=Path(__file__).with_name(f'budget{m}v{V}.txt')
    if not path.exists():
        log=io.StringIO()
        with contextlib.redirect_stdout(log):test(m,V)
        path.write_text(log.getvalue(),newline='\n')
    print(path.read_text(),flush=True)
