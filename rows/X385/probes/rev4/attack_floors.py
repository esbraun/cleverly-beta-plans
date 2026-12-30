"""Counterexamples of the closing report plus every possible single-entry shock."""
from contextlib import redirect_stdout
from pathlib import Path
from time import process_time
from floors import here,base,apply,check,finish,reachable,cost,law,S
import csv
import warnings
warnings.filterwarnings("ignore")
report = here.parents[1]/"evidence-review/close"
start = process_time()


def run():
    # The gate script mutates the raw raises. Keep that confined to the old lookup.
    from cleverly import _longitudinal_floors as L
    old = L.ENTRY_RAISES
    try:
        env = {}
        exec((report/"gate.py").read_text(),env)
        assert env["license"] and env["ratio"]<.70
    finally:
        L.ENTRY_RAISES = old
    h = "ltmle_in_sample"
    a = (h,"k1_l2_censored_end","rule_mean")
    identity = (*a[:2],"msm_identity")
    pilot = (h,"k2_l2_none_survival","rule_mean")
    for label,ch in [("a synthetic pilot and overlay only",{a,pilot}),("b",reachable)]:
        table = apply(ch)
        print(label,"mean identity pilot",table[a],table[identity],base[pilot],table[pilot])
        assert table[a]==table[identity]==table[pilot]==40
        check(table)
    # Refit the five-term case with exactly the report's law and seeds.
    code = (report/"audit.py").read_text().replace("Path('scratch/floors.py')","(report/'floors.py')")
    code = code.split("d=law.DESIGNS_BY_NAME['k3")[0]
    original = S.LONGITUDINAL_ESTIMAND_FLOORS
    for final in (False,True):
        print("audit with final max",final,flush=True)
        source = code.replace("if fits[1].estimand_floors['msm_regimen[r]']<40:","if i==0:")
        if final:
            source = source.replace("S.LONGITUDINAL_ESTIMAND_FLOORS[H,d.package,'rule_mean']=40",
                "S.LONGITUDINAL_ESTIMAND_FLOORS.update({(f,law.DESIGNS_BY_NAME[n].package,k):v "
                "for (f,n,k),v in apply({a}).items()})")
        state = dict(report=report,a=a,apply=apply)
        try:
            exec(source,state)
            r,m = state["fits"]
            one,two = r.estimates["ey_regimen[rule]"],m.estimates["msm_regimen[r]"]
            assert abs(one.psi-two.psi)<1.e-10
            assert (one.inference==two.inference)==final
        finally:
            S.LONGITUDINAL_ESTIMAND_FLOORS = original
    n = changes = 0
    for q in base:
        if q[2].startswith("msm_"): continue
        forced = [(q,40),(identity,7),(identity,6),(q,base[q])]
        result = finish(forced)
        assert result==finish(reversed(forced))
        assert result[q]==40
        n += check(result)
        changes += base[(*q[:2],"msm_identity")]<40
    print("invariant comparisons after single shocks",n,"identity exposures",changes)
    print("all lifts and timing")
    cost()
    print("CPU seconds",round(process_time()-start,3))


with (here/"attack-floors.out").open("w",newline="\n") as out, redirect_stdout(out):
    run()
