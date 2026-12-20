"""Frozen readout for complete X158 cells. Never use on pilot draws."""
from collections import Counter
import math

import numpy as np
from scipy.stats import beta, binom

from dose_plan import MSM, TOTAL, check


def rate(h,n):
    check(0<=h<=n,"bad numerator")
    if not n:
        return dict(hits=0,m=0,p=None,mcse=None,lo=None,hi=None)
    p = h/n
    return dict(hits=h,m=n,p=p,mcse=math.sqrt(p*(1-p)/n),
                lo=0. if h==0 else float(beta.ppf(.005,h,n-h+1)),
                hi=1. if h==n else float(beta.ppf(.995,h+1,n-h)))


def mean(values):
    n = len(values)
    return dict(mean=float(np.mean(values)) if n else None,
                mcse=float(np.std(values,ddof=1)/math.sqrt(n)) if n>=2 else None)


def bias(values,target,judge):
    delta = np.asarray(values)-target
    result = mean(delta)
    if judge and len(delta)>=2 and result["mcse"]>0:
        line = 3.5*result["mcse"]
        moved = result["mean"] + 2*result["mcse"]*math.sqrt(len(delta))
        result.update(shifted_control=abs(moved)>line,
                      flag=abs(result["mean"])>line if abs(moved)>line else None)
    return result


def sign_check(values,lower):
    # [x_(j), x_(m-j+1)] has at least 99% coverage for a population median.
    x = sorted(values)
    m = len(x)
    j = int(binom.ppf(.005,m,.5)) if m else 0
    lo,hi = (x[j-1],x[m-j]) if j else (None,None)
    return dict(median=float(np.median(x)) if m else None,lo=lo,hi=hi,
                fraction_lt=rate(sum(int(v<.1) for v in x),m),
                resolved=bool(j and (hi<.1 if lower else lo>=.1)))


def decision(h,short,n,stage,primary):
    check(0<=short<=h<=n,"non-nested intervals")
    actual = rate(h,n)
    control = rate(short,n)
    out = dict(coverage=actual,shortened=control,decision="descriptive",request_4R=False)
    if not primary:
        return out
    if n<500:
        out["decision"] = "insufficient"
        return out
    passed = control["hi"]<.948 and 20*(h-short)>=n
    near = 20*h<19*n and .948<=actual["hi"]<=.952
    trigger = stage=="main" and near
    out.update(control_pass=passed,near=near,request_4R=trigger)
    if trigger:
        out["decision"] = "pending_4R"
    elif not passed:
        out["decision"] = "inconclusive_control"
    elif near:
        out["decision"] = "inconclusive_confirmation"
    elif actual["hi"]<.948:
        out["decision"] = "clear_alarm"
    else:
        out["decision"] = "no_alarm"
    return out


def spread(psi,se,judge):
    n = len(psi)
    out = dict(mean_se=float(np.mean(se)) if n else None,
               population_sd=float(np.std(psi)) if n else None,
               sd=float(np.std(psi,ddof=1)) if n>=2 else None)
    if n<3 or not out["sd"]:
        return out
    q = out["mean_se"]/out["sd"]
    out.update(q=q,legacy_ratio=out["mean_se"]/out["population_sd"])
    loo = []
    for i in range(n):
        s = float(np.std(psi[:i]+psi[i+1:],ddof=1))
        if not s:
            out.update(degenerate=True)
            return out
        loo.append(float(np.mean(se[:i]+se[i+1:]))/s)
    # A constant leave-one-out vector can have spurious variance from summation.
    if max(loo)-min(loo) <= 64*np.finfo(float).eps*max(map(abs,loo)):
        out.update(degenerate=True, flag=None)
        return out
    jack = float(np.std(loo)*math.sqrt(n-1))
    influence = max(abs(v-q) for v in loo)
    out.update(jack_mcse=jack,max_delete_change=influence)
    if judge:
        control = (q+3*jack)/4<.80
        out.update(shrink_control=control,flag=(q+3*jack<.80 if
                   control and jack>0 and influence<=.10 else None))
    return out


def compare(other,matched,log):
    base = matched["coarse"]
    changed = matched[other]
    check(len(base)>=len(changed),"paired prefix")
    for j in (0,1):
        for key in ("psi","se"):
            diffs = []
            for r,s in zip(base[:len(changed)],changed,strict=True):
                check((r["i"],r["seed"],r["fitseed"])==(s["i"],s["seed"],s["fitseed"]),
                      "paired seeds")
                if r["state"]==s["state"]=="fit":
                    x,y = r["rows"][j],s["rows"][j]
                    if x["issued"] and y["issued"]:
                        diffs.append((y[key]-x[key])/x["se"])
            log(event="paired",other=other,coefficient=j,quantity=key,n=len(diffs),
                delta=mean(diffs),absolute_max=max(map(abs,diffs),default=None),
                inspect=sum(abs(x)>.01 for x in diffs),mutated=sum(abs(x+.1)>.01 for x in diffs))


def interval_rows(rows,target,R,primary,stage):
    issued = [x for x in rows if x["issued"]]
    n = len(issued)
    h = short = left = right = 0
    paired = []
    steps = 0
    for x in issued:
        a,b = x["ci"]
        yes = int(a<=target<=b)
        h += yes
        short += int(.75*x["psi"]+.25*a<=target<=.75*x["psi"]+.25*b)
        left += int(target<a)
        right += int(target>b)
        os_hit = int(abs(x["os"]-target)<=1.96*x["os_se"])
        steps += os_hit
        paired.append(os_hit-yes)
    result = decision(h,short,n,stage,primary)
    result.update(label_frequency=rate(len(rows),R),issued=rate(n,R),yield_all=rate(h,R),
                  withheld=len(rows)-n,truth_below=rate(left,n),truth_above=rate(right,n),
                  one_step=rate(steps,n),paired_gap=mean(paired),
                  bias=bias([x["psi"] for x in issued],target,primary and n>=500))
    return result


def validity_holds(anomaly_count,gates,mutation):
    holds = ["attempt_review"] if anomaly_count else []
    holds.extend(k for k,v in gates.items() if not v["resolved"])
    if mutation["lo"] is None or mutation["lo"]<=.5:
        holds.append("density_mutation")
    return holds


def summarize(stage,cell,records,selected,truth,log,*,anomaly_count):
    R = TOTAL[stage][cell]
    check([r["i"] for r in records]==list(range(R)),"incomplete cell")
    ok = [r for r in records if r["state"]=="fit"]
    log(event="attempts",R=R,states={s:rate(sum(r["state"]==s for r in records),R)
        for s in ("fit","refused","error")},warned=rate(sum(bool(r["warnings"]) for r in records),R),
        examples=Counter(r["details"] for r in records if r["state"]!="fit").most_common(5))
    if cell in MSM:
        for j,t in enumerate(truth["integral"]):
            points = [r["rows"][j] for r in ok]
            issued = [x for x in points if x["issued"]]
            values = [x["psi"] for x in issued]
            se = [x["se"] for x in issued]
            judge = stage=="fresh" and len(issued)==R
            log(event="msm",coefficient=j,target=t,issued=rate(len(issued),R),
                labels=dict(Counter(x["label"] for x in points)),
                bias=bias(values,t,judge),legacy_bias=bias(values,truth["legacy"][j],False),
                spread=spread(values,se,judge))
        return
    gates = {"density":sign_check([r["density_error"] for r in ok],True)}
    if cell=="a2":
        for prop in ("os","noR","flip"):
            interior = [r["rows"][0] for r in ok]
            gates[prop] = sign_check([abs(x["psi"]-x[prop])/x["os_se"] for x in interior],
                                     prop=="os")
    mutation = rate(sum(r["wrong_density_in_band"]<.5 for r in ok),len(ok))
    holds = validity_holds(anomaly_count,gates,mutation)
    log(event="instruments",gates=gates,density_mutation=mutation,validity_holds=holds)
    for j,(h,d,t) in enumerate(truth["smooth"]):
        points = [r["rows"][j] for r in ok]
        log(event="support",index=j,h=h,d=d,truth=t,
            reasons=dict(Counter(x["reason"] for x in points)),
            statuses=dict(Counter(x["inference"] for x in points)),
            below=rate(sum(x["below"] for x in points),len(points)),
            window_alone=rate(sum(x["window"]<60<=x["kish"] for x in points),len(points)),
            capped=rate(sum(x["capped"]>0 for x in points),len(points)))
        for label in ("all","supported","experimental"):
            group = [x for x in points if label=="all" or x["label"]==label]
            primary = label=="supported" and j in selected
            result = interval_rows(group,t,R,primary,stage)
            if primary and cell in ("a2","a4") and stage=="main":
                coverage = result["coverage"]
                result["A1"] = ("insufficient" if coverage["m"]<3000 else
                                "below_92" if coverage["p"]<.92 else
                                "below_93" if coverage["p"]<.93 else "at_least_93")
            log(event="pair",index=j,h=h,d=d,label=label,primary=primary,
                validity_holds=holds,screen_only=True,**result)
