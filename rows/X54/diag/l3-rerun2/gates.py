"""Gates and timing of the second rerun: python gates.py OUTDIR, from the root of the cleverly-tmle branch."""
import sys, json; from pathlib import Path; import pandas as pd
D=Path('tests/canonical/few_cluster_longitudinal_msm'); out=Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
g=pd.read_csv(D/'pilot-gates.csv.gz'); t=pd.read_csv(D/'pilot-timing.csv'); f=pd.read_csv(D/'point-floors.csv')
done=set(json.loads((D/'property-run.json').read_text())['rerun']['configurations'])
floor={(a.family+'_'+a.kind.removeprefix('msm_'),a.design):a.floor for a in f.itertuples()}
def want(x):
    fl=pd.Series([floor[k] for k in zip(x.fit.str.replace('_estimated','').str.replace('_known',''),x.design)],index=x.index)
    name=x.fit+'-'+x.design+'__'+x.sizes+'__j'+x.clusters.astype(str)
    return (fl<40)&(x.clusters>=fl)&~name.isin(done)
hit=want(g); th=want(t); print('declared deferred among them',int((g.deferred&hit&g.gated).sum()) if 'deferred' in g else 'n/a')
g['deferred']=g.gated&~hit; g.to_csv(out/'gates.csv.gz',index=False,compression={'method':'gzip','mtime':0})
ran=t.merge(pd.read_csv(D/'property-timing.csv')[['fit','design','sizes','clusters','replicates']],on=['fit','design','sizes','clusters'],how='left',suffixes=('','_ran')).replicates_ran
t['share']=(th*ran.fillna(8000)/8000).to_numpy(); t.to_csv(out/'timing.csv',index=False)  # the share of the cap that the first run used
cost=t.cpu_seconds/t.replicates*t.share*8000
print(int((hit&g.gated).sum()),'cells in',int(th.sum()),'configurations; at the cap',round(cost.sum()/3600,1),'CPU-h; largest key',round(cost.groupby([t.design,t.sizes,t.clusters]).sum().max()/3600,1),'keys',t[th].groupby(['design','sizes','clusters']).ngroups)
