from pathlib import Path
import hashlib,json,subprocess,warnings
import numpy as np
import pandas as pd
from scipy.stats import beta,norm
import pyarrow.parquet as pq
warnings.simplefilter('ignore',pd.errors.Pandas4Warning)
root=Path('tmle/tests')
d=root/'canonical/few_cluster_point_estimands'
b=Path('before')
def read(folder,file,cols=None):
    return pd.read_csv(folder/(file+'.csv'),usecols=cols.split() if cols else None,float_precision='round_trip')
def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
old=subprocess.check_output(['git','-C','tmle','show','87f12b08:tests/canonical/few_cluster_point_estimands/manifest.json'])
new=(d/'manifest.json').read_bytes()
log=(d/'run.log').read_text()
for buf in (old,new):
    h=hashlib.sha256(buf).hexdigest()
    print(h)
    assert h in log
assert h in (d.parent/'recorded-before.md').read_text(encoding='utf8')
x,y=map(json.loads,(old,new))
def changes(x,y,p=''):
    for k in sorted(x.keys()|y.keys()):
        if k not in x or k not in y: print('added/removed',p+k)
        elif x[k]!=y[k]:
            if isinstance(x[k],dict): changes(x[k],y[k],p+k+'.')
            else: print('changed',p+k)
changes(x,y)
assert x['sha256']==y['sha256']
for f,h in y['sha256'].items(): assert digest(d/f)==h
c=y['composite']
assert c['analysis']['source']==c['replacement']
assert json.loads((b/'manifest.json').read_bytes())==c['baseline']['manifest']
print('artifacts, selection',len(y['sha256']),len(c['selection']))
for z in [b,d]:
    timing=read(z,'property-timing')
    keys=timing[timing.option=='projection_log_ratio']
    print('keys, ratio, draws, laws, range, CPU hours total and ratio',len(timing),len(keys),keys.replicates.unique(),timing.law.nunique(),timing.clusters.min(),timing.clusters.max(),timing.cpu_seconds.sum()/3600,keys.cpu_seconds.sum()/3600)
    print(read(z,'point-floors').query("kind in ('log_crr_projection','ate')").to_string(index=False))
    s=read(z,'properties','cell role passed property_passed clusters requested_draws shown_draws withheld_draws all_draw_coverage shown_coverage all_draw_ci_lower all_draw_ci_upper shown_ci_lower shown_ci_upper se_ratio_ci_lower se_ratio_ci_upper bias_equivalent paired_se_ratio paired_se_ratio_ci_upper')
    p=s[s.role=='positive'].copy()
    p.index=p.cell.str.rsplit('__',n=1).str[0]
    r=p[p.index.str.contains('-projection_log_ratio-')].copy()
    r['family']=np.where(r.cell.str.contains('stacked'),'stacked','in sample')
    r['law']=r.cell.str.split('__').str[1]
    r['slope']=r.cell.str.contains('W1')
    r['share']=r.withheld_draws/r.requested_draws
    red=r[~r.passed]
    print('positive, red',len(r),len(red))
    print(r[r.slope&r.cell.str.contains('_known-')&r.clusters.isin([9,10,15])].groupby(['family','clusters']).all_draw_coverage.mean())
for family,entry in [('in sample',9),('stacked',10)]:
    a=r[r.family==family]
    g=a[~a.passed]
    up=a[a.clusters>=entry]
    print(family,len(a),len(g),g.clusters.value_counts().to_dict(),g.slope.sum())
    print(g[['all_draw_coverage','shown_coverage','share']].agg(['min','max']).to_string(float_format=lambda v:f'{v:.8f}'))
    print('entry, passing, total, lower, max share',entry,up.passed.sum(),len(up),up.all_draw_ci_lower.min(),up.share.max())
    assert up.passed.all()
print('reds',red.all_draw_ci_upper.max(),(red.all_draw_ci_lower<.9).sum(),red.bias_equivalent.sum(),((red.se_ratio_ci_lower<=1)&(red.se_ratio_ci_upper>=1)).sum(),((red.shown_ci_lower<=.95)&(red.shown_ci_upper>=.95)).sum())
diag=root/'diagnostics'
u=read(diag/'x392_withheld_intervals','reading')
assert set(zip(u.law,u.clusters))==set(zip(red.law,red.clusters))
assert not u.duplicated(['fit','law','clusters','estimand']).any()
print('fresh',len(u),u[['law','clusters']].drop_duplicates().shape,u.draws.value_counts().to_dict(),u.standardized_bias.abs().max())
print(u.groupby(u.fit.str.endswith('known')).sum(numeric_only=True).T)
assert (u.withheld_since_record==u.of_few_deciding_units).all()
assert (u.shown_before-u.lost_by_x392+u.gained_by_x392==u.shown_after).all()
print('fresh red means',u[u.red].filter(regex='^hits').div(u[u.red].draws,axis=0).mean())
for name in ('x313_later_code','x359_projection'):
    t=read(diag/name,'reading')
    print(name,len(t),t.stands.sum(),t.draws.min(),t.draws.max())
    if name.startswith('x313'):
        for a in (t,t[~t.cell.str.contains('projection_log_ratio')]):
            print('cells, fits, losses, draws, max',len(a),a.cell.str.replace(r'^([^-]+-[^-]+)-.*?__',r'\1__',regex=True).nunique(),a.x343_hits_lost.sum(),a.x343_draws.sum(),a.x343_hits_lost.max())
f=read(d,'property-failures')
print(len(f),f['class'].value_counts(),f[f['class']=='NotReported'].call.value_counts())
a=read(d,'property-failure-accounting')
bad=a[~a.gate_passed].drop_duplicates('cell')
print('accounting',len(a),a.bound.unique(),len(bad),bad.cell.str.rsplit('__',n=1).str[0].nunique(),(bad.rate>bad.bound).sum(),red.cell.isin(bad.cell).sum())
print('properties',s.passed.value_counts(),s.role.value_counts())
print('moments',pq.ParquetFile(d/'property-moments.parquet').schema.names)
print('audit',pq.ParquetFile(d/'property-audit-rows.parquet').schema.names)

moment_cols='cell present hits__t_reference shown__t_reference np pd1 pd2 pd3 pd4 pe1 pe2 pe3 pe4 ps1 ps2 pse1 pse2'.split()
m=pd.read_parquet(d/'property-moments.parquet',columns=moment_cols,use_threads=False).groupby('cell').sum().loc[p.index]
g=m.loc[r.index]
h,n=g.hits__t_reference,g.shown__t_reference
for col,v in dict(shown_draws=n,withheld_draws=g.present-n,all_draw_coverage=h/8000,shown_coverage=h/n,all_draw_ci_lower=beta.ppf(.005,h,8001-h),all_draw_ci_upper=beta.ppf(.995,h+1,8000-h)).items():
    np.testing.assert_allclose(r[col],v,rtol=1e-10)
print('moment checks',len(g))
n=m.np
def central(prefix):
    x,y,z,w=[m[prefix+str(i)]/n for i in range(1,5)]
    return x,y-x*x,(w-4*x*z+6*x*x*y-3*x**4)/(y-x*x)**2
_,_,k=central('pd')
x,v,e=central('pe')
u=m.ps1/n
cv=(m.pse2-2*x*m.pse1)/n+x*x*u-u*v
var=m.ps2/n/u**2-1+(e-1)/4-cv/u/v
end=u/(v*n/(n-1))**.5*np.exp(norm.ppf(.995)*(var/n)**.5)
ex=((end-p.se_ratio_ci_upper).abs()>.005)&(k<=20)
print('delta',ex.sum(),e[ex].max(),p[ex].clusters.unique(),p[ex].index.str.split('-').str[2].str.split('__').str[0].value_counts().to_dict())
pilot=read(d,'pilot-clause-one')
print('licensed',pilot[(pilot.kind=='log_crr_projection')&pilot.licensed].groupby(['family','estimand']).law.agg(list).to_dict())
print('pilot mismatches',(pilot.licensed!=(pilot.worst_ratio<=.70)).sum())
q=s[s.role=='control']
print('point below .8, upper not',((q.paired_se_ratio<.8)&(q.paired_se_ratio_ci_upper>=.8)&~q.passed).sum())
z=pd.read_parquet(d/'replicates.parquet',columns=['estimate','truth','ci_lower','ci_upper','n'],use_threads=False)
err=z.estimate-z.truth
print('primary',len(z),z.n.unique(),err.mean()/err.std(),((z.ci_lower<=z.truth)&(z.ci_upper>=z.truth)).sum())
from scipy.stats import t
shown=smaller=above=hits=alt=0
fold=[]
for batch in pq.ParquetFile(d/'property-audit-rows.parquet').iter_batches(columns=['estimate_cell','trigger','reference_df','truth','estimate','std_error'],batch_size=32768,use_threads=False):
    w=batch.to_pandas(use_threads=False)
    w=w[w.trigger.isna()]
    j=w.estimate_cell.str.rsplit('__j',n=1).str[1].astype(int)
    above+=(w.reference_df>j-2+1e-8).sum()
    fold.extend(w.loc[w.estimate_cell.str.contains('tmle_fold_evaluated_known-plain-ate__equal10__j10$',regex=True),'reference_df'].tolist())
    a=w[w.estimate_cell.str.contains('projection_log_ratio')]
    j=j.loc[a.index]
    shown+=len(a)
    smaller+=(a.reference_df<j-2-1e-8).sum()
    z=(a.estimate-a.truth).abs()/a.std_error
    hits+=(z<=t.ppf(.975,a.reference_df)).sum()
    alt+=(z<=t.ppf(.975,j-2)).sum()
print('df above J-2',above,'fold equal10 J10 ate',len(fold),set(fold),'ratio shown, smaller, hits, alt',shown,smaller,hits,alt)
from collections import Counter
owners=c['analysis']['owners']
print('owner counts',len(owners),Counter(owners['few_cluster_reference/'+cell][1] for cell in red.cell))
print('entries',len(c['analysis']['entries']),[(k,v) for k,v in c['analysis']['entries'].items() if k.endswith('/log_crr_projection')])
assert y['generated_with']==c['baseline']['manifest']['generated_with']
assert y['study_module_sha256']==c['baseline']['manifest']['study_module_sha256']
print('roles',s[s.role.isin(['positive','control'])].passed.value_counts().to_dict())
print('delta by option',p[ex].index.str.split('-').str[1].value_counts().to_dict())
print('failure classes',f.message.str[:38].value_counts().head(12))
print('missing reported estimates',f[f['class']=='NotReported'].message.value_counts().to_dict())
print('controls with ratio <.80, upper >=.80, failing',q[(q.paired_se_ratio<.8)&(q.paired_se_ratio_ci_upper>=.8)&~q.passed][['cell','paired_se_ratio','paired_se_ratio_ci_upper']].head(1).to_string(index=False))
print('primary equivalence and summary rows',len(read(d,'equivalence')),len(read(d,'summary')))
print("coverage exact max tie",max(round(v*8000) for v in red.all_draw_coverage),f'{red.all_draw_coverage.max():.3f}')

