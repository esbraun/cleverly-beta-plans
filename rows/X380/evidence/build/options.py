"""First fits, saved fits, replay and bootstrap with point design options."""
from itertools import product
from pathlib import Path
import warnings,hashlib
import cleverly
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
from cleverly.msm import MSM
from cleverly.estimators.serialize import dumps, loads
from cleverly.sensitivity import truncation_curve
from tests.unit.test_projection_deciding_units import draw,ROWS
from cleverly.bases import Linear,Modifiers
from tests.unit.test_replicate_projection_fits import EffectModification
from cleverly.inference import _projection_leverage as L
from cleverly.exceptions import CleverlyError
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
warnings.simplefilter("ignore")
frame=draw(tuple(range(0,ROWS,3)))
frame["wt"]=np.linspace(.5,1.5,ROWS)
frame["stratum"]=np.arange(ROWS)//2%2
frame["seen"]=(np.arange(ROWS)%7!=0).astype(int)
for kind in ('msm','conditional'):
    spec=({'msm':MSM.linear(modifiers=('X',))} if kind=='msm' else {'effect_modification':EffectModification(Linear(['X']),Modifiers(['X']),'difference')})
    for bits in product((0,1),repeat=4):
        data=frame.copy()
        roles=dict(zip(('strata','id','weights','delta'),('stratum','C','wt','seen')))
        roles={k:v for (k,v),bit in zip(roles.items(),bits) if bit}
        if bits[-1]:data.loc[data.seen==0,"Y"]=np.nan
        numbers=[]
        print(kind,''.join(map(str,bits)),end=' ')
        for boot in (0,3):
            stage='bootstrap' if boot else 'fit'
            try:
                engine=TMLE(**spec,outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),missingness_learner=LogisticRegression(),cross_fit=not (kind=="msm" and bits[-1]),n_folds=2,q_bounds=(-12.,14.),random_state=380,n_jobs=1,n_bootstrap=boot,simultaneous=False)
                fit=engine.fit(data,outcome='Y',treatment='A',covariates=['W','V','X','stratum'],**roles).single()
                stage='load'
                loaded=loads(dumps(fit))
                for k,v in fit.estimates.items():
                    numbers.append((k,float(v.psi).hex(),float(v.plugin_std_error).hex(),tuple(map(float.hex,map(float,v.ci))) if v.supplies_inference else (),str(v.inference),str(v.support.label)))
                    e=loaded.estimates[k]
                    assert (e.psi,e.inference,e.support)==(v.psi,v.inference,v.support)
                    if v.supplies_inference:assert (e.std_error,e.ci)==(v.std_error,v.ci)
                stage='replay'
                if not boot:
                    out=truncation_curve(loaded)
                    assert out.is_fitted_bound.any()
                print("ok",end=" ")
            except (CleverlyError,ValueError) as error:
                print(stage,type(error).__name__,str(error)[:90],end=' ')
        print(hashlib.sha256(repr(numbers).encode()).hexdigest(),flush=True)
