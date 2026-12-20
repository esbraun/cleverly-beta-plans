"""X165 run-only driver. No pilot, confirmation or replacement paths."""
from collections import Counter
from functools import lru_cache

import long_sampling as pilot
from long_sampling_transport import capture, check, log, run, validate_attempt
from long_sampling_worker import CELLS, OUT, STEP

FILES = ("probes/R/long_sampling_main.py","probes/R/long_sampling_worker.py",
         "briefs/R-long-sampling-x165.md")


@lru_cache(maxsize=1)
def conditional():
    prob,truth = capture(pilot.truths)
    check(abs(prob[0]-truth["conditional_k6"])<1e-13, "conditional mass")
    return prob


def ids(meta):
    case = meta["cell"]
    for i in range(meta["start"],meta["stop"]):
        seed = meta["base"]+i
        yield case, seed, i if case=="weak" else seed+1000000


def attempts(meta):
    for case,seed,fit_seed in ids(meta):
        args = (case,seed,fit_seed,conditional() if case=="tail" else None)
        yield [case,seed,fit_seed],pilot.sn_attempt,args


def validate(meta,rows):
    for r,ident in zip(rows,ids(meta),strict=True):
        check((r["case"],r["seed"],r["fit_seed"])==ident and r["row"]=="X165"
              and r["n"]==2000, "X165 identity")
        counts = r["counts"]
        check(len(counts)==4 and all(type(v) is int and v>=0 for v in counts)
              and sum(counts)==2000 and r["k"]==counts[2], "counts")
        pairs = [counts[:2],counts[2:],[sum(counts[:2]),sum(counts[2:])]]
        info = min(a*b/(a+b) if a+b else 0. for a,b in pairs)
        check(abs(info-r["information"])<1e-12, "cell information")
        validate_attempt(r,pilot.SN_KEYS)


def summarize(cell,rows,truth):
    from scipy.stats import binomtest
    check(len(rows)==CELLS[cell][0],"incomplete inventory")
    holds = []
    if cell=="tail":
        k = sum(r["k"]==6 for r in rows)
        p = truth["conditional_k6"]
        observed = binomtest(k,len(rows),p,alternative="two-sided").pvalue
        stuck = binomtest(len(rows),len(rows),p,alternative="two-sided").pvalue
        log("sampler",cell=cell,total=len(rows),six=k,expected=p,
            exact_p=observed,stuck_p=stuck,below_six=sum(r["k"]<6 for r in rows))
        if observed<=.001 or stuck>.001 or any(r["k"]<6 for r in rows):
            holds.append("tail sampler")
    refusals, warning_counts, flags = Counter(), Counter(), Counter()
    states = {k:Counter() for k in pilot.SN_KEYS}
    for r in rows:
        warning_counts.update(r["warnings"])
        if "refusal" in r:
            if (r["refusal"]=="DataError" and "node 2 (A2)" in r["message"]
                    and "A1" in r["message"] and r["information"]<5
                    and ("not identified" if r["k"]==0 else "too weakly identified") in r["message"]):
                refusals["missing" if r["k"]==0 else "floor"]+=1
            else:
                refusals[r["refusal"]]+=1
                flags["review refusal"]+=1
            continue
        if r["information"]<5 or r["k"]<6:
            flags["below floor accepted"]+=1
        for name,e in r["estimates"].items():
            states[name][e["label"]+"/"+e["status"]+("/issued" if e["issued"] else "/withheld")]+=1
            if not (e["label"]=="supported" and e["row"]=="G42.two_nodes" and
                    e["status"]=="influence_curve" and e["issued"]):
                flags["review reporting"]+=1
    log("inventory",cell=cell,total=len(rows),refusals=refusals,states=states,
        warning_events=warning_counts,flags=flags,holds=holds,
        review_required=bool(holds or flags),performance="deferred until global reconciliation")


if __name__=="__main__":
    run(OUT,CELLS,STEP,FILES,attempts,validate,summarize)
