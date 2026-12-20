"""X182-F5. Serial, excluded timing pilot plus functions for the separate driver."""
import math
import os
from pathlib import Path
import resource
import sys
import time
import warnings

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
import cleverly as cl

from bounds_plan import ARCHIVE, AUDIT, BASE, BLOBS, CELLS, PIN, R, check
from bounds_stats import controls, flags, planning
from primary_main import blank, canonical, problem, provenance, record, revision, validate

ROOT = Path(cl.__file__).resolve().parents[2]


def stamp(plans, pilot=False):
    # Reuse the pinned single-ATE reader, environment checks and worker schema.
    proof = provenance(plans)
    check(proof["library"]==PIN and proof["arch"]=="x86_64","pin/architecture")
    proof.update(workers=1 if pilot else 7,protocol="X182-F5-p13")
    files = ["briefs/short.sh","briefs/R-bounds-pilot.md","briefs/R-bounds-main.md",
             "probes/R/bounds.py","probes/R/bounds_plan.py","probes/R/bounds_stats.py"]
    if not pilot:
        files += ["briefs/R_worker.py","probes/R/bounds_worker.py","probes/R/bounds_main.py",
                  "runs/R-bounds/pilot.jsonl","runs/R-bounds/pilot.status"]
    blobs = {}
    for path in [AUDIT/f for f in files]+[ARCHIVE/f for f in BLOBS]:
        value = revision(path.parent,"hash-object","--no-filters",path.name)
        check(value==revision(path.parent,"rev-parse","HEAD:./"+path.name)
              and value==BLOBS.get(path.name,value),"unexpected blob "+path.name)
        blobs[path.name] = value
    proof.update(blobs=blobs)
    return proof


def truth():
    # Independently integrate each potential risk and the second moment of the difference.
    def integrate(order):
        x, w = np.polynomial.legendre.leggauss(order)
        u = np.concatenate([2*x+c for c in (-10,-6,-2,2,6,10)])
        mass = np.tile(2*w,6)*np.exp(-.5*u*u)/math.sqrt(2*math.pi)
        check(abs(float(mass.sum())-1)<1e-12,"normalization")
        q0 = expit(u*(1.5-.8*u))
        q1 = expit(u*(1.5-.8*u)+.5)
        return np.array([mass@q0,mass@q1,mass@((q1-q0)**2)])
    a,b = integrate(64),integrate(128)
    change = float(max(abs(a-b)))
    q0,q1,square = map(float,b)
    t = q1-q0
    check(change<1e-11 and 0<t<.125,"potential risks or quadrature")
    return dict(ate=t,q0=q0,q1=q1,max_change=change,archive_truth_mcse=math.sqrt((square-t*t)/2000000))


def attempt(stage, cell, i):
    check(0<=i<R[stage],"draw outside stage")
    seed = BASE[stage]+i
    lo, q = CELLS[cell]
    gb = lo if lo=="auto" else (float(lo),1-float(lo))
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            # Match p13's draw order and feature lists, including W2 for g iff used for Q.
            rng = np.random.default_rng(seed)
            W = rng.normal(size=2000)
            W2 = W**2
            A = rng.binomial(1,1/(1+np.exp(-2.0*W)))
            Y = rng.binomial(1,1/(1+np.exp(-(.5*A+1.5*W-.8*W2))))
            cols = {"W":W,"W2":W2} if q=="correct" else {"W":W}
            f = pd.DataFrame({**cols,"A":A,"Y":Y})
            eff = cl.CausalStudy(f,design=cl.PointTreatment(outcome="Y",treatment="A",
                                 adjustment=tuple(cols))).identify(cl.ATE(reference=0))
            fit = eff.estimate(outcome_learner=LogisticRegression(C=np.inf,max_iter=500),
                               treatment_learner=LogisticRegression(C=np.inf,max_iter=500),
                               g_bounds=gb,cross_fit=False,random_state=seed+100000)
        except Exception as exc:
            row = dict(blank(i,"ate"),details=problem(exc))
        else:
            row = record(i,"ate",fit)
        row["warnings"] = sorted({f"{v.category.__name__}: {v.message}"[:1000] for v in seen})
    return row


def emit(**data):
    line = canonical(data)+b"\n"
    check(os.write(1,line)==len(line),"short log write")


def pilot(plans):
    proof = stamp(plans,pilot=True)
    emit(event="start",stamp=proof,truth=truth())
    controls()
    emit(event="controls",passed=True,planning=list(planning()))
    issues = 0
    counts = 0
    for cell in CELLS:
        for i in range(R["pilot"]):
            now = time.monotonic()
            r = attempt("pilot",cell,i)
            duration = time.monotonic()-now
            seed = BASE["pilot"]+i
            emit(event="pilot",cell=cell,seed=seed,fitseed=seed+100000,expected=CELLS[cell],
                 seconds=duration,peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                 review=flags(cell,r),row=r)
            validate(r)
            counts += 1
            issues += int(r["state"]!="issued")
            if r["state"]=="issued" and not flags(cell,r):
                flip = "experimental" if r["label"]=="supported" else "supported"
                check(flags(cell,dict(r,label=flip)),"missed label mutation")
                if CELLS[cell][0]!="auto":
                    check(flags(cell,dict(r,reason="Unrelated limit.")),"missed reason mutation")
    emit(event="end",attempts=counts,nonissues=issues)
    check(counts==30 and not issues,"review incomplete pilot")


if __name__=="__main__":
    check(len(sys.argv)==3 and sys.argv[1]=="pilot","pilot only")
    pilot(sys.argv[2])
