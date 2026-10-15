import warnings; warnings.simplefilter("ignore")
import numpy as np
from cleverly.longitudinal import ParametricGFormula, DynamicRegimen
from cleverly.learners import GLM
from tests.studies import canonical_parametric_gformula as s, parametric_gformula_laws as laws
G=laws.G4
def rule(t):
    return lambda h: 0.5*np.asarray(h[f"L{t}"],float)
# closed form: mean A_t = 0.5*mean L_t
means={}
for v in G.variables:
    base=float(v.intercept)+sum(c*means[p] for p,c in v.coef.items())
    means[v.name]=0.5*base if v.role=="treatment" else base
truth=means["Y"]
est=[]
for r in range(20):
    f=G.sample(4000, 9000+r)
    m=ParametricGFormula({"rd":DynamicRegimen("rd",tuple(rule(t) for t in (1,2,3)),rule_kind="known")},
        n_draws=10, covariate_types=s.COVARIATE_TYPES["G4"], treatment_learner=GLM(), random_state=r).fit(f, **G.fit_columns(continuous_treatment=True))
    e=m["ey_regimen[rd]"]; est.append((e.psi,e.std_error))
est=np.array(est); print("truth",truth,"mean",est[:,0].mean(),"sd",est[:,0].std(ddof=1),"meanSE",est[:,1].mean(), m.inference_status)
