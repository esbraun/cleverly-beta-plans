# finding 4: X313's readings with the study's bias gate and the change of the spread put in, on the paired draws at 20 clusters
import glob,re,numpy as np,pandas as pd
Z=2.5758293;A='tmle/tests/canonical/few_cluster_point_estimands/properties.csv';rec=pd.read_csv(A).set_index('cell');X=pd.read_csv('tmle/tests/diagnostics/x313_later_code/reading.csv').set_index('cell')
F={}
for f in glob.glob('fewc_*.pkl'):F.setdefault(re.match(r'fewc_(.*?)_20',f)[1],[]).append(pd.read_pickle(f))
rng=np.random.default_rng(1)
for law,v in sorted(F.items()):
    z=pd.concat(v).drop_duplicates(['e','i','nm'])
    for e,g in z.groupby('e'):
        p=g.pivot(index='i',columns='nm');b,h=p.err.base.to_numpy(float),p.err['head'].to_numpy(float);n=len(b)
        c=f'drtmle_known-projection_difference-{e}__{law}__j20';r=rec.loc[c+'__t_reference']
        def read(i,add=0.):
            s=b[i].std(ddof=1);q=(h[i]+add*s).std(ddof=1)/s;return abs(r.standardized_bias+(h[i]-b[i]).mean()/s+add)/q+Z/8000**.5,q
        B=np.array([read(rng.integers(0,n,n)) for _ in range(1000)]);net=max((p.hit.base.astype(int)-p.hit['head'].astype(int)).sum(),0)/n
        se=p.se['head'].mean()/p.se.base.mean();q=read(slice(None))[1]
        print(f"{law:20}{e[16:]:12}n{n:4} bias end {read(slice(None))[0]:.3f} 99% {np.quantile(B[:,0],.99):.3f}; with .25 added {read(slice(None),.25)[0]:.5f} away {read(slice(None),.25*np.sign(r.standardized_bias))[0]:.5f} | SE upper x313 {X.loc[c].scaled_se_ratio_upper:.3f} change {se:.3f} spread {q:.3f}+-{Z*B[:,1].std():.3f} now {X.loc[c].scaled_se_ratio_upper*se/q:.3f} | lower {r.all_draw_ci_lower:.4f} less {net:.3f}")
