"""Out-of-sample error of the probe: counts of the 65 rerun keys that the probe cleared, read in full by the rerun."""
import pandas as pd,numpy as np,json
D='/home/user/wt/tests/canonical/few_cluster_longitudinal_msm/'
r=pd.read_csv('/home/user/cleverly-beta-plans/rows/X54/diag/l3-rerun/raises.csv'); r['key']=r.family+'_'+r.kind.str[4:]+'-'+r.design
R=set(json.load(open(D+'property-run.json'))['rerun']['configurations'])
n=pd.read_pickle('/tmp/ck/new.pkl'); pp=pd.read_csv(D+'properties.csv',usecols=['cell','role','gated_decision']); pp=pp[pp.role=='positive']; pp.index=pp.cell.str.replace('__t_reference',''); n['cov_red']=pp.gated_decision.reindex(n.index)=='fail'; n['any']=n.cov_red|(n.gated_decision=='fail'); q=n[n.conf.isin(R)].copy(); q['entry']=q.key.map(r.set_index('key').entry); print('no entry',q.entry.isna().sum())
q['cleared']=q.j>=q.entry
g=q.groupby(['cleared','key','j']).agg(cells=('rel','size'),red=('any','sum'),cov=('cov_red','sum')).reset_index()
print(g.groupby('cleared').agg(counts=('j','size'),redcounts=('red',lambda s:(s>0).sum()),cells=('cells','sum'),red=('red','sum'),cov=('cov','sum')).to_string()); print(g[g.cleared&(g.red>0)].to_string())
print('withheld share, cleared cells'); w=q[q.cleared]; s=w.withheld_draws/w.decision_look; print(s.describe(percentiles=[.5,.9,.99]).to_string())
# coverage margin of the retained passes
p=pd.read_csv(D+'properties.csv',usecols=['cell','role','coverage_bound','all_draw_coverage']); p=p[p.role=='positive']; p['cell']=p.cell.str.replace('__t_reference',''); p=p.set_index('cell')
f=pd.read_csv(D+'point-floors.csv'); F=dict(zip(f.family+'_'+f.kind.str[4:]+'-'+f.design,f.floor)); n['floor']=n.key.map(F)
a=n[(~n.conf.isin(R))&(n.j>=n.floor)&(n.gated_decision=='pass')].join(p[['coverage_bound','all_draw_coverage']]); a['mar']=a.coverage_bound-.9; a['pool']=a.withheld_draws/a.decision_look
for t in (.001,.002,.005,.01): print('retained passes with coverage margin <',t,(a.mar<t).sum(),'keys',a[a.mar<t].key.nunique(),'at floor',((a.mar<t)&(a.j==a.floor)).sum())
z=a[a.j==a.floor].sort_values('mar')[['j','decision_look','decision_lost','mar','all_draw_coverage','pool']]; print(z.head(12).round(4).to_string())
# control ratio margin with no lost fit
a['m2']=1.2-a.se_ratio_bound; print('SE-ratio margin'); print(a[a.j==a.floor].m2.describe(percentiles=[.001,.01,.05]).round(3).to_string())
