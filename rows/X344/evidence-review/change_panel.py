from tests.unit import test_model_columns as m
frame,_=m.make_longitudinal_survival(500,seed=1)
e=m.LTMLE({"always":1,"never":0},outcome_learner=m._products(squares=True),treatment_learner=m._logistic(),censoring_learner=m._logistic(),pseudo_learner=m.LinearRegression(),survival_model="hazard",targeting="one_step",n_folds=2,random_state=0)
with m._designs(m.LogisticRegression) as D:
    f=m._quiet(lambda:e.fit(frame,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W1","W2"],time_varying=[[],["L2"]],censoring=["C1","C2"]))
print(f.config.hazard_columns,m._widest(D)-2)
