"""X182-F5. Original p13 law with arm-count and warning checks on every fresh fit."""
from collections import Counter
import math
import warnings

import numpy as np

from bounds_control import OPEN, PAIRS, SPARSE, one
from bounds_plan import BASE, CELLS, R, check
from bounds_stats import describe
from primary_main import blank, problem, rates, validate

FIRST = dict(BASE,prospective=18500000)
COUNT = dict(R,prospective=40)


def option(cell):
    return {"auto":"auto","0.3":"tight","0.05":"mild"}[CELLS[cell][0]]


def interval_ok(r):
    return (r["state"]=="issued" and r["supplies_inference"] is True and r["se"]>0
            and r["lo"]<r["hi"] and r["lo"]<=r["psi"]<=r["hi"])


def attempt(stage,cell,i):
    check(stage in ("prospective","main","confirm") and 0<=i<COUNT[stage],"attempt range")
    seed = FIRST[stage]+i
    key = option(cell)
    r = blank(i,"ate")
    item = dict(seed=seed,fitseed=seed+100000,counts=None,outside=None,problem="")
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            rng = np.random.default_rng(seed)
            w = rng.normal(size=2000)
            a = rng.binomial(1,1/(1+np.exp(-2*w)))
            y = rng.binomial(1,1/(1+np.exp(-(.5*a+1.5*w-.8*(w**2)))))
            r,fit = one((w,a,y),None,CELLS[cell][1],key,i,seed+100000)
            lo = 5/(math.sqrt(2000)*math.log(2000)) if key=="auto" else PAIRS[key][0]
            check(max(abs(b-v) for b,v in zip(fit.config.g_bounds,(lo,1-lo),strict=True))<1e-12,
                  "resolved bounds")
            prop = fit.nuisance.propensity
            raw = np.asarray(prop.values)[:,[prop.column_for(0.),prop.column_for(1.)]]
            check(raw.shape==(2000,2) and np.isfinite(raw).all() and
                  np.max(abs(raw.sum(axis=1)-1))<1e-10 and np.min(raw)>=0,"raw propensities")
            clipped = np.clip(raw,lo,1-lo)
            counts = []
            for arm in (0,1):
                weights = 1/clipped[a==arm,arm]
                counts.append(float(np.sum(weights**2)**2/np.sum(weights**4)))
            item.update(counts=counts,outside=int(np.any(raw!=clipped,axis=1).sum()))
        except Exception as exc:
            item["problem"] = problem(exc)
            if r["state"]=="error":
                r["details"] = item["problem"]
        r["warnings"] = [f"{v.category.__name__}: {v.message}"[:1000] for v in seen]
    return dict(item,row=r)


def validate_item(item,stage,i):
    check(set(item)=={"row","counts","outside","seed","fitseed","problem"},"item keys")
    r = item["row"]
    validate(r)
    seed = FIRST[stage]+i
    check((r["rep"],r["key"],item["seed"],item["fitseed"])==(i,"ate",seed,seed+100000)
          and type(item["seed"]) is int and type(item["fitseed"]) is int,"seed or index")
    check(type(item["problem"]) is str,"problem")
    if item["problem"]:
        check(item["counts"] is None and item["outside"] is None,"inconsistent failure")
    else:
        check(type(item["counts"]) is list and len(item["counts"])==2 and
              all(type(x) is float and math.isfinite(x) for x in item["counts"])
              and type(item["outside"]) is int and 0<=item["outside"]<=2000,"diagnostics")


def issues(cell,item):
    r = item["row"]
    if item["problem"] or r["state"]!="issued":
        return ["instrument" if item["problem"] else r["state"]]
    result = []
    if not interval_ok(r) or r["support_row"]!="T01.binary":
        result.append("interval/row")
    counts = item["counts"]
    c = min(counts)
    if not 1-1e-8<=c<=max(counts)<=2000+1e-8 or r["count"] is None or abs(c-r["count"])>1e-7:
        result.append("count")
    sparse = c<160
    status = SPARSE if sparse else "influence_curve"
    if (r["fit_status"],r["status"])!=(status,status):
        result.append("status")
    key = option(cell)
    fixed = key!="auto"
    text = r["reason"]
    if r["label"]!=("experimental" if sparse or fixed else "supported"):
        result.append("label")
    if sparse:
        if "F44" not in text or r["count"] is None or f"about {r['count']:.0f} effective rows (floor 160)." not in text:
            result.append("floor")
    elif "F44" in text or "floor 160" in text:
        result.append("floor")
    if fixed:
        if text.count(OPEN)!=1 or OPEN+str(PAIRS[key]) not in text or (
                "first-order remainder" not in text or "no longer doubly robust" not in text):
            result.append("truncation")
    elif OPEN in text or (not sparse and "Row T01.binary covers this configuration." not in text):
        result.append("auto")
    share = item["outside"]/2000
    lo = PAIRS[key][0] if fixed else 5/(math.sqrt(2000)*math.log(2000))
    expected = (f"PositivityWarning: {share:.1%} of units have an estimated treatment probability "
                f"outside the truncation bounds [{lo:.4g}, {1-lo:.4g}] for at least one arm.")
    notes = r["warnings"]
    if (share>.05 and (len(notes)!=1 or not notes[0].startswith(expected))) or (share<=.05 and notes):
        result.append("warning")
    return result


def report(stage,cell,items,groups,t,log):
    check(stage in ("main","confirm") and len(items)==COUNT[stage],"partial read")
    rows = []
    holds = Counter()
    for i,item in enumerate(items):
        validate_item(item,stage,i)
        holds.update(issues(cell,item))
        rows.append(item["row"])
    issued = [r for r in rows if r["state"]=="issued"]
    supported = sum(r["label"]=="supported" for r in issued)
    n = len(rows)
    log(event="review",attempts=n,holds=holds,requires_review=bool(holds),
        supported_issued=rates(supported,n),all_issued_experimental=bool(issued) and
        all(r["label"]=="experimental" for r in issued),
        statuses=Counter(r["fit_status"]+"/"+r["status"] for r in rows),
        warned=rates(sum(bool(r["warnings"]) for r in rows),n),
        warning_examples=Counter(w for r in rows for w in r["warnings"]).most_common(5),
        reasons=Counter(r["reason"] for r in rows).most_common(5),
        exceptions=Counter(d for m in items if (d:=m["problem"] or m["row"]["details"])).most_common(5))
    for g in ("pooled","supported","experimental","unclassified"):
        stats = describe(stage,rows,g,g in groups,t)
        # Always preserve a near-line trigger even when a separate hold bars interpretation.
        can_judge = (g in groups and not holds and stats.get("control_pass") is True
                     and stats["coverage"]["n"]>=500)
        log(event="comparison",interpretation_held=not can_judge,**stats)
