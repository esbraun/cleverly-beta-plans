from reports import *
from pathlib import Path
enable()
path=Path(__file__).with_suffix('.txt')
done={tuple(map(int,line.split()[:3])) for line in path.read_text().splitlines()} if path.exists() else set()
for n in (300,1200):
    ix=[np.random.default_rng(seq).integers(n,size=n) for seq in np.random.SeedSequence(0).spawn(60)]
    for seed in range(388,408):
        z=np.random.default_rng(seed).normal(size=n)
        for m in (305,310,315):
            if (n,m,seed) in done: continue
            start=process_time()
            v=m+z
            def rescue(a):
                x=np.vstack([np.column_stack([np.ones(len(a)),np.full(len(a),i),a]) for i in [0,1]])
                return gate(x.T@x,range(3))
            if rescue(v): continue
            skip=np.array([rescue(v[i]) for i in ix])
            if not skip.any(): continue
            t.N=n
            d=t.frame([0]).assign(V=v)
            r=t.fit(d,cross_fit=False,n_bootstrap=60,**t.msm(additive=True)).single()
            name=list(r.estimates)[-1]
            y=np.asarray(r.bootstrap.draws[name])
            assert np.isfinite(y).all()
            old=y[~skip]
            ci=np.quantile(old,[.025,.975])
            new=np.array(r.estimates[name].bootstrap.ci)
            change=max(abs(ci-new))/old.std(ddof=1) if len(old)>=30 else float('nan')
            with path.open('a',newline='\n') as out:
                print(n,m,seed,skip.sum(),change,*ci,*new,process_time()-start,file=out)
