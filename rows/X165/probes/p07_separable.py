"""X165 p07: Separable effects: doc example, reduction, order, path agreement, refusal table, edges."""
import warnings, tempfile, os, time
import numpy as np, pandas as pd
import cleverly
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly import CausalStudy, TimeToEvent, RegimeContrast
from cleverly.datasets import make_point_survival
from cleverly.longitudinal import Separable, LTMLE, SDR, LearnedRegimen, DynamicRegimen
warnings.simplefilter("ignore")
two, _ = make_point_survival(n=1_000, seed=4, n_times=4, causes=2)
L = LogisticRegression(max_iter=1000)
def design(**o):
    return TimeToEvent(**{**dict(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4), causes={1: "relapse", 2: "death"}), **o})
def est(regs, data=two, des=None, **o):
    a = dict(survival_model="hazard", targeting="one_step", outcome_learner=L, treatment_learner=L, censoring_learner=L, cross_fit=False)
    a.update(o)
    return CausalStudy(data, design=des or design()).estimate(RegimeContrast(regs, reference="arm0", horizons=o.pop("h", (4,))) if not isinstance(regs, RegimeContrast) else regs, **a)
split = Separable(arms={"relapse": 1, "death": 0}, first="death")
t = time.time(); r = est({"arm0": 0, "split": split}); print(f"fit {time.time()-t:.1f}s")
print(r["ate_regimen[split vs arm0, relapse @ t=4]"].ci)
f = r.to_frame(); print(f[["estimand", "psi", "std_err", "support"]].to_string())
# reduction: equal levels == static arm
r_eq = est({"arm0": 0, "arm1": 1, "eq1": Separable(arms={"relapse": 1, "death": 1}, first="death")})
fe = r_eq.to_frame().set_index("estimand")["psi"]
print("reduction eq1 vs arm1:", {c: (fe[f"ate_regimen[eq1 vs arm0, {c} @ t=4]"], fe[f"ate_regimen[arm1 vs arm0, {c} @ t=4]"]) for c in ("relapse", "death")})
# order
r_o = est({"arm0": 0, "split": Separable(arms={"relapse": 1, "death": 0}, first="relapse")})
print("order: death-first", r["ate_regimen[split vs arm0, relapse @ t=4]"].psi, "relapse-first", r_o["ate_regimen[split vs arm0, relapse @ t=4]"].psi)
base = f["psi"].to_numpy()
print("repeat:", np.abs(est({"arm0": 0, "split": split}).to_frame()["psi"].to_numpy() - base).max())
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "r.pkl"); r.save(p); print("save/load:", np.abs(cleverly.load(p).to_frame()["psi"].to_numpy() - base).max())
print("n_jobs=4:", np.abs(est({"arm0": 0, "split": split}, n_jobs=4).to_frame()["psi"].to_numpy() - base).max())
perm = two.sample(frac=1, random_state=3)
print("row order (in-sample):", np.abs(est({"arm0": 0, "split": split}, data=perm).to_frame()["psi"].to_numpy() - base).max())
print("col order:", np.abs(est({"arm0": 0, "split": split}, data=two[two.columns[::-1]]).to_frame()["psi"].to_numpy() - base).max())
print("cross-fitted 2 folds:", est({"arm0": 0, "split": split}, cross_fit=True, n_folds=2).to_frame()[["estimand","psi","support"]].head(4).to_dict("records"))
def show(tag, fn):
    t = time.time()
    try:
        x = fn(); print(f"{tag:55s} FIT ({time.time()-t:.1f}s) {list(x.to_frame()['support'])[0] if hasattr(x,'to_frame') else x}")
    except Exception as e:
        print(f"{tag:55s} {type(e).__name__} [{getattr(getattr(e,'refusal',None),'reason',None)}] ({time.time()-t:.1f}s): {str(e)[:230]}")
show("targeting iterative", lambda: est({"arm0": 0, "split": split}, targeting="iterative"))
show("survival_model iterated_mean", lambda: est({"arm0": 0, "split": split}, survival_model="iterated_mean", targeting="iterative"))
show("n_bootstrap", lambda: est({"arm0": 0, "split": split}, n_bootstrap=20))
show("stopping", lambda: est({"arm0": 0, "split": split}, stopping="absolute"))
show("ratio_trim", lambda: est({"arm0": 0, "split": split}, ratio_trim=0.99))
show("two Separables different first", lambda: est({"arm0": 0, "s1": split, "s2": Separable(arms={"relapse": 0, "death": 1}, first="relapse")}))
show("eliminate", lambda: est({"arm0": 0, "split": split}, des=design(eliminate=["death"])))
show("no static arm", lambda: CausalStudy(two, design=design()).estimate(RegimeContrast({"split": split, "s0": Separable(arms={"relapse": 0, "death": 1}, first="death")}, reference="s0", horizons=(4,)), survival_model="hazard", targeting="one_step", outcome_learner=L, treatment_learner=L, censoring_learner=L, cross_fit=False))
show("arms key not a cause", lambda: est({"arm0": 0, "split": Separable(arms={"relapse": 1, "dead": 0}, first="dead")}))
show("arms level not taken", lambda: est({"arm0": 0, "split": Separable(arms={"relapse": 5, "death": 0}, first="death")}))
show("first not a cause", lambda: est({"arm0": 0, "split": Separable(arms={"relapse": 1, "death": 0}, first="foo")}))
one, _ = make_point_survival(n=1_000, seed=4, n_times=4)
show("one cause panel", lambda: CausalStudy(one, design=TimeToEvent(time="time", event="event", treatment="A", baseline=("W1","W2"), grid=(1,2,3,4))).estimate(RegimeContrast({"arm0": 0, "split": split}, reference="arm0", horizons=(4,)), survival_model="hazard", targeting="one_step", outcome_learner=L, treatment_learner=L, censoring_learner=L, cross_fit=False))
three = two.assign(event=np.where((two.event == 2) & (np.arange(len(two)) % 2 == 0), 3, two.event))
show("three causes panel", lambda: CausalStudy(three, design=design(causes={1: "relapse", 2: "death", 3: "other"})).estimate(RegimeContrast({"arm0": 0, "split": split}, reference="arm0", horizons=(4,)), survival_model="hazard", targeting="one_step", outcome_learner=L, treatment_learner=L, censoring_learner=L, cross_fit=False))
show("string treatment labels", lambda: est({"arm0": "no", "split": Separable(arms={"relapse": "yes", "death": "no"}, first="death")}, data=two.assign(A=two.A.map({0: "no", 1: "yes"}))))
show("treatment with 1% treated", lambda: est({"arm0": 0, "split": split}, data=two.assign(A=(np.arange(len(two)) < 10).astype(int))))
show("ties: all events at time 1", lambda: est({"arm0": 0, "split": split}, data=two.assign(time=np.minimum(two.time, 1))))
show("no relapse events in arm1", lambda: est({"arm0": 0, "split": split}, data=two.assign(event=np.where((two.A == 1) & (two.event == 1), 0, two.event))))
show("polars", lambda: est({"arm0": 0, "split": split}, data=__import__("polars").from_pandas(two)))
show("refute()", lambda: r.diagnostics.refute())
show("sensitivity evalue", lambda: r.sensitivity.evalue())
show("plot forest", lambda: r.plot())
print("frame unmodified:", two.equals(make_point_survival(n=1_000, seed=4, n_times=4, causes=2)[0]))
