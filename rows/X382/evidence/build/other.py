"""Additional controls including actual Fay refits and attack inputs without patches."""
from pathlib import Path
import sys,os,hashlib,json,pickle,warnings
import cleverly
from cleverly import provenance
from datetime import datetime
class Fixed(datetime):
    @classmethod
    def now(cls,tz=None):
        return cls(2026,12,30,tzinfo=tz)
provenance.datetime=Fixed
assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd()/'src')
here=Path(__file__).resolve().parent
tree=Path.cwd().name
review=here.parents[1]/'evidence-review'
src=(review/'simple.py').read_text(encoding='utf8')
exec(src.split('mods=')[0]+src[src.index('LR,OLS='):src.index('def run(')])
from tests.unit import test_replicate_weights_longitudinal as rw
from cleverly.longitudinal import LongitudinalData
from cleverly.data.replicates import ReplicateDesign
def digest(r):
    nums=[(k,e.psi,e.plugin_std_error,e.plugin_interval,e.inference,e.support.label,
          (e.std_error,e.ci,e.pvalue) if e.supplies_inference else None) for k,e in r.estimates.items()]
    return hashlib.sha256(pickle.dumps(nums,protocol=5)).hexdigest()
controls={}
d,design=rw._brr_frame()
for name in design.columns:
    d[name]=.5*(d[name]+d.wt)
    assert d[name].min()>0
design=ReplicateDesign(columns=design.columns,type='Fay',rho=.5,strata='st')
data=LongitudinalData.from_frame(d,replicates=design,**rw.KW)
original=LTMLE.refit
def record(self,data,*a,**kw):
    assert data.weights.min()>0
    r=original(self,data,*a,**kw)
    controls['refit'+str(len(controls))]=digest(r)
    return r
LTMLE.refit=record
try:
    fit=rw._fit(rw._glm_ltmle(replicate_variance='refit'),data)
finally:
    LTMLE.refit=original
assert len(controls)==len(design.columns)
controls['Fay']=digest(fit)
for cls in LTMLE,SDR:
    for folds in 1,5:
        for weighted in True,False:
            k=dict(kw,weights='wt' if weighted else None)
            r=cls(ab,msm=msm(),n_folds=folds,simultaneous=False,**L).fit(t.sample(7).assign(wt=lambda x:1+x.W),**k)
            controls[str((cls.__name__,folds,weighted))]=digest(r)
print('controls',len(controls),flush=True)
answers={}
def go(name,d,k,F):
    for nm,f in F.items():
        out=[]
        for fr in [d,d[d.wt>0].reset_index(drop=True)]:
            try:
                r=f().fit(fr,**k)
                out.append([[n,e.inference,e.support.label,e.node is not None,e.supplies_inference,e.psi] for n,e in r.estimates.items()])
            except Exception as e:
                out.append([[type(e).__name__,str(e)[:90],None]])
        answers[name+' '+nm]=out
        if tree=='tmle':assert [v[:-1] for v in out[0]]==[v[:-1] for v in out[1]],(name,nm,out)
attack=(review/'attack.py').read_text(encoding='utf8')
exec(attack[attack.index('def F('):])
assert len(answers)==36
(here/(tree+'-other.json')).write_text(json.dumps([controls,answers])+'\n',newline='\n')
print('attack cases',len(answers))
if tree=='tmle':
    old,base=json.loads((here/'base-other.json').read_text())
    assert controls==old
    print('all controls bit-identical')
    for k,v in answers.items():
        assert [e[0] for e in v[0]]==[e[0] for e in base[k][0]]
        if v[0][0][-1] is None: print('same refusal',k);continue
        delta=max(abs(x[-1]-y[-1]) for x,y in zip(v[0],base[k][0]))
        print(k,delta)
        assert delta<1e-10
