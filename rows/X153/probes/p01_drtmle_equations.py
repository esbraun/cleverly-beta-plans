"""P01: DR-TMLE's three equations recomputed independently at the reported arrays; empty guard is TMLE bit for bit;
psi equals plug-in of Q*; curve D = D* - D*_Q - D*_g with mean zero; guard crossing."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
import numpy as np, warnings
warnings.simplefilter("ignore")
from _common import *
from cleverly import TMLEMethod

def eqs(r):
    rep = r.repeats[0]; fl = rep.fluctuations["mean"]; red = fl.reduction
    d = r.data; A = np.asarray(d.treatment, float); Y = np.asarray(d.outcome, float)
    sc = rep.nuisance.scaler; Ys = (Y - sc.lower) / (sc.upper - sc.lower)
    Q = fl.targeted.arms
    if fl.mechanism is not None:
        g = fl.mechanism.propensity
    else:
        tr = rep.nuisance.propensity.truncate(red.bounds)
        g = np.asarray(tr.values)
    out = {}
    for j, a in enumerate(red.reduced.arms if red else (0.0, 1.0)):
        ind = (A == a).astype(float)
        Qa = np.asarray(Q[a] if isinstance(Q, dict) else Q[:, j])
        ga = (g if a == 1 else 1 - g) if g.ndim == 1 else g[:, j]
        e8 = np.mean(ind / ga * (Ys - Qa))
        e9 = np.mean(red.reduced.qr[:, j] / ga * (ind - ga))
        e10 = np.mean(ind * red.reduced.gr2[:, j] / red.reduced.gr1[:, j] * (Ys - Qa))
        out[a] = (e8, e9, e10, Qa)
    return out

frame, truth = lin_frame()
st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ))
for label, cf in (("in-sample", dict(cross_fit=False)), ("cross-fitted foldwise", dict(n_folds=5, q_bounds=(float(frame.Y.min())-1, float(frame.Y.max())+1))), ("cross-fitted pooled", dict(n_folds=5, q_bounds=(float(frame.Y.min())-1, float(frame.Y.max())+1)))):
    r = st.estimate(ATE(), method=dr_method(reduced_crossfit='pooled') if 'pooled' in label else dr_method(), random_state=0, **cf, **LIN)
    fl = r.repeats[0].fluctuations["mean"]
    print(label, r, "truth", truth["ate"])
    print("  type targeted.arms", type(fl.targeted.arms).__name__)
    E = eqs(r)
    for a, (e8, e9, e10, Qa) in E.items():
        print(f"  arm {a}: eq8 {e8:.2e} eq9 {e9:.2e} eq10 {e10:.2e}")
    sc = r.repeats[0].nuisance.scaler; rng = sc.upper - sc.lower
    psi_plug = np.mean(E[1.0][3] - E[0.0][3]) * rng
    print("  psi", r["ate"].psi, "plug-in of Q*", psi_plug, "diff", r["ate"].psi - psi_plug)
    print("  correction_check passed", r.diagnostics.score_equations())
# empty guard equals TMLE bit for bit
t = st.estimate(ATE(), method=TMLEMethod(), cross_fit=False, random_state=0, **LIN)
e = st.estimate(ATE(), method=dr_method(guard=()), cross_fit=False, random_state=0, **LIN)
print("empty guard psi", e["ate"].psi, "TMLE", t["ate"].psi, "equal", e["ate"].psi == t["ate"].psi, "se", e["ate"].std_error, t["ate"].std_error)
for g in (("Q",), ("g",)):
    rg = st.estimate(ATE(), method=dr_method(guard=g), cross_fit=False, random_state=0, **LIN)
    E = eqs(rg)
    print("guard", g, rg["ate"].psi, {a: (f"{v[0]:.1e}", f"{v[1]:.1e}", f"{v[2]:.1e}") for a, v in E.items()})

print("\n== influence curve by hand (in sample, both guards)")
r = st.estimate(ATE(), method=dr_method(), cross_fit=False, random_state=0, **LIN)
rep = r.repeats[0]; fl = rep.fluctuations["mean"]; red = fl.reduction
A = np.asarray(r.data.treatment, float); Y = np.asarray(r.data.outcome, float)
sc = rep.nuisance.scaler; rng = sc.upper - sc.lower; Ys = (Y - sc.lower) / rng
g1 = fl.mechanism.propensity
parts = {}
for j, a in enumerate(red.reduced.arms):
    ind = (A == a).astype(float); ga = g1 if a == 1 else 1 - g1; Qa = fl.targeted.arms[a]
    Dstar = ind / ga * (Ys - Qa) + Qa - Qa.mean()
    Dg = red.reduced.qr[:, j] / ga * (ind - ga)
    DQ = ind * red.reduced.gr2[:, j] / red.reduced.gr1[:, j] * (Ys - Qa)
    parts[a] = (Dstar, Dg, DQ)
for name, f in (("D* only", lambda p: p[0]), ("D* - D*_Q - D*_g", lambda p: p[0] - p[1] - p[2]), ("D* + D*_Q + D*_g", lambda p: p[0] + p[1] + p[2])):
    ic = (f(parts[1.0]) - f(parts[0.0])) * rng
    print(f"  {name}: se {ic.std(ddof=0)/np.sqrt(len(ic)):.6f}  ({ic.std(ddof=1)/np.sqrt(len(ic)):.6f} ddof1)")
print("  reported se", r["ate"].std_error)
ic_lib = np.asarray(r["ate"].influence_curve)
mine = ((parts[1.0][0]-parts[1.0][1]-parts[1.0][2]) - (parts[0.0][0]-parts[0.0][1]-parts[0.0][2])) * rng
print("  max |lib IC - hand IC|", np.max(np.abs(ic_lib - mine)))
