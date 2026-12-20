"""Reconcile the static D-2 output. No estimator or study runs. Supply the pinned library root."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import random
import sys

random.seed(712)
root=Path(sys.argv[1]).resolve()
sys.path[:0]=[str(root),str(root/"src")]
from tests.studies import canonical_adaptive_iptw as ai, adaptive_iptw_repeats as rep
from tests.studies import adaptive_iptw_regime_missing_crossfit as mar
from tests.studies.canonical_full_refit_bootstrap import CELLS
from tests.studies.evidence.support_dispositions import DISPOSITIONS, RedKey

runs=Path(__file__).resolve().parents[2]/"runs"
out=runs/"D-3"
out.mkdir(exist_ok=True)
def read(name):
    return list(map(json.loads,(runs/name).read_text(encoding="utf8").splitlines()))

rows=dict(read("D/grid_rows.jsonl"))
studies={s:ms for s,c,ms in read("D-2/measurements.jsonl")}
links=read("D-2/links.jsonl")
assert len(links)==len(rows)==459
exceptions=Counter()
for s,k,issue,family,cell in read("D-2/declaration_checks.jsonl"):
    m=studies[s].get(k,{})
    exceptions[(s,str(issue),family,m.get("role","missing"),m.get("passed","-"))]+=1
print("Declaration exceptions",sum(exceptions.values()))
for k,n in sorted(exceptions.items()): print(n,*k)

readers={"adaptive-iptw":ai.READERS,"adaptive-iptw-repeats":rep.READERS,
         "adaptive-iptw-regime-missing-crossfit":mar.READERS}
def alias(r,s,t,m):
    a,b=m["a"],m["b"]
    if s in readers:
        return any((x.fit,x.family,x.cell)==(t,a,b) for x in readers[s])
    if s=="full-refit-bootstrap-and-derived-contrasts":
        return any(d["group"]==t and b.startswith(d["label"]+"__") for d in CELLS)
    if s=="stacked-mar-arm-indexed-cvtmle":
        law={"T26.binary":"l1","T26.continuous":"l2","T26.three_arm":"l3",
             "T26.three_arm_continuous":"l4"}[r]
        return a=="interval_calibration" and b.startswith(law+"_")
    if r=="D06.none_three_arm": return a=="three_arm_guard_none"
    if r.startswith("C06."): return a=="robustness_contract" and b.endswith("__"+t)
    if r.startswith("T53."): return a=="interval_calibration" and b==r[4:].replace(".","_")+"__correctly_specified"
    if r.startswith("T54."): return a=="interval_calibration" and b==r[4:]+"__correctly_specified"
    if r.startswith("T55."):
        if r.endswith(("binary","arms3")):
            return a=="known_score_accuracy" and b.startswith(t[:2]+"_") and b.endswith("__q_wrong")
        return a=="interval_calibration" and b.endswith("_known_score_"+r[4:]+"__correctly_specified")
    if r in ("T56","G64"):
        return a=="interval_calibration" and b.startswith("sw_n" if r=="T56" else "lw_n")
    if r.startswith("G37."): return a=="interval_calibration" and b.endswith("__"+t)
    if r.startswith("G39."): return a=="policy_variance" and b in [t.replace("__option","__"+q+"__option") for q in ("ey","ate")]
    if r.startswith("G42."): return a=="interval_calibration" and b.startswith(t[:-2]) and b.endswith("_k5__correctly_specified")
    if r=="G44.law_i": return a=="ipsi_primary" or (a=="interval_calibration" and b.startswith("i_"))
    if r.startswith("G56."): return a=="trim_point" and b==t.removesuffix("_right_trim95")
    if r.startswith("G65."): return a=="hazard_trim_point" and b in [t.removesuffix("_right_trim95")+"_"+j for j in ("always","policy")]
    if r=="G57": return a=="interval_calibration" and b.startswith("order1_")
    return False

counts=Counter()
gaps=Counter()
decisions=defaultdict(set)
md=["| Row | Study and case or interval source | Link | Candidate measurements | Other hits |",
    "| --- | --- | --- | --- | --- |"]
output=[]
for d in links:
    r=d["row"]
    record=rows[r]
    positive=set()
    link_types=set()
    flags=set()
    for role,s,t,loc,mode,hits,ok in d["anchors"]:
        ms=studies[s]
        if role=="case" and (mode=="unresolved" or s in readers or r.startswith("G65.")):
            found=[k for k,m in ms.items() if alias(r,s,t,m)]
            if found:
                mode="reader" if s in readers else "fit group" if s.startswith("full-refit") else "alias"
                hits=found
                ok=[k for k in hits if ms[k]["status"]=="candidate"]
        if not hits: print("Unresolved",r,s,t)
        if ok:
            positive.update(ok)
            link_types.add(mode)
        parts=defaultdict(list)
        for k in hits:
            m=ms[k]
            if k in ok:
                parts[m["a"],m["n"]].append(m["b"])
                continue
            if m["status"]=="failed":
                decision=DISPOSITIONS.get(RedKey(s,"property",m["a"]+"/"+m["b"]))
                if decision: decisions[(r,decision.row,decision.disposition)].add(k)
            flags.add(m["role"]+" "+m["status"])
        shown=[f"{a} n={n} ({len(bs)})" for (a,n),bs in sorted(parts.items())]
        other=Counter(ms[k]["role"]+" "+ms[k]["status"] for k in hits if k not in ok)
        md.append("| "+" | ".join(v.replace("|","&#124;") for v in [
            r,f"{role} {s}/{t}",mode,"<br>".join(shown) or "—",
            ", ".join(f"{v} {k}" for k,v in sorted(other.items())) or "—"])+" |")
        output.append([r,role,s,t,mode,hits,ok])
    state=("literal" if "exact" in link_types else
           "mapped" if link_types-{"stem"} else "stem" if positive else "no candidate")
    counts[state]+=1
    if "no_exact_positive" in d["flags"]: gaps[state]+=1
    if not positive: print("No candidate",r,record["kinds"],sorted(flags))
print("All rows",counts,"of 164",gaps)
for k,v in sorted(decisions.items()):
    print("Failed positive",*k,len(v),sorted(v)[:2])
with (out/"aliases.jsonl").open("w",encoding="utf8") as f:
    for line in output: print(json.dumps(line,separators=(",",":")),file=f)
(out/"cases.md").write_text("\n".join(md)+"\n",encoding="utf8")
# Check the precise artifact that supplied a weighted reading.
for r in ["G14.survival","G15"]:
    print(r,rows[r]["key"]["weighting"],rows[r]["limits"])
with (root/"tests/canonical/point_survival/properties.csv").open(encoding="utf8") as f:
    for v in csv.DictReader(f):
        if v["cell"] in ("weighted_t5__correctly_specified","survival_t5__correctly_specified"):
            print(v["cell"],*(v[k] for k in ("coverage_ci_lower","coverage_ci_upper","se_ratio_ci_lower","se_ratio_ci_upper","passed")))

