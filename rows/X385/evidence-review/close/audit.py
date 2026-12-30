from pathlib import Path
exec(Path('scratch/floors.py').read_text().split('stats=')[0])
from cleverly.msm import MSM
from cleverly import _inference_status as S
H=D.FAMILIES[0]
d=law.DESIGNS_BY_NAME['k1_l2_censored_end']
def draw(d,j,s):
    return law.draw(d,j,'equal40',D.draw_seed(d.name,'equal40',j,s,'property'))
s=next(i for i in range(1000) if 'r' in mask(d,6,i))
r,dropped=D.fit_draw(d,draw(d,6,s),6,H,'known')
print('screen',s,dropped,[(k,e.supplies_inference) for k,e in r.estimates.items() if 'rule' in k])
def design(l,t,h):
    w=np.asarray(h['W1'])
    z=np.ones_like(w)
    return np.c_[z*(l=='rule'),z*(l=='never'),z*(l=='always'),
                 w*(l=='never'),w*(l=='always')]
msm=MSM(design=design,terms=tuple('rnabc'),
        link='identity',design_kind='known')
only=tuple(r.name for r in law.regimens(d) if r.name not in ('rule','never','always'))
S.LONGITUDINAL_ESTIMAND_FLOORS=dict(F)
S.LONGITUDINAL_ESTIMAND_FLOORS[H,d.package,'rule_mean']=40
for i in range(20):
    x=draw(d,15,i)
    fits=[D.subject(d,15,H,'estimated',exclude=only,reference=None,msm=m).fit(
        x,id=law.ID,**law.columns(d)) for m in (None,msm)]
    if i==0: print(fits[1].estimand_floor_reasons)
    if fits[1].estimand_floors['msm_regimen[r]']<40:
        print('retained',i)
        for r,k in zip(fits,['ey_regimen[rule]','msm_regimen[r]']):
            e=r.estimates[k]
            print(k,r.estimand_floors[k],round(float(e.psi),7),e.supplies_inference,e.inference)
        break
d=law.DESIGNS_BY_NAME['k3_l3_none_survival']
exec(Path('scratch/floors.py').read_text().split('stats=')[0].replace(
    'if t not in d.horizons()', 'if t!=3'))
print('last cumulative',np.cumsum(['r' in mask(d,39,i) for i in range(3000)])[999::1000])
import csv
for name in ['designs','msm']:
    root=Path('tmle/tests/canonical/few_cluster_longitudinal_'+name)
    with (root/'property-not-decided.csv').open() as f:
        rows=list()
        n=above=0
        for r in csv.DictReader(f):
            fit,key,what=r['cell'].split('-',2)
            family=next(h for h in D.FAMILIES if fit.startswith(h))
            k='msm_'+fit.split('_')[-1] if name=='msm' else next(
                e.kind for e in D.estimands(key) if e.name==what.split('__')[0])
            j=int(what.split('__j')[-1])
            n+=1
            above+=int(j>=F[family,law.DESIGNS_BY_NAME[key].package,k])
        print(name,n,above)
