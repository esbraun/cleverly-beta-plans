from schema import *
import numpy as np, warnings
from scipy.stats import beta
warnings.filterwarnings('ignore',category=pd.errors.Pandas4Warning)
def props(z):
    s=read(z,'properties','cell role clusters passed all_draw_coverage all_draw_ci_lower shown_coverage withheld_draws failed_replicates shown_draws paired_se_ratio_ci_upper paired_positive_se_ratio_ci_upper withheld_by_trigger'.split())
    return s[s.cell.str.contains('projection_log_ratio')].set_index('cell')
u,v=props(b),props(d)
assert u.index.equals(v.index)
for role in ('positive','control'):
    ix=v.role==role
    print(role,pd.crosstab(u.passed[ix],v.passed[ix]))
    if role=='control':
        print('turn red',v[ix&u.passed&~v.passed].index.tolist())
        print('recover',v[ix&~u.passed&v.passed].index.tolist())
ix=(v.role=='positive')&~v.passed
x=v[ix]
print('worst all',x.loc[x.all_draw_coverage.idxmin()].to_dict())
print('new withdrawals', (x.withheld_draws-u.loc[ix,'withheld_draws']).agg(['min','max','sum']))
print('kept misses',sum(x.shown_draws-x.all_draw_coverage*8000))
print('withheld+lost',sum(x.withheld_draws+x.failed_replicates))
print('threshold',[(i,beta.ppf(.005,i,8001-i)) for i in (7268,7269)])
m=pd.read_parquet(d/'property-moments.parquet',columns=['cell','block','present','hits__t_reference','shown__t_reference'],use_threads=False)
print('audit totals',m[(m.block==0)&m.cell.str.contains('projection_log_ratio')].iloc[:,2:].sum())
print('lowest 9+',v[(v.clusters>=9)&(v.role=='positive')].all_draw_ci_lower.min())
for z in (u,v):
    print(z[(z.role=='positive')&(z.clusters>=9)].withheld_draws.idxmax())

print('shown coverage change',(x.shown_coverage-u.loc[ix,'shown_coverage']).describe())
print('diagnostic standardized to earlier availability',(x.shown_coverage*u.loc[ix,'shown_draws']/8000).min())
for z in (u,v):
    print('j15 controls',z.loc[z.index.str.contains('intercept.*__equal10__j15__iid_t_control'),['paired_se_ratio_ci_upper','paired_positive_se_ratio_ci_upper','passed']].to_string())
    print('fourteen controls',sum(~z.passed & (z.role=='control') & (z.paired_positive_se_ratio_ci_upper>1.2)))
