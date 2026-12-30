"""Compact tables of pilot uncertainty, including every directional test."""
from pathlib import Path
import pandas as pd
from scipy.stats import beta,fisher_exact
E=Path(__file__).resolve().parent
df=pd.read_csv(E/'extension-rates.csv')
tests=pd.read_csv(E/'extension-comparison.csv')
lines=['# Coverage and directional misses','',
       'Each entry is a percentage followed by its exact two-sided 99% limits. Below and above locate the truth relative to the interval. A loss misses both tails and coverage. Fisher p compares old with new, two-sided.','']
for (cell,name),g in df.groupby(['cell','name'],sort=False):
    lines+=['## '+cell+' / '+name,'','| Measure | Old | New | Joined | Fisher p |','|---|---|---|---|---|']
    for metric,h in g.groupby('metric',sort=False):
        p=tests.query('cell==@cell and name==@name and metric==@metric').fisher.item()
        s=' | '.join(f'{r.p*100:.3f} ({r.lo*100:.3f}–{r.hi*100:.3f})' for r in h.itertuples())
        lines.append(f'| {metric} | {s} | {p:.5f} |')
    lines.append('')
    (E/'extension-limits.md').write_text('\n'.join(lines),encoding='utf8',newline='\n')
# Read overrun as a separate sensitivity, never replacing the retained pilot.
k='double_robustness-both_wrong'
a=pd.read_parquet(E/(k+'.parquet'))
b=pd.read_parquet(E/('extension-'+k+'.parquet'))
x=pd.read_parquet(E/'extension-overrun.parquet')
assert x.rep.is_unique and not set(x.rep)&set(b.rep) and x.lost.sum()==0
for phase,d in [('additional',x),('all new',pd.concat([b,x])),('all joined',pd.concat([a,b,x]))]:
    lines+=['## '+phase+' / both wrong','','| Measure | Hits | Total | Percent (99% limits) |','|---|---|---|---|']
    for field,z in [('coverage',d.covered),('below',d.covered.eq(0)&d.estimate.gt(d.truth)),('above',d.covered.eq(0)&d.estimate.lt(d.truth))]:
        h=z.sum()
        n=len(d)
        lo=beta.ppf(.005,h,n-h+1) if h else 0
        hi=beta.ppf(.995,h+1,n-h) if h<n else 1
        lines.append(f'| {field} | {h} | {n} | {100*h/n:.3f} ({100*lo:.3f}–{100*hi:.3f}) |')
    lines.append('')
(E/'extension-limits.md').write_text('\n'.join(lines),encoding='utf8',newline='\n')
