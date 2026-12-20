"""X164 paired historical and numeric-twin diagnostic transport. No primary alarms."""
from collections import Counter
from itertools import product
import sys

import long_sampling as pilot
from long_sampling_panel_worker import CELLS, OUT, STEP
from long_sampling_transport import check, log, run, validate_attempt

FILES = ("probes/R/long_sampling_panel.py","probes/R/long_sampling_panel_worker.py",
         "probes/R/long_sampling_worker.py","briefs/R-long-sampling-x164.md")
CONFIG = {"q05":(32000,("auto","old","small")), "twin":(8000,("auto","old","explicit"))}
TARGETS = ("always","never","contrast")


def ids(meta):
    n, arms = CONFIG[meta["cell"]]
    seeds = range(meta["base"]+meta["start"], meta["base"]+meta["stop"])
    for seed,method,fold,arm in product(seeds,("LTMLE","SDR"),(1,5),arms):
        yield n,seed,method,fold,arm


def attempts(meta):
    for ident in ids(meta):
        n,seed,method,fold,arm = ident
        yield ident,pilot.panel_attempt,("a1",n,seed,fold,getattr(pilot,method),arm)


def validate(meta,rows):
    followers = {}
    refs = {}
    flags = Counter()
    triggers = Counter()
    for r,ident in zip(rows,ids(meta),strict=True):
        n,seed,method,fold,arm = ident
        check((r["n"],r["seed"],r["method"],r["folds"],r["arm"])==ident
              and r["row"]=="X164" and r["law"]=="a1", "X164 identity")
        check(set(r["followers"])=={"never","always"} and
              followers.setdefault(seed,r["followers"])==r["followers"],"follower discrepancy")
        validate_attempt(r,TARGETS)
        if "refusal" in r:
            flags["review refusal"] += 1
            continue
        clips = r["clipping"]
        check(set(clips)=={"always","never"} and r["resolved"][1]==1., "clipping fields")
        if arm=="small" and any(c["max_share"]>0 for c in clips.values()):
            flags["small bound clips"]+=1
        blocked = {}
        for name in TARGETS:
            e = r["estimates"][name]
            if e["label"]!="experimental":
                flags["review label"]+=1
            levels = (name,) if name!="contrast" else ("always","never")
            t1 = any(clips[v]["max_share"]>.05 for v in levels)
            t2 = (arm=="auto" and any(clips[v]["min_bounded"]<.01 for v in levels)
                  and e["variance_rel_sd"]>.125)
            inherited = name=="contrast" and any(blocked[v] for v in levels)
            blocked[name] = t1 or t2 or inherited
            expected = "truncated_cumulative_plugin" if blocked[name] else "influence_curve"
            if blocked[name]==e["issued"] or e["status"]!=expected:
                flags["review status"]+=1
            if not e["issued"] and "PositivityWarning" not in r["warnings"]:
                flags["missing warning"]+=1
            trigger = "T1" if t1 else "T2" if t2 else "inherited" if inherited else "clear"
            triggers[trigger]+=1
            pair = seed,method,fold,name
            if arm=="auto":
                refs[pair] = (r["resolved"], e, trigger)
            elif arm=="explicit":
                if pair not in refs:
                    flags["unpaired twin"]+=1
                    continue
                bounds,base,why = refs[pair]
                if bounds!=r["resolved"] or (base["psi"],base["plugin"])!=(e["psi"],e["plugin"]):
                    flags["identity mismatch"]+=1
                if base["issued"]!=e["issued"]:
                    triggers["twin changes issuance"]+=1
                    if not e["issued"] or why not in ("T2","inherited"):
                        flags["unexpected twin change"]+=1
    # Raw files remain authoritative. This same check runs on fresh verification.
    if "--verify" in sys.argv:
        log("inspection",cell=meta["cell"],chunk=meta["chunk"],flags=flags,triggers=triggers)


def no_partial_summary(*args):
    raise ValueError("reconcile all workers before a separate readout")


if __name__=="__main__":
    run(OUT,CELLS,STEP,FILES,attempts,validate,no_partial_summary)
