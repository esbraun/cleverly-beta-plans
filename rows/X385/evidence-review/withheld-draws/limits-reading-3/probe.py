import sys, json, sqlite3, contextlib, io
from pathlib import Path
from unittest.mock import patch
here=Path(__file__).parent
sys.path.insert(0,str(here/"replay"))
import inject
on=sys.argv[1]=="on"
if on: inject.install()
inject.observe(on)
import test_diagnostic as t, streams, worker, bands
from dataclasses import replace
import numpy as np

def rows(case):
    e=t.estimate(t.HELD,None) if on else t.estimate()
    q=t.estimate(name=t.OTHER)
    if case in ("identical collision","scaled collision","average collision"):
        t.row(e)
        def shown_ci(center,se):
            other=t.estimate(df=None if on else 18,value=center,variance=se**2)
            lo,hi=other.ci
            return np.array([center,se,lo,hi])
        if case=="identical collision": x=shown_ci(.5,.1)
        elif case=="scaled collision": x=2*shown_ci(.25,.05)
        else: x=(shown_ci(.4,.1)+shown_ci(.6,.1))/2
        return [dict(estimand=e.name,truth=.5,estimate=x[0],std_error=x[1],ci_lower=x[2],ci_upper=x[3],covered=1)]
    if case=="arm" and on: e=replace(e,inference="constant_arm_cell_plugin")
    if case=="both":
        return [t.row(e),t.row(t.estimate(t.HELD,None,name=t.OTHER) if on else q)]
    if case=="off band" and not on: bands.observations.append({"cell":"a"})
    if case=="extra off read" and not on: e.plugin_interval
    if case=="shown construction" and on:
        e=t.estimate(df=None)
        t.estimate(t.HELD,None)
    if case=="shown ci" and on:
        t.row(e)
        shown=t.estimate(df=None,value=.66)
        lo,hi=shown.ci
        return [dict(estimand=shown.name,estimate=shown.psi,std_error=shown.plugin_std_error,ci_lower=lo,ci_upper=hi,truth=.66,covered=1)]
    if case=="shown ci": return [t.row(t.estimate(value=.66),truth=.66)]
    if case=="80": e=replace(e,alpha=.2)
    if case=="bad df" and not on:
        lo,hi=replace(e,reference_df=8).ci
        return [t.row(e,ci_lower=lo,ci_upper=hi)]
    if case=="ambiguous" and on: t.row(replace(e,inference="influence_curve"))
    a=t.row(e)
    if case=="reorder": return [a,t.row(q)] if on else [t.row(q),a]
    if case=="count" and on: return [a,t.row(q)]
    if case=="contrast" and on: return [a,t.row(q,covered=0)]
    if case=="contrast": return [a,t.row(q)]
    if case=="round": a.update(ci_lower=round(a["ci_lower"],4),ci_upper=round(a["ci_upper"],4))
    if case=="infinite" and not on: a["ci_lower"]=float("inf")
    if case=="coverage": return [t.row(q,covered=int(not on))]
    if case=="twins":
        b=dict(a,covered=0)
        return [a,b] if on else [b,a]
    if case=="repeat reads": return [dict(a,estimate=(a["estimate"]+t.row(e)["estimate"])/2)]
    if case in ("scale","average","pretend"):
        for k in ("estimate","std_error","ci_lower","ci_upper","truth"):
            a[k] = a[k]*2 if case=="scale" else (a[k]+3*a[k])/2 if case=="average" else a[k]
        if case=="pretend": a["estimate"]+=.02
    return [a]

db=sqlite3.connect(here/"controls4.sqlite")
db.execute("create table if not exists draws(id text primary key,data text)")
for case in ("arm","identical collision","scaled collision","average collision","both","shown construction","shown ci","ambiguous","80","off band","extra off read","bad df","reorder","count","contrast","round","infinite","coverage","twins","repeat reads","scale","average","pretend","band output"):
    if not on: db.execute("insert into draws select id,data from saved where caseid=?",(case,))
    def fit(*args):
        if on: inject.flags.append("level")
        return rows(case)
    loop=dict(draw=np.random.default_rng,fit_one=fit,rows_at=None,cells_of=lambda key:[bands.S.FAMILY+"/x"])
    r={"family":"equal","cell":case,"stream":"s","state":"wait","class":"A"}
    binding=[(0,case!="band output",0,0,loop,[r])]
    with patch.object(streams,"binding",return_value=binding),contextlib.redirect_stdout(io.StringIO()):
        try: worker.run(t.SLUG,0,1,on,db)
        except RuntimeError as ex:
            assert "Class A rows differ" in str(ex),ex
            result="stop"
        else: result="accepted"
    if not on: print(case,result)
    db.execute("create table if not exists saved(caseid text,id text,data text)")
    if on: db.execute("insert into saved select ?,id,data from draws",(case,))
    if not on and case=="both": print(json.loads(db.execute("select data from draws").fetchone()[0])["on"]["moved"])
    db.execute("delete from draws")
    db.commit()




