"""Same 96 configurations as cost3.py, against the CPU time recorded by the runners; main and guard, 2 draws each."""
import random,csv,time,sys,pandas as pd,warnings
warnings.simplefilter("ignore")
import guard as G
from oracle import M,D,law
from tests.studies.few_cluster_longitudinal_looks import stream_of
t=pd.read_csv("/tmp/r/t/timing.csv"); rate={(r.design,r.sizes,int(r.clusters),r.fit):(r.cpu_seconds/r.replicates,r.replicates) for r in t.itertuples()}
S=random.Random(380).sample(sorted(rate),96); tot=[0,0,0]
for guard in (0,1):
    G.install(G.correct if guard else G.REAL)
    for q in S[:2]+S:
        d,z,j,f=q; spec=law.DESIGNS_BY_NAME[d]
        for i in range(2):
            s=time.process_time()
            try: M.fit_rows(f,spec,z,j,i,law.draw(spec,j,D.STEP_LAWS.get(z,z),D.draw_seed(d,z,j,i,stream_of(q[:3]),M.SEED),latent='step' if z in D.STEP_LAWS else 'scaled'),requested=8000)
            except Exception as e: pass
            tot[guard]+=(time.process_time()-s)/2
tot[2]=sum(rate[q][0] for q in S)
print("main",tot[0],"guard",tot[1],"recorded",tot[2],"expected total at recorded stops",sum(a*b for a,b in rate.values())/3600)
