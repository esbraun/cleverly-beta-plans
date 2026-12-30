"""Apply both readings to shipped entries. No changes to the installed tables."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from decimal import Decimal
import csv, gzip
from pathlib import Path
from cleverly import _inference_status as S, _longitudinal_floors as L
from tests.studies import clustered_panel_laws as law

here = Path(__file__).parent
base = {(f,d.name,k):v for d in law.DESIGNS_BY_NAME.values()
        for (f,p,k),v in S.LONGITUDINAL_ESTIMAND_FLOORS.items() if p==d.package}
kinds = ("rule_","stochastic_","msm_")
def target(key):
    _,name,k = key
    return k.startswith(kinds) and not law.DESIGNS_BY_NAME[name].continuous
reachable = {q for q,v in base.items() if v<40 and target(q)}
coeff = {q for q in reachable if q[2].startswith("msm_")}


def finish(raises):
    # Starting at the shipped lookup includes all existing raises.
    table = base.copy()
    for key,v in raises:
        table[key] = max(v,table[key])
    for (f,d,k),v in table.items():
        if not k.startswith("msm_"): continue
        if k=="msm_identity":
            values = [b for (g,n,t),b in table.items() if (g,n)==(f,d) and not t.startswith("msm_")]
        elif law.DESIGNS_BY_NAME[d].package==S.IN_SAMPLE_LTMLE_DESIGN:
            values = [table[f,d,"arm_mean_always_never"]]
        else:
            values = []
        table[f,d,k] = max([v]+values)
    return table


def check(table):
    tests = 0
    for (f,d,k),v in table.items():
        if k.startswith("msm_"): continue
        assert table[f,d,"msm_identity"]>=v
        tests += 1
        if law.DESIGNS_BY_NAME[d].package==S.IN_SAMPLE_LTMLE_DESIGN and k=="arm_mean_always_never":
            for link in ("msm_log","msm_logit"):
                assert table[f,d,link]>=v
                tests += 1
    return tests


def apply(hit):
    return finish((q,40) for q in hit)


def write_csv(name, fields, rows):
    with (here/name).open("w",newline="") as out:
        w = csv.writer(out,lineterminator="\n")
        w.writerow(fields.split())
        w.writerows(rows)


def initial_looks(root,wanted):
    """Recover the repeated prefix displaced by resolution, reading one part at a time."""
    import pyarrow.parquet as pq
    from tests.studies.few_cluster_longitudinal_looks import stem_of
    holding = {}
    with gzip.open(root/"pilot-gates.csv.gz","rt") as src:
        for r in csv.DictReader(src):
            if r["design"] in wanted and r["gated"]=="True" and r["deferred"]=="False":
                key = tuple(r[t] for t in ("design","sizes","clusters","fit"))
                d,sz,j,fit = key
                holding[stem_of(fit,d,r["estimand"],sz,int(j))] = key
    first = Counter()
    for batch in pq.ParquetFile(root/"property-looks.parquet").iter_batches(
            columns=["cell","look","decision"],batch_size=4096,use_threads=False):
        for cell,look,decision in zip(*[c.to_pylist() for c in batch.columns]):
            if cell in holding and decision!="open":
                q = holding[cell]
                first[q] = max(first[q],look)
    assert set(first)==set(holding.values())
    return first


def cost():
    # Whole design ladders, including counts below the shipped floor for a clean driver run.
    hours = defaultdict(Counter)
    keys = defaultdict(Counter)
    extra = Counter()
    for study in ("designs","msm"):
        root = Path("tmle/tests/canonical/few_cluster_longitudinal_"+study)
        wanted = {d for f,d,k in reachable if k.startswith("msm_")== (study=="msm")}
        first = initial_looks(root,wanted)
        pilot = {}
        for phase in ("pilot","property"):
            with (root/(phase+"-timing.csv")).open() as src:
                for r in csv.DictReader(src):
                    d,sz,j,fit = (r[k] for k in ("design","sizes","clusters","fit"))
                    if d not in wanted: continue
                    value = Decimal(r["cpu_seconds"])
                    hours[study,d][phase] += value
                    keys[study,d][phase,sz,j] += value
                    if phase=="property":
                        stop = first[d,sz,j,fit]
                        n = int(r["replicates"])
                        assert stop<=n
                        if 0<stop<n:
                            old = value*stop/n
                            hours[study,d]["repeated"] += old
                            keys[study,d]["initial",sz,j] += old
                    if phase=="pilot":
                        assert (d,sz,j,fit) not in pilot
                        pilot[d,sz,j,fit] = value
        with gzip.open(root/"pilot-cells.csv.gz","rt") as src:
            declared = {(r["design"],r["sizes"],r["clusters"],r["fit"])
                        for r in csv.DictReader(src) if r["design"] in wanted}
        assert not pilot.keys()-declared
        for d,sz,j,fit in sorted(declared-pilot.keys()):
            assert sz.endswith("_step")
            value = pilot[d,sz.removesuffix("_step"),j,fit]
            hours[study,d]["imputed"] += value
            keys[study,d]["pilot",sz,j] += value
            extra[study,d] += 1
    # Frozen per-study factors from timing-designs.csv and timing.csv.
    factor = {"designs":Decimal("1.01"),"msm":Decimal("1.46")}
    def charged(b,seconds):
        return (seconds*factor[b[0]]).quantize(Decimal(".000001"))
    def price(b): return charged(b,sum(hours[b].values()))
    def hrs(sec): return round(sec/Decimal(3600),5)
    def entries(b): return {q for q in reachable if (("msm" if q in coeff else "designs"),q[1])==b}
    order = sorted(hours,key=lambda b:(price(b),*b))
    prefix, rows, selected = 0, [], set()
    for i,b in enumerate(order,1):
        prefix += price(b)
        inside = prefix<=384*3600
        if inside: selected.update(entries(b))
        rows.append([i,*b,len(entries(b)),len(keys[b]),hrs(charged(b,max(keys[b].values()))),extra[b],
                     *(hrs(hours[b][t]) for t in ("pilot","imputed","property","repeated")),
                     factor[b[0]],hrs(price(b)),hrs(prefix),int(inside)])
    write_csv("order.csv","rank study design entries keys max_key_hours imputed_fits pilot imputed property repeated factor total cumulative selected",rows)
    print("study bundles entries pilot additional property repeated total max-key missing-fits")
    for s in ("designs","msm","all","selected"):
        take = [b for b in order if s==b[0] or s=="all" or (s=="selected" and entries(b)&selected)]
        print(s,len(take),sum(len(entries(b)) for b in take),
              *(hrs(sum(hours[b][t] for b in take)) for t in ("pilot","imputed","property","repeated")),
              hrs(sum(price(b) for b in take)), hrs(max(charged(b,max(keys[b].values())) for b in take)),
              sum(extra[b] for b in take))
    for label,take in (("full",order),("prefix",[b for b in order if entries(b)&selected])):
        print(label,"adjusted pilot property",*(hrs(sum(charged(b,sum(hours[b][t] for t in cols)) for b in take))
              for cols in (("pilot","imputed"),("property","repeated"))))
        print(label,"designs and msm",*(hrs(sum(price(b) for b in take if b[0]==s)) for s in ("designs","msm")))
        print(label,"keys",sum(len(keys[b]) for b in take),"over 5 hours",
              sum(charged(b,sec)>18000 for b in take for sec in keys[b].values()))
        for k in ("rule","stochastic","msm"):
            own = [b for b in take if any(q[2].startswith(k) for q in entries(b))]
            print(label,k,len(own),hrs(sum(price(b) for b in own)),
                  hrs(sum(charged(b,hours[b]["pilot"]+hours[b]["imputed"]) for b in own)))
    print("selected by kind",Counter(q[2] for q in selected))
    print("identity blocked even with best rerun",sum(k=="msm_identity" and
        any((f,d,e) not in selected and (f,d,e) in reachable for e in L.CATEGORICAL_KINDS)
        for f,d,k in selected))
    return selected


def report():
    assert len(base)==len(S.LONGITUDINAL_ESTIMAND_FLOORS) and finish([])==base
    print("entries, below 40, reachable, projection",len(base),sum(v<40 for v in base.values()),len(reachable),len(coeff))
    selected = cost()
    property_hits, scaled_hits = set(),set()
    with (here.parent/"close-check/pilot_flags.out").open() as src:
        for r in csv.reader(src):
            if r[0]!="pilot": continue
            q = (r[3],r[2],r[4])
            if r[5]=="raised": property_hits.add(q)
            if int(r[6]): scaled_hits.add(q)
    stages = defaultdict(set)
    draws, seconds = Counter(), Counter()
    with (here/"masks.csv").open() as src:
        for r in csv.DictReader(src):
            phase = r["phase"]
            draws[phase] += int(r["draws"])
            seconds[phase] += float(r["cpu"])
            for z in r["hits"].split():
                f,k = z.split("/")
                stages[phase].add((f,r["name"],k))
    print("masks",draws, seconds)
    for phase in ("property","pilot","step"):
        print(phase,len(stages[phase]),Counter(q[2] for q in stages[phase]))
    assert stages["property"] == property_hits-coeff
    assert stages["pilot"] == scaled_hits-coeff
    pilot = stages["pilot"]|stages["step"]
    touched = stages["property"]|pilot|coeff
    # Adverse selection is shared by both rule kinds. Both already touched everywhere.
    assert all(q in touched for q in reachable if q[2].startswith("rule_"))
    for label,hit in (("property approximation",property_hits),
                      ("with scaled pilot approximation",property_hits|scaled_hits),
                      ("a",touched),("b",reachable)):
        final = apply(hit)
        changed = {q for q in base if final[q]!=base[q]}
        print(label,len(hit),len(changed),check(final),Counter(q[2] for q in changed))
    a,b = apply(touched),apply(reachable)
    assert {q for q in base if b[q]!=base[q]}==reachable
    write_csv("entries.csv","family design kind shipped property pilot step needs_fit a b queued",
              [[*q,base[q],*["-" if q in coeff else int(q in stages[s]) for s in ("property","pilot","step")],
                int(q in coeff),a[q],b[q],int(q in selected)] for q in sorted(reachable)])
    for k in sorted({q[2] for q in reachable}):
        print(k,Counter(law.DESIGNS_BY_NAME[d].outcome for f,d,t in reachable if k==t))
    print("checks on all tables",check(base),check(a),check(b))
    print("old range",min(base[q] for q in reachable),max(base[q] for q in reachable))


if __name__=="__main__":
    with (here/"floors.out").open("w",newline="\n") as out, redirect_stdout(out):
        report()
