import glob, pandas as pd, numpy as np
d={}
for f in glob.glob('/tmp/claude-0/x83/r_*.csv'):
    sc,m=f.split('/')[-1][2:-6].rsplit('_',1)
    d.setdefault((sc,m),[]).append(pd.read_csv(f))
res={k:pd.concat(v) for k,v in d.items()}
for (sc,m),x in sorted(res.items()):
    x=x[x.est!='error']
    for e,g in x.groupby('est'):
        b=(g.psi-g.truth); sd=g.psi.std()
        cov=((g.psi-1.96*g.se<=g.truth)&(g.truth<=g.psi+1.96*g.se)).mean()
        print(f"{sc:18s} {m:8s} {e:4s} R={len(g)} stdbias={b.mean()/sd:+.3f}±{1/np.sqrt(len(g)):.3f} SEratio={g.se.mean()/sd:.3f} cov={cov:.3f} sec={g.sec.mean():.1f}")
# paired
for sc in sorted({k[0] for k in res}):
    ms=[m for (s,m) in res if s==sc]
    if 'insample' not in ms: continue
    base=res[(sc,'insample')].set_index(['rep','est'])
    for m in ms:
        if m=='insample': continue
        o=res[(sc,m)].set_index(['rep','est']); j=o.join(base,rsuffix='_is',how='inner')
        for e,g in j.groupby(level='est'):
            dlt=(g.psi-g.psi_is)/g.psi_is.std()
            print(f"paired {sc} {m}-insample {e}: {dlt.mean():+.4f}±{dlt.std()/np.sqrt(len(dlt)):.4f} SD")
    if 'pooled' in ms and 'nested' in ms:
        a=res[(sc,'pooled')].set_index(['rep','est']); o=res[(sc,'nested')].set_index(['rep','est']); j=a.join(o,rsuffix='_n',how='inner')
        for e,g in j.groupby(level='est'):
            dlt=(g.psi-g.psi_n)/g.psi.std(); print(f"paired {sc} pooled-nested {e}: {dlt.mean():+.4f}±{dlt.std()/np.sqrt(len(dlt)):.4f} SD")
