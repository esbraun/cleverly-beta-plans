"""Run once on each checkout with the probes directory on PYTHONPATH."""
import contextlib,io,hashlib,warnings,runpy,json
from pathlib import Path
import numpy as np,pandas as pd
from scipy.special import expit
from visible import CTMLE,ParametricOutcome,ParametricMechanism as M,frame
from cleverly.estimators import _oat_stack as st
from cleverly.estimators.serialize import loads,dumps
from tests.studies import oat_per_arm_laws as laws
from tests.studies import oat_parametric_quadrature as two,oat_multi_arm_quadrature as three
from sklearn.pipeline import make_pipeline
from sklearn.base import clone

def digest(*values):
    out=hashlib.sha256()
    for v in values:
        if isinstance(v,str): out.update(v.encode())
        else:
            a=np.asarray(v)
            out.update(str((a.dtype,a.shape)).encode()+a.tobytes())
    return out.hexdigest()

def snapshot(r):
    fields=[]
    for name,e in r.estimates.items():
        fields.extend([name,e.psi,e.ci,str(e.inference),str(e.support.label),str(e.support.row)])
        if e.influence_curve is not None: fields.append(e.influence_curve)
    for i in range(len(r.repeats)):
        stack=st.fitted_stack(r,draw=i)
        fields.extend([stack.theta,stack.problem.targeted(stack.theta),
            st.corrected_curves(stack.problem,stack.theta).curves,stack.shipped])
    return digest(*fields)

out={}
def check(key,d,cv=False,reps=1,arms=2,weighted=False,**opts):
    roles={}
    names=('ey0','ey1','ate','rr','or') if arms==2 else ('ey','ate')
    if key.startswith('bounded'): names=('ey0','ey1','ate')
    if weighted:
        d=d.assign(wt=np.linspace(.4,1.6,len(d)))
        roles['weights']='wt'
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        try:
            r=CTMLE(strategy='oat',outcome_learner=ParametricOutcome(arm_columns=arms-1),
                treatment_learner=M(),cross_fit=cv,n_folds=5,repeats=reps,simultaneous=False,
                estimands=names,random_state=0,**opts).fit(d,outcome='Y',treatment='A',**roles).single()
        except Exception as exc:
            out[key]=[type(exc).__name__,str(exc)[:50]]
            return
        snap=snapshot(r)
        assert snap==snapshot(loads(dumps(r)))
        out[key]=[snap,digest(*[x.category.__name__+str(x.message) for x in w]),
                  [e.inference for e in r.estimates.values()]]
        if key.startswith('binary'):
            x,y=r['ey0'].psi,r['ey1'].psi
            np.testing.assert_allclose([r[k].psi for k in ('ate','rr','or')],[y-x,y/x,y*(1-x)/(x*(1-y))],rtol=1e-12)
            assert all(np.all(np.isfinite(r[k].ci)) for k in ('ate','rr','or'))
            print(key,[r[k].psi for k in ('ate','rr','or')],r['ate'].inference)

if __name__=="__main__":
    for i in range(10):
        g=np.random.default_rng(i)
        x=g.normal(size=4000)
        a=g.binomial(1,expit(x))
        check('binary'+str(i),pd.DataFrame(dict(X=x,A=a,Y=g.binomial(1,expit(-4+.1*x+.2*a)))))
    for cv,reps in [(False,1),(True,1),(True,3)]:
        for n,law in [(2,laws.BINARY_ACTIVE),(3,laws.THREE_ARM_ACTIVE)]:
            for weighted in (False,True):
                check(str((cv,reps,n,weighted)),law.sample(1500,71)[0],cv,reps,n,weighted)
        check('scaled'+str((cv,reps)),frame(0,1,0),cv,reps,q_bounds=(0.,1.))
    class Child(M): pass
    for learner in (M(),Child(),make_pipeline(M())):
        f=clone(learner).fit(expit(x[:,None]),a)
        out[type(learner).__name__]=[digest(f.predict_proba(expit(x[:,None])))]
    for mod,pop in [(two,two.population_fit(two.BINARY_ACTIVE,nodes=8)),(three,three.population_fit(three.THREE_ARM_ACTIVE,*three.hermite_nodes(8)))]:
        out[mod.__name__]=[digest(pop.theta,mod.arm_curves(pop),mod.shipped_curves(pop),mod.closed_form_curves(pop),mod.kappa(pop))]
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf):
        runpy.run_path(str(Path(__file__).parents[2]/'probes/n379b.py'))
    for line in buf.getvalue().splitlines():
        if not line.startswith('mechanism True'):
            out[' '.join(line.split()[:2])]=[digest(line)]
    print(json.dumps(out,sort_keys=True))
