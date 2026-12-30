"""Challenge the extra whole-block check and the computation of support."""
from contextlib import redirect_stdout
from pathlib import Path
from fractions import Fraction as F
import time
import fresh as f
import numpy as np
from support import masks, projection, checks
from cleverly.msm import link_for

here = Path(__file__).parent


def challenge(i, smooth):
    rng = np.random.default_rng(3856100+i)
    a = rng.integers(2,size=600)
    w,z = rng.uniform(size=(2,600))
    y = np.where((a==1)&(w>.5),0.,rng.gamma(2,2.5,600))
    def design(l,t,h):
        u = np.asarray(h["Z"])
        x = .5 + u if smooth else np.ones_like(u)
        return np.c_[np.ones_like(u),x*{"n":-1,"r":0,"a":1}[l]]
    msm = f.MSM(design=design, terms=("base","slope"), link="identity", design_kind="known")
    res = f.LTMLE({"n":(0,), "a":(1,), "r":f.rule},msm=msm,n_folds=1,random_state=0,
                  q_bounds=(-1,2000),outcome_learner=f.LinearRegression(),
                  treatment_learner=f.LogisticRegression()).fit(
        f.pd.DataFrame(dict(A=a,W=w,Z=z,Y=y)),outcome="Y",treatment=["A"],
        baseline=["W","Z"],time_varying=[[]])
    e = res.estimates["msm_regimen[slope]"]
    truth = -1.25/(13/12 if smooth else 1)
    parts = projection(f.panel,f.m)
    def flag(test):
        for mask in test:
            for k,fit in enumerate(f.m.fits):
                step = fit.steps[-1]
                scored = step.trained_on & (step.clever!=0) & mask[:,k]
                for b in (0,1):
                    v = y[scored & (a==b)]
                    if v.size and not np.ptp(v): return True
        return False
    assert len(parts[1])==1
    whole = flag([parts[0]>=0])
    loaded = flag(checks(parts,1))
    shown = e.supplies_inference
    return [shown, shown and e.ci[0]<=truth<=e.ci[1],whole,loaded,flag(checks(parts,0))]


def rank(rows):
    pivots = {}
    for r in rows:
        x = list(map(F,r))
        for j in sorted(pivots):
            x = [a-x[j]*b for a,b in zip(x,pivots[j])]
        k = next((j for j,a in enumerate(x) if a),None)
        if k is not None: pivots[k] = [a/x[k] for a in x]
    return len(pivots)


def exhaustive():
    # Enumerate every bipartition of distinct rows. No use of a chosen row basis in the oracle.
    rng = np.random.default_rng(3856200)
    comparisons = groups = 0
    for trial in range(100):
        p = int(rng.integers(2,6))
        n = p+int(rng.integers(0,4))
        x = np.eye(p,dtype=int).tolist()
        while len(x)<n:
            r = rng.integers(-1,2,p).tolist()
            if any(r) and r not in x: x.append(r)
        T = np.tril(rng.integers(-3,4,size=(p,p)),-1)+np.eye(p,dtype=int)
        x = (np.array(x)@T).tolist()
        rng.shuffle(x)
        together = np.ones((n,n),bool)
        for code in range(1,2**(n-1)):
            side = np.array([bool(code & (1<<k)) for k in range(n)])
            if sum(rank([r for r,g in zip(x,side) if g==b]) for b in (True,False))==p:
                together &= side[:,None]==side
        # Inject two spurious rows bridging components and a zero vector.
        A = np.vstack([x,np.ones(p),np.ones(p),np.zeros(p)])
        A = A * np.exp2(np.linspace(-35,35,p).round())
        w = np.ones(n+3)
        h = np.exp2(rng.integers(-80,81,size=(n+3,1)))
        w[n] = h[n+1,0] = 0
        part,read,on = masks(A[:,None,:],w,h,np.ones_like(h))
        assert np.all(part[n:]==-1) and not on[n:].any()
        assert np.array_equal(together,part[:n]==part[:n].T)
        for b in read:
            outside = [r for r,g in zip(x,part[:,0]) if g!=b]
            dim = rank(outside)
            for j in range(p):
                assert read[b][j] == (rank(outside+[np.eye(p,dtype=int)[j].tolist()])>dim)
                comparisons += 1
        groups += len(read)
    print("100 exact partition checks, components and coefficient checks",groups,comparisons,flush=True)


def link_tests():
    X = np.c_[np.ones(3),[-1.,0.,1.]][:,None,:]
    for link in ("identity","log","logit"):
        fn = link_for(link)
        d = np.broadcast_to(fn.slope(fn.inverse(X@np.array([.75,.5]))),(3,1))
        got = masks(X,np.ones(3),np.ones((3,1)),d)[2][:,0,1]
        print(link,"slope reads",got.tolist())
        assert got.tolist()==[True,link!="identity",True]
    h = np.ones((3,1))
    h[2] = np.nextafter(1.,2.)
    assert masks(X,np.ones(3),h,np.ones_like(h))[2][1,0,1]
    print("identity after one ulp weight change reads middle")
    try: masks(X,np.ones(3),h,np.zeros_like(h))
    except ArithmeticError: print("zero curvature unresolved")
    else: raise AssertionError
    # T9e, coefficient on V*x is the difference of the two slopes.
    x = np.tile([-1.,0.,1.],2)
    v = np.repeat([0.,1.],3)
    design = np.c_[np.ones(6),v,x,x*v]
    split = masks(design[:,None,:],np.ones(6),np.ones((6,1)),np.ones((6,1)))
    y = np.array([0.,10.,0.,1.,2.,3.])
    pooled,*pieces = list(checks(split,3))
    def flat(rows):
        return np.ptp(y[rows[:,0]])==0
    assert not flat(pooled)
    assert not any(flat(split[0]==b) for b in split[1])
    assert sum(flat(mask) for mask in pieces)==1
    print("slope difference, flat pooled / whole blocks / loaded blocks",0,0,1,flush=True)
    A = np.c_[np.ones(6),[-1,0,1,0,0,0],[0,0,0,1,1,1]]
    part,read,on = masks(A[:,None,:],np.ones(6),np.ones((6,1)),np.ones((6,1)))
    assert on[:,0,1].tolist()==[True,False,True,False,False,False]
    print("slope support in line beside another group",on[:,0,1].tolist(),flush=True)


if __name__=="__main__":
    start = time.process_time()
    with (here/"attack-models.out").open("w",newline="\n") as out, redirect_stdout(out):
        link_tests()
        exhaustive()
        print("case N shown covered whole loaded intercept",flush=True)
        for smooth in (False,True):
            counts = np.sum([challenge(i,smooth) for i in range(60)],axis=0)
            print("smooth" if smooth else "three points",60,*counts,flush=True)
            assert counts[2:].tolist()==[60,0,60]
        print("CPU seconds",round(time.process_time()-start,3))
