from pathlib import Path
import pandas as pd
from decimal import Decimal, ROUND_HALF_UP
import cleverly
from tests.studies.canonical_mtp_policy_variance import regime_contrast
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
d=Path('../base/tests/canonical/mtp_policy_variance')
p=pd.read_parquet(d/'property-replicates.parquet')
x=pd.read_parquet(d/'details.parquet')
a=pd.read_parquet(d/'replicates.parquet')
g=pd.read_csv(d/'gates.csv').set_index('cell')
out=[]
for k,b in x.groupby('cell'):
    f=p[p.cell==k].set_index('replicate').loc[b.rep]
    assert (f.estimate.to_numpy()==b.estimate).all() and (f.std_error.to_numpy()==b.se).all()
    shown=b.truth.between(b.lo,b.hi)
    base=b.truth.between(b.lower,b.upper)
    sub=~b.flag if k.startswith('pricing_ltmle') else b.label=='supported'
    assert b.flag.mean()==g.at[k+'__flag_share','value'] or abs(b.flag.mean()-g.at[k+'__flag_share','value'])<1e-15
    out.append(f'{k} n={len(b)} flagged={b.flag.sum()} shown={shown.mean()} selected={sub.sum()} coverage={shown[sub].mean()} unflagged={shown[~b.flag].mean()} length={(b.reported/b.se).mean()} normal={f.covered.mean()} no addition (asymmetric)={base.mean()} SE/SD={f.std_error.mean()/f.estimate.std()}')
    if k+'__length' in g.index:
        for suffix,value in [('reported',shown.mean()),('length',(b.reported/b.se).mean()),('unflagged' if k.startswith('pricing_ltmle') else 'supported',shown[sub].mean())]:
            assert abs(g.at[k+'__'+suffix,'value']-value)<1e-14
out.append(regime_contrast(a,p).to_string(index=False))
for k in ['performance-tests','properties','old-properties']:
    f=pd.read_csv(d/(k+'.csv'))
    if 'cell' in f:
        if k.startswith('old'):f=f[~f.passed]
        else:f=f[f.cell.str.endswith(('__option','__wald'))]
    out.append(f[[col for col in 'scenario estimand cell coverage coverage_ci_lower coverage_ci_upper se_ratio se_ratio_ci_lower se_ratio_ci_upper q1_coverage reading follow_up_trigger passed'.split() if col in f]].round(5).to_string(index=False))
    if k=='performance-tests':out.append(f'max abs bias {f.standardized_bias.abs().max()} min coverage {f.coverage.min()}')
print(*out,sep='\n')
Path(__file__).with_suffix('.txt').write_text('\n'.join(out)+'\n',newline='\n')
