"""Fresh boundary pilots. Each completed m is independent. Run from probes."""
from noise import Flat,limits,sample,trial,fit,DummyClassifier,np,random_partition,time
from scipy.stats import binom
from pathlib import Path
import io
V=10
def assess(k,e,j,mu,pt,c,keep,out,first):
    lo,hi,se=limits(e,pt,c.reshape(len(pt),-1),True)
    if first:
        assert np.allclose(e.influence_curve[j],c[0],atol=1e-8),k
        assert np.allclose([e.psi,*e.ci],[pt[0],lo[0],hi[0]],atol=1e-8),(k,e.psi,e.ci,pt[0],lo[0],hi[0],e.interval_scale,e.leverage,e.deciding_df)
    out.setdefault(k,[]).append(np.stack([keep,(lo<=mu)&(mu<=hi),pt-mu,se],axis=1))
def run(m):
    start=time.process_time()
    out={}
    z=sample(m,391)
    j=np.array([j for _,j in random_partition(len(z),V,seed=0)])
    a=z.a.values[j]
    log=io.StringIO()
    design=(m>=8)
    for t in range(16):
        first=t==0
        R=500
        shape=(R,V,m)
        keep=np.full(R,design)
        if m in [7,8,15,16]:
            seed=[39123,m,t,1]
            x=np.random.default_rng(seed).uniform(-1,1,shape)
            if first:
                b=trial(m,seed)
                x[0]=sample(m,seed).x.values[j]
            for k,mu,f in [('ey0',5,5+x),('ey1',6,6+2*x),('ate',1,1+x),('par',.5,a*(1+x)),('att',1,1+x),('atc',1,1+x)]:
                mask=a if k=='att' else 1-a if k=='atc' else np.ones_like(a)
                mass=mask/mask.sum(1,keepdims=True)
                local=(mass*f).sum(2,keepdims=True)
                assess(k,b.estimates[k],j,mu,local.mean((1,2)),m*mass*(f-local),np.full(R,mask.sum(1).min()>=8),out,first)
            err=np.random.default_rng([39123,m,t,2]).uniform(-1,1,shape)
            if first:
                z.loc[j.ravel(),'y']=(5+a+err[0]).ravel()
                es={s:fit(z,estimands=('ey1','ey0','ate'),n_folds=V,cv_evaluation=True,targeting_scheme=s,
                    outcome_learner=Flat(),fluctuation='linear',treatment_learner=DummyClassifier(strategy='uniform'),
                    g_bounds=(.05,.95)).single().estimates['ate'] for s in ('pooled','fold')}
            for s,e in es.items():
                axes=(2,) if s=='fold' else (1,2)
                c=np.zeros(shape)
                pt=np.ones(R)
                for sign,mask in [(1,a),(-1,1-a)]:
                    delta=(err*mask).sum(axes,keepdims=True)/mask[None].sum(axes,keepdims=True)
                    c+=2*sign*mask*(err-delta)
                    pt+=sign*delta.mean((1,2))
                assess(s,e,j,1,pt,c,keep & (s=='pooled' or m>=16),out,first)
        if first: obs={}
        for boost in ([0,3] if m in (7,8) else [3]):
            rng=np.random.default_rng([39123,m,t,3+boost])
            x=rng.integers(2,size=shape)
            y=5+x+rng.uniform(-.1,.1,shape)
            w=1+boost*x
            if first:
                z.loc[j.ravel(),['x','y','w']]=np.column_stack([d[0].ravel() for d in (x,y,w)])
                obs[boost]=fit(z,t='ey_obs',cv_evaluation=True,n_folds=V,g_bounds=(.05,.95)).single().estimates['ey_obs']
                l=np.arange(m+1)
                print('exact bias',boost,binom.pmf(l,m,.5)@((1+boost)*l/(m+boost*l))-(1+boost)/(2+boost),file=log)
            h=w/w.sum(2,keepdims=True)
            f=(h*y).sum(2,keepdims=True)
            safe=((2*h.max(2)-(h*h).sum(2))<=.1351).all(1)
            assess('w'+str(boost),obs[boost],j,5+(1+boost)/(2+boost),f.mean((1,2)),m*h*(y-f),safe,out,first)
    for k,blocks in out.items():
        d=np.concatenate(blocks)
        for flag in [0,1]:
            b=d[d[:,0]==flag]
            if len(b):
                print(k,flag,len(b),*np.round([b[:,1].mean(),b[:,2].mean(),np.sqrt(np.mean(b[:,3]**2))/b[:,2].std()],5),file=log)
    print('cpu',time.process_time()-start,file=log)
    return log.getvalue()
for m in (7,8,15,16,18,19,20,21,22,24,28,32,60):
    path=Path(__file__).with_name(f'edge{m}.txt')
    if not path.exists():path.write_text(run(m),newline='\n')
    print(m,path.read_text(),flush=True)
