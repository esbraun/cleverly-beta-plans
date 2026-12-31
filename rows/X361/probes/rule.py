"""In-memory routing experiment. Import before a probe, never from library code."""
from screen import M, DRTMLE, np, reduced
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler, SplineTransformer
from cleverly import _support as S
from cleverly.learners import GLM
from cleverly.targets import resolve_estimands
from cleverly._design_width import design_columns
from cleverly.estimators.composite import missing_data_route
from cleverly.data.known_mechanism import divides_by_declaration
from cleverly.exceptions import CapabilityError, DataError
from cleverly.data.known_mechanism import moved_known_values_refusal
from dataclasses import replace
from tests.studies.canonical_drtmle import ColumnLogistic

def declare():
    # Stand in for width declarations on the study reductions only.
    for c in [M.L.CubicLeastSquares,M.L.CubicLogistic]:
        c.cleverly_design_columns=lambda self,p:3
    ColumnLogistic.cleverly_design_columns=lambda self,p:p if self.columns is None else len(self.columns)

def simple(z,p):
    try:
        if not S.donsker(z): return False
        if type(z) is Pipeline:
            *steps,(_,last)=z.steps
            if len(steps)>1 or type(last) not in S._parametric_classes(): return False
            if steps:
                tr=steps[0][1]
                if type(tr) not in (StandardScaler,PolynomialFeatures,SplineTransformer): return False
                if type(tr) is PolynomialFeatures and (type(tr.degree) is not int or not 1<=tr.degree<=3): return False
                if type(tr) is SplineTransformer and (type(tr.knots) is not str or tr.knots not in ('uniform','quantile') or
                        type(tr.degree) is not int or type(tr.n_knots) is not int or
                        not 0<=tr.degree<=3 or not 2<=tr.n_knots<=5): return False
        elif type(z) not in S._parametric_classes():
            if type(z).__dict__.get('cleverly_learner_family') not in ('parametric','donsker'): return False
            if 'cleverly_design_columns' not in type(z).__dict__: return False
            if type(z.cleverly_design_columns(p)) is not int: return False
        final=last if type(z) is Pipeline else z
        if type(final) is GLM and (type(final.interactions) is not int or final.interactions not in (1,2)): return False
        d=design_columns(z,p)
        return not d.lower_bound and d.total<=3
    except Exception:
        return False

def flexible(s,d):
    if not s.guard or s.effect_modification is not None or missing_data_route(s,d)!='complete':
        return ()
    if not d.has_arms or not set(resolve_estimands(s.estimands,d.family,d.n_arms))-{'ey_obs'}: return ()
    bi=s.reduction=='bivariate'
    slots=[('qr',s.reduced_outcome_learner,s.outcome_learner,1),
           ('gr1',s.reduced_treatment_learner,s.treatment_learner,1+int(bi))]
    if not bi: slots.append(('gr2',s.reduced_mechanism_residual_learner,s.outcome_learner,1))
    return tuple(k for k,v,f,p in slots if not simple(f if v is None else v,p))

old=DRTMLE.guard_in_force
def guard(s,d):
    if divides_by_declaration(d) and flexible(s,d): return ()
    return old(s,d)

before=S.classify
def classify(s,d,*a,**kw):
    answer=before(s,d,*a,**kw)
    if isinstance(s,DRTMLE) and flexible(s,d) and not divides_by_declaration(d):
        # Reuse an always-read reason list only in this experiment.
        return replace(answer,density_gaps=(*answer.density_gaps,'Flexible reduction.'))
    return answer

orig=S._in_sample_learners
def used(s,d):
    if isinstance(s,DRTMLE) and divides_by_declaration(d) and flexible(s,d):
        return S._point_nuisance_learners(s,d)
    return orig(s,d)

solve=DRTMLE._retarget_detailed
def retarget(s,d,n,*a,**kw):
    if divides_by_declaration(d) and flexible(s,d):
        if n.reduced is not None or n.inner is not None: raise DataError('changed route')
        b=kw.get('g_bounds')
        if b is not None and np.any(n.propensity.truncate(b).units): raise CapabilityError.from_refusal(moved_known_values_refusal(int(n.propensity.truncate(b).units.sum()),b,d.known_treatment.values))
    return solve(s,d,n,*a,**kw)

check=DRTMLE._check_drtmle
def checked(s,d,*a,**kw):
    check(s,d,*a,**kw)
    if divides_by_declaration(d) and flexible(s,d) and set(s.estimands or ('ate',))!={'ey_obs'}:
        for arm in d.arm_codes:
            if not np.any((d.treatment==arm)&(d.weights>0)):
                raise DataError('No positive-weight row in arm '+str(arm))

def install():
    DRTMLE._check_drtmle=checked
    declare()
    DRTMLE.guard_in_force=guard
    DRTMLE._retarget_detailed=retarget
    S.classify=classify
    S._in_sample_learners=used
