import warnings
from cleverly.datasets import make_longitudinal_survival
from cleverly.longitudinal.estimator import LTMLE
from sklearn.linear_model import LinearRegression, LogisticRegression

f, _ = make_longitudinal_survival(n=140, seed=0)
cols = dict(outcome=("Y1","Y2"), treatment=("A1","A2"), baseline=("W1","W2"),
            time_varying=((),("L2",)), censoring=("C1","C2"))
opts = dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(),
            treatment_learner=LogisticRegression(), censoring_learner=LogisticRegression(),
            n_folds=2, learner_folds=2, random_state=17, simultaneous=False)
name = "always vs never"
def make(label=name, **kw):
    return LTMLE({"never":0,"always":1,label:(1,0)}, reference="never",
                 **(opts | dict(restricted_horizons=(2,)) | kw))

if __name__ == "__main__":
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        r = make().fit(f, **cols)
        print(len(r.restricted_index))
        for method in (r.rmst, r.rmtl):
            x = method(name, 2)
            y = r.estimates[x.name]
            print(x.name, r.restricted_index[x.name][:2])
            for z in (x,y):
                print(z.psi, z.scale, z.support.label, z.inference, (z.std_error, z.ci) if z.supplies_inference else z.plugin_interval)
            assert abs(x.psi-y.psi) > 0.01
        print(set(str(w.message) for w in ws))
