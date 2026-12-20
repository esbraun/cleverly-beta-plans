"""Excluded p13 support controls only. No main, smoke or historical execution."""
import json
import math
import resource
import sys
import time
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
import cleverly as cl

from bounds import emit
from bounds_main import environment
from bounds_plan import AUDIT, check
from primary_main import problem, record, revision, validate

PILOT = "0390efa74a0c731b1832f2aefd92ae5638c79467"
PILOT_BLOB = "886fd9c4b15a5c74f42969e87c4a25b7f16a5f01"
PAIRS = {"auto":"auto","mild":(.05,.95),"tight":(.3,.7)}
OPEN = "The treatment mechanism is truncated at g_bounds="
SPARSE = "sparse_arm_plugin"


def preflight(plans):
    proof = environment(plans)
    proof.update(workers=1,protocol="X182-F5-p13-excluded-control")
    for rel in ("probes/R/bounds_control.py","briefs/R-bounds-control.md",
                "R-bounds-pilot-results.md"):
        path = AUDIT/rel
        oid = revision(path.parent,"hash-object","--no-filters",path.name)
        check(oid==revision(path.parent,"rev-parse","HEAD:./"+path.name),"changed "+rel)
        proof["blobs"][path.name] = oid
    check(proof["blobs"]["pilot.jsonl"]==PILOT_BLOB,"unexpected original pilot")
    events = [json.loads(s) for s in (AUDIT/"runs/R-bounds/pilot.jsonl").read_text().splitlines()]
    check(events[0]["stamp"]["plans"]==PILOT,"pilot pin")
    support = {cell:sum(e["row"]["label"]=="supported" for e in events[2:-1] if e["cell"]==cell)
               for cell in ("auto","autoomit")}
    check(support=={"auto":0,"autoomit":0},"unreconciled pilot")
    emit(event="start",stamp=proof,original_supported=support,original_gate_passed=False)


def frame(k,seed):
    # Empirical conditional treatment fractions are exact, including after shuffling.
    W = np.repeat([-1.,0.,1.],[500,1000,500])
    A = np.concatenate([np.arange(n)<a for n,a in ((500,k),(1000,500),(500,500-k))]).astype(int)
    rng = np.random.default_rng(seed)
    Y = rng.binomial(1,1/(1+np.exp(-(.5*A+1.5*W-.8*W**2))))
    order = rng.permutation(len(W))
    return W[order],A[order],Y[order]


def expected(k,bound):
    # Compute an ideal arm count from exact design counts. Symmetry interchanges the arms.
    a = k/500
    h = [1/max(a,.3),2,1/min(1-a,.7)] if bound=="tight" else [1/a,2,1/(1-a)]
    sizes = (k,500,500-k)
    c = sum(n*v**2 for n,v in zip(sizes,h,strict=True))**2 / sum(
        n*v**4 for n,v in zip(sizes,h,strict=True))
    low = k==40 and bound!="tight"
    check(c<110 if low else c>400,"insufficient design separation")
    return dict(ideal=c,low=low,clipped=1000 if bound=="tight" else 0,
                status=SPARSE if low else "influence_curve",
                label="supported" if bound=="auto" and not low else "experimental")


def compare(row,bound,want):
    problems = []
    if row["state"]!="issued" or row["support_row"]!="T01.binary":
        return ["issue/row"]
    if row["label"]!=want["label"]:
        problems.append("label")
    if row["status"]!=want["status"] or row["fit_status"]!=want["status"]:
        problems.append("status")
    if row["se"]<=0 or row["lo"]>=row["hi"] or not row["lo"]<=row["psi"]<=row["hi"]:
        problems.append("interval")
    count = row["count"]
    if count is None or (count<160)!=want["low"]:
        problems.append("floor")
    reason = row["reason"]
    if bound=="auto":
        if OPEN in reason:
            problems.append("truncation")
    else:
        if (reason.count(OPEN)!=1 or OPEN+str(PAIRS[bound]) not in reason or
            "first-order remainder" not in reason or "no longer doubly robust" not in reason):
            problems.append("truncation")
    if want["low"]:
        if (count is None or "F44" not in reason or
            f"about {count:.0f} effective rows (floor 160)." not in reason):
            problems.append("sparse")
    elif "F44" in reason or "floor 160" in reason:
        problems.append("sparse")
    if want["label"]=="supported" and "Row T01.binary covers this configuration." not in reason:
        problems.append("support")
    observed = row["warnings"]
    if want["clipped"]:
        if (len(observed)!=1 or not observed[0].startswith("PositivityWarning: 50.0%") or
            "[0.3, 0.7]" not in observed[0]):
            problems.append("warning")
    elif observed:
        problems.append("warning")
    return problems


def mutants(row,bound,want):
    # Require the corresponding test itself to fire, even on a dual-reason return.
    text = row["reason"]
    changes = {
        "label":dict(label="experimental" if row["label"]=="supported" else "supported"),
        "status":dict(status="influence_curve" if want["low"] else SPARSE),
        "floor":dict(count=1000. if want["low"] else 80.),
        "warning":dict(warnings=[] if want["clipped"] else ["PositivityWarning: unrelated"]),
        "truncation":dict(reason=(text+" "+OPEN if bound=="auto" else
                                   text.replace("no longer doubly robust",""))),
        "sparse":dict(reason=text.replace("F44","") if want["low"] else text+" F44"),
    }
    if want["label"]=="supported":
        changes["support"] = dict(reason="Unrelated limit.")
    return {key:key in compare(dict(row,**edit),bound,want) for key,edit in changes.items()}


def verify_weights(result,W,A,k,bound):
    lo = 5/(math.sqrt(2000)*math.log(2000)) if bound=="auto" else PAIRS[bound][0]
    check(max(abs(v-b) for v,b in zip(result.config.g_bounds,(lo,1-lo),strict=True))<1e-12,
          "unexpected resolved bounds")
    prop = result.nuisance.propensity
    P = np.asarray(prop.values)[:,[prop.column_for(0.),prop.column_for(1.)]]
    check(P.shape==(2000,2) and np.isfinite(P).all(),"invalid raw propensities")
    exact = .5+(.5-k/500)*W
    deviation = float(np.max(np.abs(P-np.column_stack((1-exact,exact)))))
    clipped = np.clip(P,lo,1-lo)
    share = int(np.any(P!=clipped,axis=1).sum())
    arm_counts = []
    for arm in (0,1):
        weights = 1/clipped[A==arm,arm]
        arm_counts.append(float(np.sum(weights**2)**2/np.sum(weights**4)))
    return dict(max_propensity_error=deviation,outside_rows=share,arm_counts=arm_counts)


def one(data,k,q,bound,j,fitseed):
    W,A,Y = data
    columns = {"W":W,"W2":W**2} if q=="correct" else {"W":W}
    df = pd.DataFrame({**columns,"A":A,"Y":Y})
    effect = cl.CausalStudy(df,design=cl.PointTreatment(treatment="A",outcome="Y",
                           adjustment=tuple(columns))).identify(cl.ATE(reference=0))
    result = effect.estimate(outcome_learner=LogisticRegression(C=np.inf,max_iter=500),
                             treatment_learner=LogisticRegression(C=np.inf,max_iter=500),
                             g_bounds=PAIRS[bound],cross_fit=False,random_state=fitseed)
    row = record(j,"ate",result)
    return row,result


def main(plans):
    preflight(plans)
    failures = 0
    attempts = 0
    for j,k in enumerate((125,40)):
        seed = 18300000+j
        fitseed = seed+100000
        data = frame(k,seed)
        for q in ("correct","wrong"):
            paired = {}
            for bound in PAIRS:
                attempts += 1
                want = expected(k,bound)
                out = dict(event="control",k=k,q=q,bound=bound,seed=seed,fitseed=fitseed,expected=want)
                started = time.monotonic()
                errors = []
                with warnings.catch_warnings(record=True) as seen:
                    warnings.simplefilter("always")
                    try:
                        row,fit = one(data,k,q,bound,j,fitseed)
                        out["row"] = row
                        row["warnings"] = [f"{w.category.__name__}: {w.message}"[:1000] for w in seen]
                        validate(row)
                        errors.extend(compare(row,bound,want))
                        measure = verify_weights(fit,*data[:2],k,bound)
                        out.update(measure)
                        if measure["max_propensity_error"]>.002 or measure["outside_rows"]!=want["clipped"]:
                            errors.append("propensities")
                        if row["count"] is None or abs(min(measure["arm_counts"])-row["count"])>1e-7:
                            errors.append("count reconstruction")
                        if any((c<160)!=want["low"] for c in measure["arm_counts"]):
                            errors.append("arm floor")
                        if not errors:
                            out["mutants"] = mutants(row,bound,want)
                            if not all(out["mutants"].values()):
                                errors.append("mutation")
                            paired[bound] = row["count"]
                            if "auto" not in paired:
                                errors.append("missing valid auto comparison")
                            elif bound=="mild" and abs(paired["auto"]-row["count"])>1e-7:
                                errors.append("nonbinding count")
                            elif bound=="tight" and abs(paired["auto"]-row["count"])<50:
                                errors.append("binding count")
                    except Exception as exc:
                        errors.append(problem(exc))
                    out["warnings"] = [f"{w.category.__name__}: {w.message}"[:1000] for w in seen]
                    if "row" in out and out["warnings"]!=out["row"]["warnings"]:
                        errors.append("additional instrument warning")
                failures += int(bool(errors))
                emit(**out,errors=errors,seconds=time.monotonic()-started,
                     peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    emit(event="end",attempts=attempts,failures=failures,original_gate_passed=False,
         production_released=False)
    check(attempts==12 and failures==0,"review control observations")


if __name__=="__main__":
    check(len(sys.argv)==2,"one plans SHA")
    main(sys.argv[1])
