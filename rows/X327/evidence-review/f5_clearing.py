"""Finding 5: regimens with close doses, and a contrast whose gradients nearly cancel."""
from common import *
def panel(n=2000, seed=0):
    r = np.random.default_rng(seed); w = r.normal(size=n); a1 = r.integers(0,2,n); l2 = w+a1+r.normal(size=n)
    a2 = np.maximum(r.uniform(-.2,1,n),0)
    return pd.DataFrame(dict(W=w,A1=a1,L2=l2,A2=a2,Y=w+l2+a1+2*a2+r.normal(size=n)))
D = "blip[A2:dose:intercept]"
if __name__ == "__main__":
  d = panel()
  for gap in (1e-2,1e-4,1e-6,1e-7,1e-8,1e-9,1e-10,1e-12):
    r = fit(d, features=(), dose=True, regimens={"x":[1,.5+gap],"y":[1,.5]}, reference="y")
    e = r["ate_regimen[x vs y]"]; b = r[D]
    g = (.5+gap)-.5
    cd = r.contrast(lambda v: float(v[0]-v[1]), ["ey_regimen[x]","ey_regimen[y]"])
    ce = r.contrast(lambda v: float(v[0]-v[1]), ["ey_regimen[x]","ey_regimen[y]"], gradient=lambda v: np.array([1.,-1.]))
    print(f"gap {gap:.0e} psi/gap {e.psi/g:.5f} se/gap {e.std_error/g:.5f} (blip {b.psi:.5f} {b.std_error:.5f}) contrast() se/gap {cd.std_error/g:.5f} exact-grad {ce.std_error/g:.5f} zero rows {np.mean(e.influence_curve==0):.3f} {e.inference} p {e.pvalue:.3g}")
  r = fit(d, features=(), dose=True, regimens={"x":[1,.9],"y":[1,0.]}, reference="y")
  for t in (1e-3,1e-6,1e-8,1e-9,1e-10,1e-12):
    c = r.contrast(lambda v: t*float(v[0]), [D], gradient=lambda v: np.array([t]))
    print(f"small gradient {t:.0e} se/t {c.std_error/t:.5f}", end="; ")
    lv=["ey_regimen[x]","ey_regimen[y]"]
    c = r.contrast(lambda v: t*float(v[0]-v[1]), lv, gradient=lambda v: np.array([t,-t]))
    n_ = r.contrast(lambda v: (1+t)*float(v[0])-float(v[1]) - (float(v[0])-float(v[1])), lv, gradient=lambda v: np.array([t,0.]))
    print(f"scaled difference {c.std_error/t:.5f} (named {r['ate_regimen[x vs y]'].std_error:.5f})")
