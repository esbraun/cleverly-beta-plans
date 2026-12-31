from schema import *
import warnings,numpy as np
from scipy.stats import beta
warnings.filterwarnings('ignore',category=pd.errors.Pandas4Warning)
x=read(Path('tmle/tests/diagnostics/x313_later_code'),'reading').set_index('cell')
f=read(b,'properties','cell role all_draw_coverage all_draw_ci_lower paired_se_ratio_ci_upper paired_positive_se_ratio_ci_upper'.split())
def side(role):
    g=f[f.role==role]
    return g.set_index(g.cell.str.rsplit('__',n=1).str[0]).loc[x.index]
p,c=side('positive'),side('control')
print('max differences',abs(x.committed_coverage-p.all_draw_coverage).max(),abs(x.committed_control_ratio_upper-c.paired_se_ratio_ci_upper).max())
print('draws',x.draws.value_counts(),x.paired.value_counts())
h=(x.coverage*x.draws).round()
own=beta.ppf(.005,h,x.draws+1-h)
old=p.all_draw_ci_lower-(x.hits_lost-x.hits_gained).clip(lower=0)/x.paired
lower=np.where(x.draws==8000,own,np.maximum(own,old))-x.x343_hits_lost/x.x343_draws.clip(lower=1)
upper=np.where(x.draws==8000,x.own_se_ratio_upper,np.fmin(x.own_se_ratio_upper,x.scaled_se_ratio_upper))
print(x.isna().sum().to_dict()); print('screen',lower.min(),upper.max(),c.paired_positive_se_ratio_ci_upper.max(),x.loc[x.control_gated,'control_ratio_upper'].max(),x.loc[x.control_gated,'committed_control_ratio_upper'].max())
print('failures',sum(lower<.90),sum(upper>1.20),sum(x.control_gated&(x.control_ratio_upper>=.80)))
print('min x359',read(Path('tmle/tests/diagnostics/x359_projection'),'reading').nsmallest(1,'lower').to_dict('records'))
a=read(d,'property-failure-accounting')
assert a.bound.eq(.01).all()
print('accounting',len(a),a.cell.nunique(),a.groupby('cell').gate_passed.nunique().max())
print('rate delta',abs(a.rate-a.failed/a.requested).max())
print('failed leg vs gate',sum(a.groupby('cell').leg_passed.all()!=a.groupby('cell').gate_passed.first()))
f=read(d,'property-failures')
print('not reported',f[f['class']=='NotReported'].call.value_counts())
print(f.loc[~f.message.str.contains('GLM|NotReported|Jacobian')].message.str[:82].value_counts())

