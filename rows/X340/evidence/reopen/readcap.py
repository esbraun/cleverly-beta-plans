import pandas as pd,glob,numpy as np,sys
pd.set_option('display.width',250); pd.set_option('display.max_columns',50); out=[]
for f in sorted(glob.glob('/tmp/ev/cap/*_a.parquet'))+sorted(glob.glob('/tmp/ev/capadv/*.parquet'))+sorted(glob.glob('/tmp/ev/capfc/*.parquet')):
    d=pd.read_parquet(f); fc='capfc' in f
    for e,g in d.groupby('est'):
        b=g.R<.95
        if b.mean()<.02: continue
        nm=f.split('/')[-1][:-8]
        r=dict(cell=nm[:24],est=e[:21],n=len(g),cov=g['cov'].mean(),open=g.open.mean(),r0=(g.R==0).mean(),cap10=g.cap.quantile(.1),cap50=g.cap.median(),cap90=g.cap.quantile(.9))
        def s(m): return f"{m.mean():.2f}:{g[m]['cov'].mean():.3f}/{g[m].open.mean():.3f}" if m.any() else '0'
        r['old5']=s(g['clip']<=.05); r['R']=s(~b)
        for c in (.2,.329,.5): r[f'R&cap{c}']=s(~(b&(g.cap>=c)))
        r['capmax.329']=s(~(b&(g.capmax>=.329)))
        if 'z' in g: r['max.329|z2']=s(~(b&((g.capmax>=.329)|(g.z>=2))))
        r['cap only']=s(g.cap<.329)
        out.append(r)
print(pd.DataFrame(out).round(3).to_string(index=False))
