"""GCP-only negative controls on artificial inputs, no study or timing."""
from contextlib import chdir
from copy import deepcopy
import json
import math
from tempfile import TemporaryDirectory
from unittest.mock import patch

import post_main_checks as prior
from post_main_checks import reject
from post_main_plan import GIB, KEYS, LABEL, at, floor_bytes, p, pilot, require
from post_routes_work import (balance_case, calibration, distance, inspect, refutation, route,
                              signature, SENSITIVITY)


def synthetic_measurements():
    key = ("balance","num","L0",10000,100)
    with TemporaryDirectory() as tmp, chdir(tmp):
        prior.synthetic_pair(key)
        env,*rows,end = map(json.loads,pilot.path(key).read_text().splitlines())
    for row in rows:
        row.setdefault("returned","synthetic")
    env["available"] = floor_bytes(key)
    answer = inspect(key,env,rows,end)
    require(not answer["alerts"] and answer["operation"]["regime"] is None, "baseline")
    reject(inspect,key,dict(env,available=env["available"]-1),rows,end)
    reject(inspect,key,dict(env,kind="cat"),rows,end)
    reject(inspect,key,dict(env,encoded=148),rows,end)
    changed = deepcopy(end)
    changed["stages"]["balance"]["warm"]["overhead"] = .125
    reject(inspect,key,env,rows,changed)
    for i, patch_row in [(1,dict(actual=0,calls=0,fits=[],learner=0.,overhead=.25)),
                         (1,dict(width=99)), (2,dict(design_bytes=8)), (2,dict(refits=1)),
                         (2,dict(peak=101)), (2,dict(failed=1)), (4,dict(i=2)),
                         (0,dict(calls=1,learner=.125,overhead=.125))]:
        altered = deepcopy(rows)
        altered[i].update(patch_row)
        reject(inspect,key,env,altered,end)
    for row in rows[2::2]:
        row.update(calls=1,learner=.125,overhead=.125)
    changed = p.summary(env,rows,100,10.)
    answer = inspect(key,env,rows,changed)
    require(len(answer["alerts"])==4 and answer["stages"]["balance"]["warm"]["overhead"]==.125,
            "prediction-only")
    require(answer["stages"]["balance"]["warm"]["learner"]==.125,"prediction time")
    return key


def serial():
    prev = dict(seed=402, expected_refits=60, refits=0, calls=0, min=240, max=240,
                tests=[[t,20,20,80,80,"exact"] for t in p.TESTS])
    row = dict(seed=402, tests=[[t,20,0,True] for t in p.TESTS], actual=240, failed=0,
               fits_by_refit=[4]*60, refits=60)
    require(refutation(prev,row)["subset"]["actual"]==80,"serial")
    for mutation in (dict(fits_by_refit=[3]*20+[5]*20+[4]*20), dict(refits=59),
                     dict(refits=61), dict(seed=404), dict(failed=1),
                     dict(tests=row["tests"][::-1]),dict(tests=[[t,20,0,False] for t in p.TESTS])):
        reject(refutation,prev,dict(row,**mutation))
    reject(refutation,dict(prev,refits=1),row)
    for lo, hi, found, agrees, alert in [(0,4,1,True,False),(1,4,0,False,True),
                                         (4,4,8,False,False),(4,4,9,False,True),
                                         (4,4,2,False,False),(4,4,1,False,True)]:
        x = distance(lo,hi,found)
        require((x["agrees"],x["beyond_two"])==(agrees,alert),"bound")


def controls(key):
    from post_routes import exceptions, segments, summaries
    note = dict(label=LABEL(key),reason="test",review="control")
    reject(exceptions,[note,note])
    require([balance_case(n,100,100)["regime"] for n in (1000,10000,30000)] ==
            ["full","reduced","normal_large"],"reference change")
    require(balance_case(10000,100,100)["width"]==606,"layout")
    require([calibration(8,2,w)["regime"] for w in (0,500000,1000000,1000001)] ==
            ["zero_work","full","reduced","chi_square_large"],"calibration limits")
    require(calibration()["regime"]=="unresolved" and calibration(0,0,0)["regime"]=="omitted",
            "missing work")
    row = dict(stage="sensitivity",i=0,reports=[[[n,"completed",True] for n in SENSITIVITY]])
    require(signature([route(key,row)])["regime"] is None,"nested search")
    reject(route,key,dict(row,reports=[[]]))
    reject(route,key,dict(stage="plot_balance",i=0,returned="Figure",axes=1,drawn=0))
    crossing = route(key,dict(stage="tipping_gamma",i=0,returned="NoneType",crossing=None))
    require(crossing["reasons"],"no crossing")
    fixed = route(key,dict(stage="marginal_bounds",i=0,rows=3))
    changed = dict(fixed,solver_or_policy="alternate solver")
    require(signature([fixed,changed])["regime"] is None,"within-cell solver")
    points = [dict(size=x,label=str(x),regime=signature([fixed])["regime"],overhead=x*x,rise=x)
              for x in (1,2,4,8,16)]
    points[1]["rise"] = 0
    for alternate in [None,signature([changed])["regime"]]:
        points[3]["regime"] = alternate
        result = segments(points)
        require(len(result)==(2 if alternate is None else 3) and
                math.isclose(result[0]["overhead"]["slope"],2) and
                "withheld" in result[0]["rise"] and
                all("withheld" in x["overhead"] for x in result[1:]),"segment split")
    for pt in points:
        pt["regime"] = balance_case(pt["size"]*1000,100,100)["regime"]
    require("withheld" in segments(points[:2])[0]["overhead"],"two sizes")
    for pt, n in zip(points,(1000,10000,30000)):
        pt["regime"] = balance_case(n,100,100)["regime"]
    require(len(segments(points[:3]))==3,"cap split")
    pending = {k:dict(label=LABEL(k), state="pending", operation=dict(regime=None,reasons=["pending"]))
               for k in KEYS.values()}
    axes = list(summaries(pending))
    require(len(axes)==128 and all(r.get("extrapolation") is None and not r.get("segments")
                                   for r in axes),"no invented axes")


def watchdog():
    # Drive the original poll guard without spawning a process or entering a fit.
    from types import SimpleNamespace
    memory = SimpleNamespace(total=32*GIB,available=3*GIB)
    child = SimpleNamespace(pid=1,poll=lambda:0,wait=lambda timeout:0)
    pipe = SimpleNamespace(poll=lambda interval:False)
    def status(now, rss, available):
        memory.available = available
        with patch.object(p.h.psutil,"virtual_memory",return_value=memory), \
             patch.object(p.h.psutil,"Process",return_value=None), \
             patch.object(p.h,"rss",return_value=(rss,0)), patch.object(p,"clock",return_value=now):
            return p.monitor(child,pipe,0,0,None,None)[0]
    require(status(3300,1,3*GIB)=="timed_out" and status(1,29*GIB,3*GIB)=="harness_guard"
            and status(1,1,3*GIB-1)=="harness_guard" and status(3299,29*GIB-1,3*GIB)=="crashed",
            "live monitor boundaries")


def checks():
    pilot.synthetic()
    prior.checks()
    controls(synthetic_measurements())
    serial()
    watchdog()
