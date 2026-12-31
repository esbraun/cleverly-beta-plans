"""Check the page highlights against the raw collected rows."""
from pathlib import Path
import pandas as pd
from scipy.stats import binomtest
out=[]
for slug in ['correlated-contrast-interval','hazard-time-varying-multinode']:
    root=Path('../base/tests/canonical')/slug.replace('-','_')
    page=(Path('docs/technical-reference/method-evidence')/(slug+'.md')).read_text(encoding='utf8')
    d=pd.read_parquet(root/'details.parquet')
    def check(text):
        print(text,flush=True)
        assert text in page
        out.append(text)
    d['hit']=(d.lo<=d.truth)&(d.hi>=d.truth)
    if slug.startswith('correlated'):
        p=pd.read_parquet(root/'replicates.parquet')
        for name in ('two_stochastic','half_hidden','none_hidden','policy_pair'):
            a=d[d.cell==name]
            first=p.loc[p.scenario==name,'covered'].mean()
            subset='No conditional check' if name=='two_stochastic' else f'{a.loc[~a.flag,"hit"].mean():.5f}'
            check(f'| `{name}` | {first:.5f} | {a.hit.mean():.5f} | {subset} |')
        x=d[d.cell=='thin_tilt'].hit
        low,high=binomtest(int(x.sum()),len(x)).proportion_ci(.99)
        check(f'{x.mean():.4f}')
        check(f'{low:.4f} to {high:.4f}')
        check(f'{d.loc[d.cell=="primary","hit"].mean():.5f}')
        assert d.loc[d.cell=='empty_side','lost'].sum()==7
    else:
        for cell,title,limit in [('multinode_rule','Rule',1.50),('multinode_policy','Policy',1.35),('crossfit_policy','Cross-fitted policy',1.40)]:
            b=d[d.cell==cell]
            assert len(b)==15600
            s=b[b.label=='supported']
            sd=b.estimate.std()
            check(f'| {title} | {b.flag.mean():.0%} | {b.hit.mean():.3f} | {s.hit.mean():.3f} | {len(s):,} | {(b.reported/b.se).mean():.3f} ({limit:.2f}) | {b.reported.mean()/sd:.3f} fail | {b.se.mean()/sd:.3f} pass |')
        b=d[d.cell=='simultaneous_coverage']
        s=b[b.label=='supported']
        check(f'{b.shown.mean():.3f} of all draws and {s.shown.mean():.3f} of the {len(s):,} bands')
        check(f'{d.loc[d.cell=="multinode_contrast","hit"].mean():.5f}')
Path(__file__).with_suffix('.txt').write_text('\n'.join(out)+'\n',newline='\n')
