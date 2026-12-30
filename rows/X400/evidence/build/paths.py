"""Check first fits, saved data, refits and bootstrap name checks at varied inputs."""
import warnings
from unittest.mock import patch
from itertools import product
import numpy as np
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.estimators import TMLE, AdaptiveIPTW
from cleverly.estimators.serialize import loads,dumps
from cleverly.interventions import Shift, Static, FittedPolicy
from cleverly.exceptions import DataError, CapabilityError, MethodConfigurationError
from cleverly.longitudinal.data import LongitudinalData
from tests.unit import test_parameter_owners as t, test_point_tuned_caps as pol, test_fitted_policy as fp
warnings.simplefilter("ignore")
count=0
errors=[]
def refused(label,run,*args,**kwargs):
    global count
    try:
        run(*args,**kwargs)
    except DataError as err:
        if "Duplicate" in str(err):
            count+=1
            return
        raise
    raise AssertionError(label+" accepted")
def paths(label,bad,data,raw,cols,bootstrap=None,retarget=None):
    with patch.object(LogisticRegression,"fit",side_effect=AssertionError("late g")),patch.object(LinearRegression,"fit",side_effect=AssertionError("late Q")),patch.object(pol.tuned_module,"fit_tuner",side_effect=AssertionError("late tuner")):
        start=count
        for run in (bad._planned_fits,bad.fit):
            refused(label,run,raw,**cols)
        for run in (bad._planned_refit,bad.refit):
            refused(label,run,data,random_state=bad.random_state)
        if bootstrap:
            refused(label,bad._bootstrap_point_estimates,data,None,bootstrap)
        if retarget:
            refused(label,bad.retarget,data,retarget,estimands=("ey_regime",))
        print(label,count-start,"early errors")
def check(label,fn):
    try: fn()
    except (DataError,CapabilityError,MethodConfigurationError) as e:
        print(label,"earlier refusal",type(e).__name__,str(e)[:180])
    except Exception as e:
        import traceback
        print(label,"error",type(e).__name__,str(e)[:150],traceback.extract_tb(e.__traceback__)[-1].name)
        errors.append(label)
for cls in (TMLE,AdaptiveIPTW):
    for cluster,weighted,missing in product([0,1],repeat=3):
        tag=f"{cls.__name__} strata {cluster=} {weighted=} {missing=}"
        def point():
            df=t._frame()
            df["g"]=np.arange(len(df))//3
            df["w"]=1+.2*df.S
            cols=dict(treatment="a",outcome="y",covariates=["x","S"],strata=["S"])
            if cluster: cols["id"]="g"
            if weighted: cols["weights"]="w"
            if missing:
                df.loc[::9,"y"]=np.nan
                df["d"]=df.y.notna().astype(int)
                cols["delta"]="d"
            options=dict(interventions=[Static(1,name="a"),Static(0,name="a][S=1")],cross_fit=False,random_state=1,simultaneous=False,missingness_learner=LogisticRegression(),treatment_learner=LogisticRegression())
            options.update(dict(outcome_learner=LogisticRegression()) if cls is TMLE else dict(reduced_outcome_learner=LinearRegression()))
            contrast=cls(estimands=("ate_regime",),**options).fit(df,**cols).single()
            saved=loads(dumps(contrast))
            assert list(saved.estimates)==list(contrast.estimates)
            bad=cls(estimands=("ey_regime",),**options)
            paths(tag,bad,saved.data,df,cols,("ey_regime",),saved.nuisance)
        check(tag,point)
for cls in (t.StructuralNestedMean,t.BlipProjection):
    for cluster,weighted in product([0,1],repeat=2):
        tag=f"{cls.__name__} {cluster=} {weighted=}"
        def nodes():
            df=t._frame()
            df["A"]=np.where(df.a,"b:c","a")
            df["A:b"]=np.where(df.S,"c","a")
            df["g"]=np.arange(len(df))//3
            df["w"]=1+.2*df.S
            cols=dict(treatment=("A","A:b"),outcome="y",baseline=("x",))
            if cluster: cols["id"]="g"
            if weighted: cols["weights"]="w"
            data=LongitudinalData.from_frame(df,**cols)
            bad=cls(n_folds=10,learner_folds=2,random_state=17,simultaneous=False,
                outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression())
            paths(tag,bad,data,df,cols)
        check(tag,nodes)
for fitted,strata,mode in product([False,True],[False,True],["plain","weight","cluster","missing"]):
    tag=f"policy {fitted=} {strata=} {mode}"
    def policies():
        df=pol.lawp.sample(1500,11).assign(S=np.arange(1500)%2,g=np.arange(1500)//3,w=1.+np.arange(1500)%3*.1)
        cols=dict(pol.COLUMNS)
        if strata: cols.update(covariates=["W","S"],strata=["S"])
        if mode=="weight": cols["weights"]="w"
        if mode=="cluster": cols["id"]="g"
        if mode=="missing":
            df.loc[::9,"Y"]=np.nan
            df["d"]=df.Y.notna().astype(int)
            cols["delta"]="d"
        first=FittedPolicy("tuned",fit=fp._median_shift,target="fold_average") if fitted else pol._policies("fold_average")[0]
        def model(name):
            return TMLE(policies=[first,Shift(0.,cap=None,name=name)],n_folds=5,**pol._settings(missingness_learner=LogisticRegression()))
        clean=model("safe").fit(df,**cols).single()
        saved=loads(dumps(clean))
        replay=saved.estimator.refit(saved.data,random_state=saved.estimator.random_state)
        assert list(saved.estimates)==list(replay.estimates)
        label="tuned"+(", stratum caps" if strata and not fitted else "")+", fold average"
        for clash in ([label,"tuned [fold 1]"]+([label+"][S=1"] if strata else [])):
            paths(tag+" "+clash,model(clash),saved.data,df,cols)
    check(tag,policies)
for mode in ("plain","weight","cluster","missing"):
    def population():
        df=pol.lawp.sample(1500,11).assign(S=np.arange(1500)%2,g=np.arange(1500)//3,w=1.+np.arange(1500)%3*.1)
        cols=dict(pol.COLUMNS,covariates=["W","S"],strata=["S"])
        if mode=="weight": cols["weights"]="w"
        if mode=="cluster": cols["id"]="g"
        if mode=="missing":
            df.loc[::9,"Y"]=np.nan
            df["d"]=df.Y.notna().astype(int)
            cols["delta"]="d"
        def model(name):
            return TMLE(policies=[pol._policies("population")[0],Shift(0.,cap=None,name=name)],cross_fit=False,**pol._settings(missingness_learner=LogisticRegression()))
        clean=model("safe").fit(df,**cols).single()
        saved=loads(dumps(clean))
        replay=saved.estimator.refit(saved.data,random_state=saved.estimator.random_state)
        assert list(saved.estimates)==list(replay.estimates)
        paths("population "+mode,model("tuned, stratum caps"),saved.data,df,cols,("ey_policy",))
    check("population "+mode,population)
for label in ("natural","x|natural mediator"):
    def mediation():
        data=t.med._data("no_z")
        model=t.med.MediationTMLE(functional="incremental",interventions=[t.med.Incremental(2.,name="x"),t.med.Incremental(.5,name=label)],cross_fit=False,random_state=17,**t.med.oracle_learners(""))
        paths("med "+label,model,data,data,{})
    check("med "+label,mediation)
for cause in ("b, c","b vs a, c"):
    def exact():
        saved=loads(dumps(t.exact._fit(arms=("a","a, b"),cause_names=("c","d"))))
        model=t.exact.ContinuousSurvivalTMLE([.5,1.],restricted_horizons=(1.5,),arms={"a":0,"a, b":1},causes={1:"c",2:cause},cross_fit=False,random_state=0,n_bootstrap=2)
        paths("exact "+cause,model,saved.data,t.exact._sample(),dict(time="time",event="event",treatment="Z",baseline=["X3"]))
    check("exact "+cause,exact)
print("early errors",count,"unexpected",errors)
assert not errors
