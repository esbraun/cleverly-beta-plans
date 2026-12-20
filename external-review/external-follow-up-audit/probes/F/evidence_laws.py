"""Eight independent primary truth integrations and checks on committed controls.
No refits, resampling, or file changes. Source root defaults to the current directory.
"""
import csv
import math
import random
import sys
from pathlib import Path

import numpy as np

random.seed(417)
root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
sys.path[:0] = [str(root), str(root / "src")]
from tests import discrete_law_competing as law  # hazard tables only

def sigmoid(t):
    return 1 / (1 + np.exp(-t))

def grid(left, right, n):
    z, weights = np.polynomial.legendre.leggauss(n)
    return (left + right + z * (right - left)) / 2, weights * (right - left) / 2

def normal(z):
    return np.exp(-z*z/2) / math.sqrt(2*math.pi)

def levels(a, b):
    return {"ey1": a, "ey0": b, "ate": a-b, "rr": a/b, "or": a*(1-b)/(b*(1-a))}

def oracle(n):
    # Gauss-Legendre in each dimension, with explicit normal densities.
    res = {}
    z, u = grid(-10, 10, n)
    u *= normal(z)
    x, y, e = z[:,None,None], z[None,:,None], z[None,None,:]
    w = u[:,None,None]*u[None,:,None]*u[None,None,:]
    for scenario in ("binary", "continuous"):
        if scenario == "binary":
            g = sigmoid(.4*x-.3*y+.2*e)
            b = -.6+.7*x-.5*y+.4*e
            q0, q1 = sigmoid(b), sigmoid(b+.9)
        else:
            g = sigmoid(.6*x-.3*y)
            b = -.5+.7*x-.4*y
            q0, q1 = sigmoid(b), sigmoid(b+.8+.3*x)
        point = levels(np.sum(w*q1), np.sum(w*q0))
        obs = np.sum(w*(q0+g*(q1-q0)))
        point.update(ey_obs=obs, par=obs-point["ey0"], paf=1-point["ey0"]/obs,
                     att=np.sum(w*g*(q1-q0))/np.sum(w*g),
                     atc=np.sum(w*(1-g)*(q1-q0))/np.sum(w*(1-g)))
        res[scenario] = point
    # Reduce each Gaussian linear index to one dimension, split at zero.
    a, v = grid(0,10,n)
    c = []
    for arm in (1,0):
        sd = math.sqrt(.5**2+.3**2+(.6+8*arm)**2)
        b = -.4 + .8*arm
        c.append(np.sum(v*normal(a)*(sigmoid(b+sd*a)+sigmoid(b-sd*a))))
    res["clustered_binary"] = levels(*c)
    res["binary_biased_sample"] = levels(.5*.3+.3*.7+.2*.9, .5*.2+.3*.3+.2*.1)
    def add(scenario, kind, tail, arm, ref, value):
        table = res.setdefault(scenario,{})
        table[f"{kind}_regimen[{arm}{tail}]"] = value
        if arm != ref:
            table[f"ate_regimen[{arm} vs {ref}{tail}]"] = value-table[f"{kind}_regimen[{ref}{tail}]"]
    for arm in ("never","always","treat then continue if l2 positive"):
        first = int(arm != "never")
        h = sigmoid(-1.1-.7*first+.35*x-.25*y)
        p = r = 0.
        for side in (0,1):
            second = first if arm != "treat then continue if l2 positive" else side
            l, v = grid(-14+14*side,14*side,n)
            l = l[None,None,:]
            mass = u[:,None,None]*u[None,:,None]*v*normal(l-.6*x-.9*first)
            base = .4*l+.3*x-.2*y+.5*np.tanh(l)
            p += np.sum(mass*sigmoid(base-.4+.5*first+.8*second))
            r += np.sum(mass*(h+(1-h)*sigmoid(base-1.15-.25*first-.8*second)))
        add("censored_end_of_study","ey","",arm,"never",p)
        add("censored_survival_curve","risk"," @ t=1",arm,"never",np.sum(w*h))
        add("censored_survival_curve","risk"," @ t=2",arm,"never",r)
    for j, cause in enumerate(("relapse","death")):
        for arm in ("never","always","continue_if_l2"):
            first = int(arm != "never")
            t1 = t2 = 0.
            for i, prob in enumerate((.25,.75)):
                t1 += prob*law.H1[j,i,first]
                alive = 1-law.H1[:,i,first].sum()
                q = law.P_L2[i,first]
                for l, pl in enumerate((1-q,q)):
                    second = l if arm=="continue_if_l2" else first
                    t2 += prob*alive*pl*law.H2[j,i,first,l,second]
            for t, val in ((1,t1),(2,t1+t2)):
                add("censored_competing_risk_curve","cif",f", {cause} @ t={t}",arm,"never",val)
    for arm in (0,1):
        for t in (1,2,3,4,5):
            risk = relapse = 0.
            for i in (0,1):
                for k in range(4):
                    survived = math.prod(sigmoid(2.3-.08*h+.45*arm-.35*i-.15*k) for h in range(t))
                    risk += (1-survived)/8
                    relapse += (1-survived)*sigmoid(.1+.8*arm-.3*i)/8
            add("survival","risk",f" @ t={t}",f"arm{arm}","arm0",risk)
            for cause, val in (("relapse",relapse),("death",risk-relapse)):
                add("competing","cif",f", {cause} @ t={t}",f"arm{arm}","arm0",val)
    return res

def check_controls(cells):
    # Apply each negative rule to its proper arm and to a valid replacement.
    counts = {}
    for (fam, name), r in cells.items():
        if r["role"] != "control":
            continue
        if fam == "root_n_and_efficiency":
            print("resolution only", name, r["coverage_ci_lower"], r["coverage_ci_upper"])
            continue
        prefix, _, kind = name.rpartition("__")
        positive = dict(both_wrong="both_correct", noise_control="correctly_specified",
                        shrunken_se_control="correctly_specified", iid_control="cluster_robust",
                        pointwise_joint_control="simultaneous_band", in_sample_control="stacked_cvtmle",
                        untargeted="targeted", omitted_control="weighted", survivor_only="survival",
                        cause_specific_control="all_cause")[kind]
        p = cells[fam, prefix+"__"+positive if prefix else positive]
        def detects(x):
            if kind == "shrunken_se_control":
                return float(x["se_ratio_ci_upper"]) < .93
            if kind == "noise_control":
                return float(x["efficiency_empirical_ci_lower"]) > 1.1
            if kind == "pointwise_joint_control":
                return float(x["coverage_ci_upper"]) < .95
            if kind in ("iid_control","in_sample_control"):
                ceiling, gain = (.80,.03) if kind=="iid_control" else (.75,.15)
                return float(x["se_ratio_ci_upper"]) <= ceiling and (0 if x is p else float(x["coverage_gain_ci_lower"])) >= gain
            margin = float(x["bias_margin"])
            outside = float(x["bias_ci_lower"]) > margin or float(x["bias_ci_upper"]) < -margin
            if kind=="both_wrong":
                return outside and .1 <= float(x["se_ratio"]) <= 10
            moved = abs(float(x["mean_estimate"])-float(p["mean_estimate"]))/float(p["empirical_se"])
            if kind=="omitted_control":
                m = float(r["alternative_bias_margin"])
                return outside and moved >= .5 and -m < float(r["alternative_bias_ci_lower"]) <= float(r["alternative_bias_ci_upper"]) < m
            return outside and moved >= .25
        if not detects(r) or detects(p) or r["property_passed"]!="True":
            print("CONTROL EXCEPTION",fam,name,detects(r),detects(p))
        else:
            counts[kind] = counts.get(kind,0)+1
    print("discriminating controls",sum(counts.values()),counts)

lo, hi = oracle(64), oracle(88)
print("Expect agreement on truth, negative controls to distinguish matched positives, and small bias margins vs effects")
for study in ("tmle3","tmle3_cvtmle","ltmle","ltmle_survival","lmtp_ltmle_competing","lmtp_clustered_tmle","tmle_weighted","point_survival"):
    def read(name):
        with (root/"tests"/"canonical"/study/(name+".csv")).open(encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))
    rows = {(r["scenario"],r["estimand"]):float(r["truth"]) for r in read("summary") if r["implementation"].startswith("cleverly")}
    print(study, len(rows),"primary values, max absolute delta vs record / coarser rule",
          max(abs(hi[s][e]-v) for (s,e),v in rows.items()),max(abs(hi[s][e]-lo[s][e]) for s,e in rows))
    for (scenario, estimand), value in sorted(rows.items()):
        print("truth", study, scenario, estimand, "committed", value,
              "order64", lo[scenario][estimand], "order88", hi[scenario][estimand])
    ratios = []
    for r in read("performance-tests"):
        if not r["implementation"].startswith("cleverly"):
            continue
        s,e = r["scenario"],r["estimand"]
        v = rows[s,e]
        effect = math.log(v) if r["inference_scale"]=="log" else v
        if abs(effect)>1e-12:
            ratios.append((abs(float(r["bias_margin"])/effect),e,s,r["passed"]))
        else:
            print("null",s,e)
        if r["passed"]!="True" or e=="rr":
            print("check",s,e,v,r["bias_margin"],r["passed"])
    print("largest primary margins / effects", sorted(ratios,reverse=True)[:2])
    check_controls({(r["property"],r["cell"]):r for r in read("properties")})
