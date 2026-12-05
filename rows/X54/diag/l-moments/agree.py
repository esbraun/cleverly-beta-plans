import sys, time, numpy as np, pandas as pd
from tests.studies import few_cluster_moments as fm
d=f'tests/canonical/{sys.argv[1]}/'
t=time.time()
import glob
files=sorted(glob.glob(d+'property-replicates*.parquet'))
rows=pd.concat([pd.read_parquet(f) for f in files])
rows=rows[rows.property=='few_cluster_reference']
arms=('t_reference','iid_t_control')
m=fm.from_rows(rows,arms=arms)
m=fm.combine([m],blocks=False)
print('moments',len(m),time.time()-t)
props=pd.read_csv(d+'properties.csv')
props=props[props.property=='few_cluster_reference']
pos=props[props.cell.str.endswith('__t_reference')]; pos=pos.set_index(pos.cell.str.rsplit('__',n=1).str[0])
ctl=props[props.cell.str.endswith('__iid_t_control')]; ctl=ctl.set_index(ctl.cell.str.rsplit('__',n=1).str[0])
out=[]
for r in m.to_dict('records'):
    c=r['cell']; se=fm.se_ratio(r,0.99); pr=fm.paired_ratio(r,0.99); b=fm.bias_reading(r,margin=0.25,level=0.99)
    p=pos.loc[c]; q=ctl.loc[c]
    out.append(dict(cell=c,se_up=se.high,se_up_b=p.se_ratio_ci_upper,se_lo=se.low,se_lo_b=p.se_ratio_ci_lower,
      pr_up=pr.high,pr_up_b=q.paired_se_ratio_ci_upper,bias=b['bias'],bias_b=p.bias,blo=b['bias_ci_lower'],blo_b=p.bias_ci_lower,
      eq=b['bias_equivalent'],eq_b=p.bias_equivalent, cov=r['hits__t_reference'], n=r['present']))
o=pd.DataFrame(out)
for a in ['se_up','se_lo','pr_up','bias','blo']:
    dlt=(o[a]-o[a+'_b']).abs(); print(a, 'max|d|',dlt.max(),'p99',dlt.quantile(.99), 'n>0.01',(dlt>0.01).sum())
print('eq mismatch',(o.eq!=o.eq_b).sum(), 'of',len(o))
# verdict disagreement clause1 / clause2
c1=(o.pr_up<0.80)!=(o.pr_up_b<0.80); c2=(o.se_up<=1.20)!=(o.se_up_b<=1.20)
print('clause1 flips',c1.sum(),'clause2 flips',c2.sum())
print(o.loc[c1|c2,['cell','pr_up','pr_up_b','se_up','se_up_b']].to_string())
print(o.eq_b.dtype, o.eq_b.head(3).tolist())
bad=(o.se_up-o.se_up_b).abs()>0.01
pd.set_option('display.width',250)
print(o.loc[bad|((o.pr_up-o.pr_up_b).abs()>0.01),['cell','se_lo','se_lo_b','se_up','se_up_b','pr_up','pr_up_b','n']].to_string())
k=o.se_up_b<1.5; print('se_up within 1.5: max', (o.se_up-o.se_up_b)[k].abs().max(), k.sum())
k=o.pr_up_b<1.5; print('pr_up within 1.5: max', (o.pr_up-o.pr_up_b)[k].abs().max(), k.sum())
k=o.se_up_b<1.25; print('se_up within 1.25: max', (o.se_up-o.se_up_b)[k].abs().max(), k.sum())
k=o.pr_up_b<1.0; print('pr_up within 1.0: max', (o.pr_up-o.pr_up_b)[k].abs().max(), k.sum())
