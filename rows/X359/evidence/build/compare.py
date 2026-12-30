"""X359 section 2a.4. Run from the workspace with check.ps1."""
import sys
import warnings
from pathlib import Path

import cleverly

here = Path(__file__).resolve().parent
root = here.parents[4]
module = Path(cleverly.__file__).resolve().relative_to(root)
tree = sys.argv[1] if len(sys.argv)>1 else "tmle"
base = tree == "base"
assert module == Path(tree+"/src/cleverly/__init__.py")
print(module.as_posix(), flush=True)
sys.path.extend([str(here.parent), str(here.parents[1] / "evidence-check")])

import numpy as np
from scipy.special import expit, logit
from tests.conftest import _first_order_curves
import ref9
import addform
import measure as M

from hashlib import sha256
records = []
dropped = []
if tree == "tmle":
    from cleverly.estimators import targeting
    span = targeting.span_basis
    def traced(h, w, sizes):
        dropped.append(int((np.sqrt(np.average(h**2, weights=w, axis=0)) <= 1e-12*sizes).sum()))
        return span(h, w, sizes)
    targeting.span_basis = traced

def estimated(args, info):
    # Capture the curve before ref9.new reduces it to a standard error.
    values = {}
    def capture(frame, event, arg):
        if event == "return" and frame.f_code is ref9.new.__code__:
            values.update(frame.f_locals)
    sys.setprofile(capture)
    try:
        point = ref9.new(*args, out=info)
    finally:
        sys.setprofile(None)
    D, Mi, T = (values[key] for key in ("D", "Mi", "T"))
    return point, (D @ Mi) @ T.T * values["span"]

def declared(args, correct):
    A, y, span, phi, q, g, T, k = args
    G = [1-g, g]
    h = [-phi/G[0][:, None], phi/G[1][:, None]]
    H = np.where(A[:, None] == 1, h[1], h[0])
    e, _ = addform.D.solve(y, np.where(A == 1, q[1], q[0]), H, np.zeros(3))
    Q = [expit(q[a]+h[a]@e) for a in (0,1)]
    C = addform.Cof(A,y,Q,phi,G,k,"n") if correct else np.zeros_like(phi)
    Mi = np.linalg.inv(phi.T@phi/len(A))
    tau = Q[1]-Q[0]
    b = Mi@(phi.T@tau/len(A))-Mi@C.mean(0)
    r = y-np.where(A == 1, Q[1], Q[0])
    D = phi*(tau-phi@b)[:,None]+H*r[:,None]-C
    return T@b*span, D@Mi.T@T.T*span

def check(law, seed, mode, n=1000):
    f, _ = M.draw(law, "binary", n, np.random.default_rng([seed,n]))
    k = "cubic"
    if mode == "estimated":
        r = ref9.DRTMLE(
            outcome_learner=M.LogisticRegression(C=np.inf, max_iter=2000),
            treatment_learner=ref9.E.Jit(), cross_fit=False, simultaneous=False,
            random_state=0, effect_modification=M.EffectModification(
                M.Linear(M.MOD(law)), M.Modifiers(M.MOD(law)), "difference"),
            **M.reduced(k)
        ).fit(f, outcome="Y", treatment="A",
              covariates=["V","W"] if law in M.TWO else ["age","sex","W"]).single()
    else:
        r = M.fit(f,"binary",law,guard=() if mode=="ordinary" else ("Q","g"),**M.reduced(k))
    nu = r.nuisance
    A = f.A.to_numpy(float)
    y = nu.scaler.scale(r.data.outcome)
    q = [logit(np.asarray(nu.outcome.arms[a])) for a in (0.,1.)]
    g = np.asarray(nu.propensity.arm(1.))
    X = f[M.MOD(law)].to_numpy(float)
    center = X.mean(0)*(law not in M.TWO)
    phi = np.column_stack([np.ones(n),X-center])
    T = np.eye(3)
    T[0,1:] = -center
    args = A,y,nu.scaler.range,phi,q,g,T,k
    info = {}
    if mode == "estimated":
        lo,hi = r.fluctuations["effect_modification"].reduction.bounds
        assert np.allclose([lo,hi],[5/(np.sqrt(n)*np.log(n)),1-5/(np.sqrt(n)*np.log(n))],rtol=0,atol=1e-15)
        b,D = estimated(args,info)
    else:
        np.testing.assert_array_equal(g, f.p1)
        b,D = declared(args,mode=="declared")
    es = list(r.estimates.values())
    point = np.array([e.psi for e in es])
    curve = np.column_stack([e.influence_curve for e in es])
    digest = sha256()
    for x in (point, curve, [e.plugin_std_error for e in es]):
        digest.update(np.asarray(x).tobytes())
    digest.update(str([e.inference for e in es]).encode())
    records.append(f"{mode} {law} {n} {seed} {digest.hexdigest()}")
    se = D.std(axis=0,ddof=1)/np.sqrt(n)
    gaps = np.abs(point-b)/se
    error = (curve-D)/se
    assert np.isfinite(error).all() and np.isfinite(gaps).all()
    tilt = r.fluctuations["effect_modification"].mechanism
    return (mode,law,n,seed,*gaps,np.max(abs(error)),
            np.max(np.sqrt(np.mean(error**2,axis=0)/n)),
            *(info.get(key,"-") for key in ("clip0","atbound","conv","score","mean")), "-" if tilt is None else tilt.converged)

with _first_order_curves(), warnings.catch_warnings(record=True) as caught:
    rows = []
    for mode in ("ordinary","declared","estimated"):
        cases = [(law,1000) for law in ("trial","strata","score","two","strong")]
        if mode=="estimated":
            cases.append(("two",300))
        for law,n in cases:
            count = seed = 0
            while count < 5:
                row = check(law,seed,mode,n)
                rows.append(row)
                count += int(bool(row[11]))
                seed += 1

with (here/("comparison.txt" if tree=="tmle" else f"comparison-{tree}.txt")).open("w",encoding="utf-8",newline="\n") as out:
    def report(*items):
        print(*items,file=out)
        print(*items)
    report(module.as_posix(),sys.version.split()[0],"numpy",np.__version__)
    report("mode law n seed point0_SE point1_SE point2_SE max_row_SE rms_over_sqrt_n_SE raw_outside tilted_at_bound converged score mean_over_sd library_tilt")
    for row in rows:
        print(*row,file=out)
    report("warnings",len(caught),sorted({type(w.message).__name__ for w in caught}))
    rejected = [r for r in rows if not r[11]]
    for r in rejected:
        report("excluded",*r)
    for mode,n in [("ordinary",1000),("declared",1000),("estimated",1000),("estimated",300)]:
        group = [r for r in rows if r[0]==mode and r[2]==n and r[11]]
        report(mode,len(group),"point failures",sum(max(r[4:7])>1e-8 for r in group),
               "curve failures",sum(r[8]>1e-8 for r in group),
               "max point, row, normalized RMS",max(max(r[4:7]) for r in group),
               max(r[7] for r in group),max(r[8] for r in group))
    group = [r for r in rows if r[0]=="estimated" and r[11]]
    report("estimated reference raw outside, tilted at bound, interior, max score",
           sum(r[9]>0 for r in group),sum(r[10]>0 for r in group),
           sum(r[10]==0 for r in group),max(r[12] for r in group))
    assert any(r[9] for r in group) and any(r[10] for r in group) and any(not r[10] for r in group)
    main = [r for r in rows if r[0]!="ordinary" and r[2]==1000 and r[11]]
    if base:
        failed = not all(max(r[4:7])>1e-8 and r[8]>1e-8 for r in main)
        report("negative control",len(main))
    else:
        failed = any(max(*r[4:7],r[8])>1e-8 for r in rows if r[11])
        failed |= any(r[-1] != False for r in rejected) or any(not r[-1] for r in group)
    report("STOP" if failed else "PASS")
data = "\n".join(records)+"\n"
(here/f"draws-{tree}.txt").write_text(data,newline="\n")
if tree=="tmle":
    print("spans",len(dropped),"dropped",sum(dropped))
    if (here/"draws-before.txt").exists():
        assert data==(here/"draws-before.txt").read_text()
        print(len(records),"identical draw hashes")
sys.exit(int(failed))
