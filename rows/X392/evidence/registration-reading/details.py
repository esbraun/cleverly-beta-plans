from schema import *
import numpy as np, warnings, re, ast
from scipy.stats import norm
warnings.filterwarnings('ignore',category=pd.errors.Pandas4Warning)
p=read(d,'properties','cell role se_ratio_ci_lower se_ratio_ci_upper shown_ci_lower shown_ci_upper requested_draws replicates failed_replicates withheld_draws passed clusters all_draw_coverage all_draw_ci_lower all_draw_ci_upper'.split())
p=p[p.role=='positive'].copy()
p.index=p.cell.str.rsplit('__',n=1).str[0]
r=p[p.index.str.contains('projection_log_ratio')&~p.passed]
avail=((8000-r.replicates+r.withheld_draws)>240)&(r.shown_ci_lower<=.95)&(r.shown_ci_upper>=.95)&(r.se_ratio_ci_lower<=1)&(r.se_ratio_ci_upper>=1)
print('availability',sum(avail),r[avail].index.tolist(),sum(r.shown_ci_lower<=.95),r.shown_ci_lower.min())
print('lost+withheld',r.failed_replicates.sum(),r.withheld_draws.sum(),r.withheld_draws.min(),r.withheld_draws.max())
print('lowest',r.all_draw_coverage.idxmin())
print('known red',r.index.str.contains('known').sum())
print('clusters 9',r[r.clusters==9][['cell','all_draw_coverage','all_draw_ci_lower','all_draw_ci_upper']].to_string(index=False))
print('W1 J9 pass',p[p.index.str.contains(r'in_sample_known-projection_log_ratio.*W1.*unequal_share__j9')].to_string(index=False))
m=pd.read_parquet(d/'property-moments.parquet',use_threads=False).groupby('cell').sum().loc[p.index]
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
print('terms',p[ex].index.str.split('-').str[2].str.split('__').str[0].value_counts().to_dict(),e[ex].idxmax())
print('delta in heavy',((end-p.se_ratio_ci_upper).abs().gt(.005)&(k>20)).sum())
print('max failures',r.failed_replicates.max())
a=read(d,'property-failure-accounting')
a=a[a.cell.str.contains('projection_log_ratio')&~a.gate_passed].drop_duplicates('cell')
print('new bad',a.groupby(['role','reason']).size())
print('diagnosis prop',17763/19200,17701/19200)
for z in (b,d):
    t=read(z,'property-timing')
    print(t[t.option=='projection_log_ratio'].lost.sum())
    u=json.loads((z/'manifest.json').read_bytes())
    print('subject',u['generated_with']['subject']['cleverly_commit'])
    if 'composite' in u:
        c=u['composite']
        print('history diffs',[f for f,h in c['baseline']['history'].items() if hashlib.sha256((b/f).read_bytes()).hexdigest()!=h])
        print('combine',c['analysis']['source']==c['replacement'],c['replacement']['modules']==u['study_module_sha256'])
        print('nested source',str(c['replacement']['baseline'])[:150])
        assert hashlib.sha256((d/'manifest.json').read_bytes()).hexdigest() in (d.parent/'recorded-before.md').read_text(encoding='utf8')

