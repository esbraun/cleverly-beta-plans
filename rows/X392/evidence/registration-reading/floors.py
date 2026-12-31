from schema import *
import numpy as np, warnings, re
from tests.studies import few_cluster_point_estimands as study
from cleverly import _inference_status as status
warnings.filterwarnings('ignore',category=pd.errors.Pandas4Warning)
decl=study.declared_cells()
decl.index=decl.fit+'-'+decl.option+'-'+decl.estimand+'__'+decl.law+'__j'+decl.clusters.astype(str)
decl['family']=decl.fit.map(study.family_of)
first=read(d,'point-floors-registered').set_index(['family','kind'])
last=read(d,'point-floors').set_index(['family','kind'])
entry=pd.concat([first.floor,last.floor],axis=1).max(axis=1)
for key in entry.index:entry[key]=max(entry[key],entry[(key[0],'ate')])
site=Path('tmle/docs/technical-reference/method-evidence')
page=(site/'few-cluster-point-estimands.md').read_text(encoding='utf8')
ledger=(site/'red-cells.md').read_text(encoding='utf8')
for l in page.split('"none (40)"')[0].splitlines():
    if not l.startswith('| `'):continue
    cells=[s.strip() for s in l.split('|')[1:-1]]
    k=cells[0].split('`')[1]
    for family,value in zip(['tmle_in_sample','tmle_stacked','tmle_fold_evaluated','drtmle_known'],cells[1:],strict=True):
        assert value==str(entry.get((family,k),'none (40)')),(k,family,value)
assert last.unowned.sum()==0
for (family,kind),x in last.iterrows():
    match=[l for l in ledger.splitlines() if 'few-cluster-point-estimands.md)' in l and f'`key/{family}/{kind}`' in l]
    if x.reds:
        assert len(match)==1 and f'| {x.reds} cell' in match[0] and f'floor {x.floor} ' in match[0] and 'X54-estimand-floor' in match[0],match
    else:assert not match
print('ledger',len(last),sum(last.reds>0),last.reds.sum())
print('first reds',first.reds.sum())
print('steps',study.CLAUSE_ONE_TERMINAL)
for z in (b,d):
    s=read(z,'properties','role cell passed all_draw_coverage se_ratio_ci_upper paired_se_ratio_ci_upper'.split())
    q=s[s.role=='positive'].copy()
    q.index=q.cell.str.rsplit('__',n=1).str[0]
    q=q.join(decl,how='outer')
    assert len(q)==22680 and q.kind.notna().all()
    q['entry']=[entry[k] for k in zip(q.family,q.kind)]
    a=q[q.clusters>=q.entry]
    print('up',len(a),a.passed.sum(),a.all_draw_coverage.agg(['min','median','max']).to_dict())
    print('ATE',a[(a.kind=='ate')&(a.clusters<=10)].all_draw_coverage.agg(['min','max']).to_dict())
    print(q[(q.kind=='ate')&(q.law=='unequal_share')&(q.family=='tmle_in_sample')&(q.clusters<9)].all_draw_coverage.agg(['min','max']).to_dict())
    old=q[(q.family=='drtmle_known')&(((q.kind.isin(['rr','par']))&(q.clusters==9))|((q.kind=='arms3_mean')&(q.clusters==10))|((q.kind=='stratum_arm_mean')&(q.clusters==15)))]
    print(old.all_draw_coverage.agg(['min','max']).to_dict(),old[old.se_ratio_ci_upper>1.2].se_ratio_ci_upper.agg(['min','max']).to_dict())
    slope=q[(q.family=='tmle_stacked')&(q.fit=='tmle_stacked_known')&(q.option=='projection_log_ratio')&(q.clusters==10)&(q.estimand.str.contains('W1'))]
    print('slope',len(slope),(slope.all_draw_coverage*8000).sum())
    print('ratio triggers',q[q.option=='projection_log_ratio'].groupby('family').passed.sum())
for j in [0,1241]:
    frame,_=study.draw_scenario(study.SCENARIO,100,j)
    print('primary',j,len(frame),frame.groupby('A').Y.agg(['sum','size']))

