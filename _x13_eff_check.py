import sys, time
import numpy as np
sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")
from cleverly.longitudinal import LTMLE
from cleverly.interventions import Stochastic, ModifiedPolicy
from tests.studies import point_survival_common as c

def check(sc, regs, targets, name, weight=None, n=60000):
    t0=time.time()
    sd = c.efficiency_sd(sc, targets, weight=weight)
    frame = sc.draw(n, 3)
    w = None
    if weight is not None:
        frame["w"] = [weight(int(a), int(b)) for a, b in zip(frame.W1, frame.W2)]
        w = "w"
    data = sc.container(frame, weights=w)
    res = LTMLE(regs, n_folds=1, outcome_learner=c.CellMeans(), treatment_learner=c.CellProbabilities(), censoring_learner=c.CellMeans()).fit(data)
    ic = res[name].influence_curve
    print(sc.name, name, "bound", round(sd,4), "ic sd", round(float(np.std(ic)),4), round(time.time()-t0,1))

check(c.SURVIVAL, {"arm0":0,"arm1":1}, [c.Target(1,"static",1,5), c.Target(-1,"static",0,5)], "ate_regimen[arm1 vs arm0 @ t=5]")
check(c.COMPETING, {"arm0":0,"arm1":1}, [c.Target(1,"static",1,4,2)], "cif_regimen[arm1, death @ t=4]")
check(c.THREE_ARM, {"arm0":0,"arm2":2}, [c.Target(1,"static",2,3), c.Target(-1,"static",0,3)], "ate_regimen[arm2 vs arm0 @ t=3]")
check(c.CONTINUOUS, {"arm0":0,"arm1":1}, [c.Target(1,"static",1,4)], "risk_regimen[arm1 @ t=4]")
check(c.END_OF_STUDY, {"arm0":0,"arm1":1}, [c.Target(1,"static",1,2), c.Target(-1,"static",0,2)], "ate_regimen[arm1 vs arm0]")
check(c.SURVIVAL, {"arm0":0,"arm1":1}, [c.Target(1,"static",1,5)], "risk_regimen[arm1 @ t=5]", weight=lambda a,b: 1.0 + a)
q = Stochastic(lambda f: np.column_stack([1-c.policy_probability(f["W1"], f["W2"]), c.policy_probability(f["W1"], f["W2"])]), "q", density_kind="known")
check(c.SURVIVAL, {"policy": q}, [c.Target(1,"policy",c.known_policy,5)], "risk_regimen[policy @ t=5]")
m = ModifiedPolicy("minus one", apply=lambda a, h: c.minus_one(a), policy_kind="known")
check(c.DOSE, {"mtp": m}, [c.Target(1,"mtp",c.minus_one,5)], "risk_regimen[mtp @ t=5]")
