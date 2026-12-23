p='/tmp/x322-review/src/cleverly/validation/_interpretation.py'; s=open('/home/user/cleverly-tmle/src/cleverly/validation/_interpretation.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,(a); s=s.replace(a,b) if n==0 else s.replace(a,b,n)
r("    procedure: str | None = None\n    placebo_draw","    procedure: str | None = None\n    target: str | None = None\n    placebo_draw")
r("    procedures: frozenset[str | None] | None = None\n","    procedures: frozenset[str | None] | None = None\n    targets: frozenset[str | None] | None = None\n")
r('            "procedures",\n            "placebo_draws"','            "procedures",\n            "targets",\n            "placebo_draws"')
r('            ("procedure", self.procedures, fit.procedure),\n','            ("procedure", self.procedures, fit.procedure),\n            ("declared target", self.targets, fit.target),\n')
r('            ("procedures", self.procedures),\n','            ("procedures", self.procedures),\n            ("declared targets", self.targets),\n')
r('        (scope.procedures, lambda value: f"setting {value}"),\n','        (scope.procedures, lambda value: f"setting {value}"),\n        (scope.targets, lambda value: f"declared target {value}"),\n')
r('    if scope.placebo_draws is not None and fit.placebo_draw not in','    if scope.targets is not None and fit.target not in scope.targets:\n        found.append(f"another policy, regime or working model ({fit.target})")\n    if scope.placebo_draws is not None and fit.placebo_draw not in')
# containment
r('            ("nodes", scope.nodes, lambda c: c.nodes),\n        )','            ("nodes", scope.nodes, lambda c: c.nodes),\n            ("weighted", scope.weighted, lambda c: c.weighted),\n            ("targets", scope.targets, lambda c: c.target),\n        )')
r('''        if any(value is not None for value in scope.nodes or ()) and (
            row.study[:1] != (_BAND_STUDY,)
        ):''','        if any(value is not None for value in scope.nodes or ()):')
r('                ("weighted", scope.weighted, lambda c: c.weighted),\n            )\n        if row.instr','            )\n        if row.instr')
# configuration
r('    # An adaptive working-model fit has no refutation','    from ._x322 import declared_target\n    # An adaptive working-model fit has no refutation')
r('        targeting=None if scheme is None else str(scheme),\n    )','        targeting=None if scheme is None else str(scheme),\n        target=declared_target(result, estimand),\n    )')
r('        procedure=", ".join(settings) or None,\n    )','        procedure=", ".join(settings) or None,\n        target=__import__("cleverly.validation._x322",fromlist=["x"]).declared_target(result, estimand),\n    )')
# rows
r('VERDICT_EVIDENCE: tuple[VerdictEvidence, ...] = (','''_T = {
 ("refuter-calibration-band","PJ1"): {"band-capped shift +0.5 and natural course"},
 ("refuter-calibration-band","LJ1"): {"band-capped shift +0.25 at every node and natural course"},
 ("ovb-limit-coverage","regime"): {"density (0.3, 0.7)","density (0, 1) and density (0.3, 0.7)"},
 ("ovb-limit-coverage","msm"): {"linear model, 1 modifier, interactions, identity link, no projection weights"},
 ("ovb-limit-coverage","shift"): {"shift +1 capped at 3","natural course and shift +1 capped at 3"},
 ("learned-rule-ovb-limits","learned_rule+rule_contrast"): {"density (1, 0)","natural course"},
}
def _x322(row):
    if row.exact: return row
    key=(row.study[0], row.study[1].split("/")[1].split("__")[0] if row.study[0]=="refuter-calibration-band" else row.rule)
    s=replace(row.scope,targets=frozenset(_T.get(key,{None})),weighted=frozenset({"+weighted" in row.rule}))
    if key[1]=="LJ1":
        s=replace(s,decisions=frozenset({3}),horizons=frozenset({3}),survival_models=frozenset({None}),regimens=frozenset({"policy and policy"}),procedures=frozenset({None}),targeting_schemes=frozenset({None}))
    return replace(row,scope=s)
VERDICT_EVIDENCE: tuple[VerdictEvidence, ...] = tuple(map(_x322,(''')
r('    *_reassignment_rows(),\n)','    *_reassignment_rows(),\n)))')
open(p,'w').write(s)
open('/tmp/x322-review/src/cleverly/validation/_x322.py','w').write('''
import sys; sys.path.insert(0,"/tmp/x322-review")
import numpy as np
from collections import Counter
def declared_target(result, estimand):
    from proto import shift_text, point, UN
    from cleverly.interventions import policy as P
    est=result.estimator
    def match(stem_l, stem_c, table):
        hits=[(k,) for k in table if f"{stem_l}[{k}]"==estimand]+[(a,b) for a in table for b in table if a!=b and f"{stem_c}[{a} vs {b}]"==estimand]
        if len(hits)!=1: return UN
        return " and ".join(sorted(table[k]() for k in hits[0]))
    if getattr(result,"assessment_family",None)=="longitudinal":
        label,_,_=(result.parameter_index or {}).get(estimand,(None,None,None))
        if label is None: return None
        d=result.data; regs={r.label:r for r in result.config.regimens}
        hits=[(k,) for k in regs if k==label]+[(a,b) for a in regs for b in regs if a!=b and f"{a} vs {b}"==label]
        if len(hits)!=1: return UN
        def mtp(r): return hasattr(r,"is_mtp") and any(r.is_mtp(t) for t in range(1,d.n_times+1))
        if not any(mtp(regs[k]) for k in hits[0]): return None
        def text(r):
            ts=set()
            for t in range(1,d.n_times+1):
                rows=np.asarray(d.uncensored_through(t-1)&d.event_free_through(t-1),bool); fr=lambda t=t:d.policy_frame(t)
                U=lambda t=t: None if d.node_support(t) is None else np.asarray(d.node_support(t).bounds(fr,d.n)[1],float)
                ts.add(shift_text(r.plan[t-1],np.asarray(d.treatment,float)[:,t-1],fr,U))
            if len(ts)!=1: return UN
            x=ts.pop(); return x if x=="natural course" or x.startswith(UN) else x+" at every node"
        return " and ".join(sorted(text(regs[k]) for k in hits[0]))
    if "_policy[" in estimand:
        return match("ey_policy","ate_policy",{p.name:(lambda p=p:point(result,p)) for p in est.policies})
    def dens():
        v=result.nuisance.regimes; out={}
        for k,n in enumerate(v.names):
            a=v.values[:,:,k]; t="density ("+", ".join(f"{x:.9g}" for x in a[0])+")" if np.ptp(a,axis=0).max()<1e-12 else UN
            out[n]=lambda t=t:t
        return out
    if "_regime[" in estimand and "known" not in estimand: return match("ey_regime","ate_regime",dens())
    if estimand.startswith("ate_learned_rule["):
        t=dens(); nc=result.extra["learned_rule"].natural_course
        if nc is not None: t[nc]=lambda:"natural course"
        rule=result.nuisance.regimes.names[0]
        hits=[k for k in t if k!=rule and f"ate_learned_rule[{rule} vs {k}]"==estimand]
        return t[hits[0]]() if len(hits)==1 else UN
    if estimand.startswith("msm["):
        from cleverly.msm import _LinearDesign
        m=est.msm
        if type(m.design) is not _LinearDesign: return UN
        k=len(m.design.modifiers)
        return f"linear model, {k} modifier{'s' if k!=1 else ''}, {'interactions' if m.design.interaction else 'no interactions'}, {m.link} link, {'no projection weights' if m.weights is None else 'projection weights'}"
    return None
''')
