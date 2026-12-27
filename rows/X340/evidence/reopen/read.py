import pandas as pd,glob,numpy as np
pd.set_option('display.width',250); out=[]
for f in sorted(glob.glob('/tmp/ev/out/*_a.parquet'))+sorted(glob.glob('/tmp/ev/fc/*.parquet')):
    d=pd.read_parquet(f); fc='/fc/' in f
    if 'fit' in d: d['est']=d.kind
    for e,g in d.groupby('est'):
        old=g['clip']>.05; b=g.R<.95
        if b.mean()<.02: continue
        rules={'none':old|True, 'old':~old,'R':~b}
        for c in (1.5,2,2.5): rules[f'z{c}']=~(b&((g.z>c)|old))
        r=dict(cell=f.split('/')[-1][:-10],est=e,n=len(g),cov=g['cov'].mean(),open=g.open.mean() if 'open' in g else np.nan,z0=(g.R==0).mean(),medR=g.R[b].median(),medz=g.z[b].median())
        for k,s in rules.items():
            if k=='none': continue
            r[k]=f"{s.mean():.2f}:{g[s]['cov'].mean():.3f}" + (f"/{g[s].open.mean():.3f}" if 'open' in g else '')
        out.append(r)
print(pd.DataFrame(out).round(3).to_string(index=False))
