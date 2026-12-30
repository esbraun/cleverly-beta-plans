from unittest.mock import patch
from reproduce import make, f, cols, warnings, name, LinearRegression, LogisticRegression
from oracle import clash
from cleverly.longitudinal.estimator import _SequentialEstimator as Base
from tests.unit import test_arm_leverage_compositions as point
from tests.unit import test_continuous_longitudinal as panel
from cleverly.estimators._estimand_kinds import _codes_read
from types import SimpleNamespace

warnings.simplefilter("ignore")
def report(action):
    try:
        answer=action()
        print("returned",type(answer).__name__)
    except Exception as err:
        print(type(err).__name__,str(err)[:190])

for label in ("a][S=1","a][S=9"):
    model=point.TMLE(**(point.FAST_KWARGS | dict(interventions=[point.Static(1,name="a"),
          point.Static(0,name=label)],estimands=("ey_regime",))))
    kwargs=dict(outcome="y",treatment="a",covariates=["x","S"],strata=["S"])
    report(lambda:model._planned_fits(point._sparse_stratum(),**kwargs))
    report(lambda:print(list(model.fit(point._sparse_stratum(),**kwargs).single().estimates)))
labels=("a","b vs c","a vs b","c")
data=SimpleNamespace(arm_codes=range(4),arm_label=lambda k:labels[k])
print(_codes_read("ate[a vs b vs c]",data,{}))
df=panel.simulate_ct(300,1)
print(df.columns,panel.CT_COLUMNS)
grid=panel.ContinuousLongitudinalTMLE([10.,20.],regimens={"a":0,"a, b":1},reference="a",
        causes={1:"c",2:"b, c"},cross_fit=False,random_state=0,**panel.COX)
report(lambda:grid._planned_fits(df,**panel.CT_COLUMNS))
report(lambda:grid.fit(df,**panel.CT_COLUMNS))

original=Base._reference
def checked(self,regimens):
    ref=original(self,regimens)
    if self.restricted_horizons and clash([r.label for r in regimens],ref.label):
        raise ValueError("collision")
    return ref
base=make("safe vs label").fit(f,**cols)
print("safe refit",make("safe vs label").refit(base.data).rmst("safe vs label",2).psi)
with patch.object(Base,"_reference",checked), patch.object(LinearRegression,"fit") as a, patch.object(LogisticRegression,"fit") as b:
    for df in (f,f.dropna().assign(Y1=0,Y2=0)):
        for run in (make()._planned_fits,make().fit):
            report(lambda:run(df,**cols))
    for run in (make()._planned_refit,make().refit):
        report(lambda:run(base.data))
    print("calls",a.call_count,b.call_count)
for t in (1,4):
    report(lambda:make("ok",restricted_horizons=(t,))._planned_fits(f,**cols))
r=make(restricted_horizons=()).fit(f,**cols)
print("ordinary",len(r.estimates),r.rmst(name,2).psi,r.rmst("always",2,versus="never").psi)
