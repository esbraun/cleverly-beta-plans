"""Fixed p13 summaries. Only complete non-pilot cells enter summarize."""
from collections import Counter
import math

import numpy as np
from scipy.stats import binom

from primary_main import rates, validate
from bounds_plan import CELLS, R, check


def flags(cell, r):
    """Hold anomalies for review independently of inclusion in coverage."""
    if r["state"]!="issued":
        return [r["state"]]
    found = []
    if r["support_row"]!="T01.binary" or not r["reason"]:
        found.append("row/reason")
    if r["status"]!="influence_curve" or r["fit_status"]!="influence_curve":
        found.append("status")
    if not (r["se"]>0 and r["lo"]<r["hi"] and r["lo"]<=r["psi"]<=r["hi"]):
        found.append("interval")
    opening = "The treatment mechanism is truncated at g_bounds="
    lo = CELLS[cell][0]
    text = r["reason"]
    if lo=="auto":
        if opening in text or r["label"]!="supported":
            found.append("auto reason/label")
    else:
        pair = f"({float(lo):.4g}, {1-float(lo):.4g})"
        if r["label"]!="experimental" or text.count(opening)!=1 or opening+pair not in text or (
                "no longer doubly robust" not in text or "first-order remainder" not in text):
            found.append("fixed reason/label")
    return found


def decision(stage, primary, hits, control, n):
    check(0<=control<=hits<=n, "control must be nested")
    base, short = rates(hits,n), rates(control,n)
    out = dict(coverage=base,shortened=short,loss=rates(hits-control,n),
               request_4R=False,screen="descriptive" if not primary else "insufficient")
    if n>=500 and primary:
        passes = short["upper"]<.948 and 20*(hits-control)>=n
        near = base["estimate"]<.95 and .948<=base["upper"]<=.952
        out.update(near=near,control_pass=passes,request_4R=(stage=="main" and near),
                   screen=("control failed" if not passes else
                           "pending 4R" if near and stage=="main" else
                           "inconclusive" if near else
                           "alarm" if base["upper"]<.948 else "no clear alarm"))
    return out


def group_rows(rows,group):
    if group=="pooled":
        return rows
    if group=="unclassified":
        return [r for r in rows if r["label"] not in ("supported","experimental")]
    return [r for r in rows if r["label"]==group]


def describe(stage, rows, group, primary, truth):
    chosen = group_rows(rows,group)
    issued = [r for r in chosen if r["state"]=="issued"]
    m = len(issued)
    hits = sum(r["lo"]<=truth<=r["hi"] for r in issued)
    # For malformed off-center intervals preserve the original hit and flag for review.
    shortened = sum(r["lo"]<=truth<=r["hi"] and
                    .75*r["psi"]+.25*r["lo"]<=truth<=.75*r["psi"]+.25*r["hi"] for r in issued)
    out = decision(stage,primary,hits,shortened,m)
    out.update(group=group,primary=primary,selected=rates(len(chosen),len(rows)),
               issued=rates(m,len(rows)),yield_all=rates(hits,len(rows)),
               issued_given_selected=rates(m,len(chosen)),
               below=rates(sum(r["hi"]<truth for r in issued),m),
               above=rates(sum(r["lo"]>truth for r in issued),m),
               states=dict(Counter(r["state"] for r in chosen)))
    if m:
        psi = np.asarray([r["psi"] for r in issued])
        sd = float(psi.std(ddof=1)) if m>1 else None
        bias = float(psi.mean()-truth)
        se = sd/math.sqrt(m) if sd is not None else None
        out.update(mean_error=bias,bias_mcse=se,sd=sd,
                   rms_se_over_sd=math.sqrt(sum(r["se"]**2 for r in issued)/m)/sd if sd else None)
        if m>=500 and primary and stage=="main":
            planted = bias+.05>3*se and bias-.05< -3*se
            out.update(bias_control=planted,shifted_errors=[bias+.05,bias-.05],
                       bias_screen=("inconclusive" if not se or not planted else
                                    "signal" if abs(bias)>3*se else "no signal"))
    return out


def summarize(stage,cell,rows,selected,truth,log):
    check(stage in ("main","confirm") and
          [r["rep"] for r in rows]==list(range(R[stage])), "incomplete cell")
    for r in rows:
        validate(r)
        check(r["key"]=="ate","unexpected target")
    problems = Counter(f for r in rows for f in flags(cell,r))
    warnings = Counter(w for r in rows for w in r["warnings"])
    log(event="review",attempts=len(rows),flags=problems,
        requires_review=bool(problems or warnings),
        warned=rates(sum(bool(r["warnings"]) for r in rows),len(rows)),
        warning_examples=warnings.most_common(5),
        statuses=Counter(r["fit_status"]+"/"+r["status"] for r in rows),
        reasons=Counter(r["reason"] for r in rows).most_common(5),
        exceptions=Counter(r["details"] for r in rows if r["details"]).most_common(5))
    for group in ("pooled","supported","experimental","unclassified"):
        log(event="comparison",**describe(stage,rows,group,group in selected,truth))


def planning():
    # Last hit count below the lower edge and at or below the upper edge.
    for m in (500,2000,4000,16000):
        a,b = (int(binom.ppf(.005,m,p))-1 for p in (.948,.952))
        b = min(b, math.ceil(.95*m)-1)
        check(rates(a,m)["upper"]<.948<=rates(a+1,m)["upper"] and
              rates(b,m)["upper"]<=.952<rates(b+1,m)["upper"], "boundary mismatch")
        for p in (.84,.885,.92,.93,.94,.95):
            yield dict(m=m,p=p,alarm_max=a,near_max=b,
                       direct=float(binom.cdf(a,m,p)),
                       near=float(binom.cdf(b,m,p)-binom.cdf(a,m,p)))


def controls():
    for m in (499,500,4000):
        red = decision("main",True,4*m//5,m//2,m)
        check((red["screen"]=="alarm")== (m>=500),"minimum count/alarm")
    pivot = int(binom.ppf(.005,4000,.95))
    for stage in ("main","confirm"):
        for shortened in (1500,pivot):
            d = decision(stage,True,pivot,shortened,4000)
            check(d["near"] and d["request_4R"]==(stage=="main") and
                  d["control_pass"]==(shortened==1500),"near/control")
    check(not decision("main",False,pivot,500,4000)["request_4R"],"nonprimary")
    rows = [dict(label="supported" if i<500 else "experimental",
                 state="issued" if i!=501 else "withheld",psi=.1+(-1)**i*.02,
                 lo=.09 if i<450 else .11, hi=.14,se=.02) for i in range(502)]
    rows[0].update(state="error",label="")
    rows[500].update(lo=.08)
    # One more supported issue and one invalid return.
    rows.extend([dict(rows[1]),dict(rows[2],state="invalid")])
    d = describe("main",rows,"supported",True,.1)
    check((d["coverage"]["n"],d["coverage"]["hits"],d["issued"]["n"],
           d["selected"]["hits"])==(500,450,504,501),"label/issuance filter")
    check(d["bias_control"] and d["bias_screen"]=="no signal","bias control")
    check("bias_screen" not in describe("confirm",rows,"supported",True,.1),
          "bias decision at confirmation")
    check(describe("main",rows,"pooled",True,.1)["coverage"]["n"]==501,"pooled")
    check(describe("main",rows,"experimental",False,.1)["coverage"]["hits"]==1,"experimental")
    check(describe("main",rows,"unclassified",False,.1)["coverage"]["estimate"] is None,
          "empty denominator")
