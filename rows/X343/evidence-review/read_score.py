"""Tables from score.py. usage: read_score.py <csv> [...]"""
import sys,pandas as pd,numpy as np
t=pd.concat([pd.read_csv(f) for f in sys.argv[1:]]); print('errors',t.err.notna().sum() if 'err' in t else 0,'not shown today',(~t.shown.astype(bool)).sum()); t=t[t.shown.astype(bool)]
q=lambda d:f"{len(d)}: {d['cov'].mean():.3f}" if len(d) else '0'
for l,d in t.groupby('law'):
    print(f"\n{l}: today {q(d)}; high share of loading {d.high.mean():.3f}, of noise {d.om.mean():.3f}; probe and exact decide apart {int(((d.old>.1)!=(d.m0>.1)).sum())}; weights {d.Hmin.min():.2f} to {d.Hmax.max():.2f}; supported among 'both' {(d.label[d.case=='both']=='supported').mean():.2f}")
    for m in [c for c in d if c[0]=='m']:
        w=d[m]>.1; print(f"  {m}: withheld {q(d[w])}; kept {q(d[~w])};",'; '.join(f"{c} {int((w&(d.case==c)).sum())} of {int((d.case==c).sum())}" for c in('both','one arm','varies')))
    print('  coverage by case',{c:q(d[d.case==c]) for c in('both','one arm','varies')})
