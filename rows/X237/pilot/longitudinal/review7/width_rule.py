"""Prototype of plan-b rev 7's width rule: strip, today's function, write again.
Run from cleverly-tmle 40bdbdc3: OMP_NUM_THREADS=1 .venv/bin/python <path>/width_rule.py"""
from dataclasses import dataclass, field, replace, fields
from cleverly import _support as S
from cleverly._support import RATE_CONDITION_SENTENCE as RATE, registered_rows, Classification
from cleverly.estimators._arm_leverage import _noted
rows={r.id:r for r in registered_rows()}
@dataclass(frozen=True)
class W:                       # one ratio past its limit
    role:str; visit:int; horizon:int; excess:float
@dataclass(frozen=True)
class Sup(S.Support):
    wide: tuple=field(default=(),compare=False,repr=False)
    base: object=field(default=None,compare=False,repr=False)
S.Support=Sup                  # today's functions now build the wider record
import cleverly.estimators._arm_leverage as AL
PAIRS={}                       # (row, kind, interval) -> set of (role, visit, horizon)
SENT="WIDTH["
def bare(r): return r.base if r.base is not None else r
def add(r,wide,kind,interval):
    if not wide: return r
    r=replace(r,wide=wide,base=None)
    if interval=="point": return r
    left=[w for w in wide if not any(w.role==p[0] and w.visit>=p[1] and w.horizon>=p[2] for p in PAIRS.get((r.row,kind,interval),()))]
    if not left: return r
    s=f"{SENT}{len(left)}]."
    if r.label=="supported":
        return Sup("experimental"," ".join([s,*S.kept_conditions(r)]),row=r.row,limits=r.limits,wide=wide,base=r)
    return replace(r,reason=f"{r.reason} {s}",base=r)
def union(rs): return tuple(dict.fromkeys(w for r in rs for w in r.wide))
def comb(rs,kind,interval,wkind=None): return add(S.combine_support([bare(r) for r in rs],kind),union(rs),wkind or kind,interval)
def target(r,t,interval,kind): return add(S.qualify_target(bare(r),t,interval),r.wide,kind,interval)
def before(r): return replace(S.before_target_check(bare(r)),wide=r.wide)
def replay(r,reason,kind,interval): return add(S.replay_support(bare(r),reason),r.wide,kind,interval)
def noted(r,kind): return add(_noted(bare(r),"note.",True),r.wide,kind,"wald")
def band(cl,rs,targets,kind="band"):
    row=cl.row; m=frozenset(targets)
    if m and m in row.measured_bands: rs=[before(r) for r in rs]
    return add(S.band_support(cl,"influence_curve",[bare(r) for r in rs],kind=kind,options=row.band_options[0],draws=100000,targets=targets),union(rs),kind,"wald")
def show(name,today,new):
    n=new.reason.count(SENT); stripped=new.reason.replace(SENT,"")
    kept=all(p in new.reason for p in ([today.reason] if today.label=="experimental" else []))
    print(f"{name:44s} today={today.label:12s} new={new.label:12s} width sentences={n} today's text kept={kept}")
def sup(rid): 
    r=rows[rid]; return Sup("supported",f"Row {rid} covers this configuration. {RATE}",r.evidence,row=rid,limits=r.limits)
trunc="The fit truncates at 0.2."
mb=[r for r in rows.values() if r.measured_bands and r.key.kind!="point"]
for state in ("narrow","pair","wide"):
    print("==",state)
    for rid in ("G01","G11.nodes4"):
        wide=() if state=="narrow" else (W("node",4,4,1.5),)
        PAIRS.clear()
        if state=="pair":
            PAIRS[(rid,"wald","wald")]={("node",4,4)}
            PAIRS[(rid,"restricted_mean","wald")]={("node",4,4)}
        r=rows[rid]; s=sup(rid); good=next(iter(r.targets))if r.targets else None
        un=S.qualify_target(s,None,"wald")
        L=add(s,wide,"wald","wald"); U=add(un,wide,"wald","wald")
        show(rid+" measured level",s,L); show(rid+" unmeasured level",un,U)
        show(rid+" derived, unmeasured",S.combine_support([un,un],"derived"),comb([U,U],"derived","wald"))
        show(rid+" derived, own target failed",S.qualify_target(S.combine_support([s,s],"derived"),None,"wald"),target(comb([L,L],"derived","wald"),None,"wald","derived"))
        show(rid+" replay past bound",S.replay_support(s,trunc),replay(L,trunc,"wald","wald"))
        show(rid+" replay past bound, unmeasured",S.replay_support(un,trunc),replay(U,trunc,"wald","wald"))
        same=replay(U,None,"wald","wald"); print("   replay at fitted bound identical:",all(getattr(same,f.name)==getattr(U,f.name) for f in fields(Sup)))
        show(rid+" sparse note",_noted(un,"note.",True),noted(U,"wald"))
        ww=add(s,wide,"wald","point"); show(rid+" withheld",s,ww); show(rid+" withheld then shown",s,replay(ww,None,"wald","wald"))
        show(rid+" derived of two withheld",s,comb([ww,ww],"derived","point"))
        if "restricted_mean" in r.kinds:
            show(rid+" restricted mean of unmeasured",S.combine_support([S.before_target_check(un)]*2,"restricted_mean"),comb([before(U)]*2,"restricted_mean","wald"))
        if r.band_options:
            c=Classification(key=r.key,row=r)
            show(rid+" band, unmeasured",S.band_support(c,"influence_curve",[s,un],options=r.band_options[0],draws=100000,targets=[good,None]),band(c,[L,U],[good,None]))
    for r in mb:
        c=Classification(key=r.key,row=r); s=sup(r.id); wide=() if state=="narrow" else (W("node",4,4,1.5),)
        ts=list(next(iter(r.measured_bands))); un=S.qualify_target(s,None,"wald"); PAIRS.clear()
        kind="band" if "band" in r.kinds else "bootstrap_band"
        o=r.band_options[0] if r.band_options else S.DEFAULT_BAND_OPTION
        if kind=="band": show(r.id+" measured band",S.band_support(c,"influence_curve",[un]*len(ts),options=o,draws=100000,targets=ts),band(c,[add(un,wide,"wald","wald")]*len(ts),ts))
