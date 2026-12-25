"""The gates and timing of the low-count rerun: python rerun-gates.py RAISES.csv OUTDIR

Run from a cleverly-tmle checkout. RAISES.csv has family, design (law name), kind, measured, entry.
Every cell stays declared. All but the affected counts are deferred, so they hold no configuration
open and do not run.
"""
import sys; from pathlib import Path; import pandas as pd
D=Path('tests/canonical/few_cluster_longitudinal_msm'); out=Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True)
r=pd.read_csv(sys.argv[1]); g=pd.read_csv(D/'pilot-gates.csv.gz'); t=pd.read_csv(D/'pilot-timing.csv')
def key(f): return f.fit.str.replace('_estimated','').str.replace('_known','')+'-'+f.design
ladder=sorted(g.clusters.unique()); want=set()
for x in r.itertuples():
    link=x.kind.removeprefix('msm_')
    top=min([c for c in ladder if c>x.entry] or [max(ladder)])  # one count past the entry
    want|={(f'{x.family}_{link}-{x.design}',c) for c in ladder if x.measured<=c<=top}
hit=pd.Series([a in want for a in zip(key(g),g.clusters)],index=g.index)
g['deferred']=g.gated&~hit; g.to_csv(out/'gates.csv.gz',index=False,compression={'method':'gzip','mtime':0})
th=pd.Series([a in want for a in zip(key(t),t.clusters)],index=t.index); t['share']=th.astype(float); t.to_csv(out/'timing.csv',index=False)
cost=(t.cpu_seconds/t.replicates*t.share*8000)
print(int((hit&g.gated).sum()),'cells in',int(th.sum()),'configurations; at the 8,000-draw cap',round(cost.sum()/3600,1),'CPU-h; largest key',round(cost.groupby([t.design,t.sizes,t.clusters]).sum().max()/3600,1))
