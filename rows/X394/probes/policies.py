import warnings
from tests.unit import test_point_tuned_caps as t
warnings.simplefilter("ignore")
df=t.lawp.sample(1500,11)
for label in ("tuned, fold average","tuned [fold 1]","tuned [fold 4]"):
    engine=t.TMLE(policies=[t._policies("fold_average")[0],t.Shift(0.,cap=None,name=label)],
                  n_folds=3,**t._settings())
    for run in (engine._planned_fits,engine.fit):
        try:
            ans=run(df,**t.COLUMNS)
            print(label,type(ans).__name__, list(ans.single().estimates) if hasattr(ans,"single") else "")
        except Exception as err:
            print(label,type(err).__name__,str(err)[:180])
