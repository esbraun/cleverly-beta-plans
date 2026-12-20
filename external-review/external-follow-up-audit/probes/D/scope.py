"""Read-only declaration and verdict reconciliation. Run from audit root with -B and the library path."""
import csv
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

random.seed(712)
root = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root), str(root/"src")]
from cleverly._support import registered_rows
from cleverly._support_rows import POLICY_CELLS
from tests.studies.evidence.registry import registered
from tests.studies.evidence.support_dispositions import DISPOSITIONS, RedKey
from tests import long_horizon_design as lh
from scope_filters import ARMS, relation, reading, target_name
from scope_options import profile

runs = Path(__file__).resolve().parents[2]/"runs"
out = runs/"D-scope"
assert not out.exists()
long_tags = {"long-horizon-ltmle":"S1","long-horizon-categorical-ltmle":"S2","long-horizon-sdr":"S3"}


def read(name):
    with (runs/name).open(encoding="utf8") as f:
        yield from map(json.loads,f)


def table(path):
    if path.exists():
        with path.open(encoding="utf-8-sig",newline="") as f:
            yield from enumerate(csv.DictReader(f),2)


def compact(x):
    return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)


def safe(x, depth=0):
    """Only plain configuration values. No method calls, learner creation or sample data."""
    if isinstance(x,float) and not math.isfinite(x):
        return str(x)
    if x is None or isinstance(x,(bool,int,float,str)):
        return x
    if depth < 3:
        if isinstance(x,(tuple,list)) and len(x)<=24:
            return [safe(v,depth+1) for v in x]
        if isinstance(x,dict) and len(x)<=40:
            return {str(k):safe(v,depth+1) for k,v in x.items()}
    return "<"+type(x).__name__+">"


def plain_number(v):
    try:
        n = float(v)
        if math.isfinite(n):
            return int(n) if n.is_integer() else n
    except (ValueError,TypeError):
        pass
    return None


def declaration(p):
    dgp = getattr(p,"dgp",None)
    attrs = getattr(dgp,"__dict__",{})
    law = {"type":type(dgp).__name__, **{k:safe(v) for k,v in attrs.items()
           if not k.startswith("_") and isinstance(v,(bool,int,float,str))}}
    return dict(role=str(p.role),n=plain_number(p.n),R=plain_number(p.replicates),
                target=str(getattr(p,"estimand","")),law=law,kwargs=safe(getattr(p,"fit_kwargs",{})))


def verdict(cell):
    if cell["role"] not in ("primary","point_only","positive"):
        return "excluded"
    if cell["issues"]:
        return "check"
    if cell.get("gated") is False:
        return "reported"
    if cell["pass"]=="false":
        return "failed"
    if cell["pass"]!="true":
        return "check"
    if cell.get("family_pass")=="false":
        return "red-family"
    return "pass"


def projected_options(cfg):
    # Compact literal study settings, never imputed across a study's configurations.
    result = {}
    for k,v in cfg.items():
        if k in {"seed","resampling_seed","scenarios","failure_bound","property_failure_bound",
                 "replicates","n","publication_policy","margins"}:
            continue
        if len(compact(v)) < 480:
            result[k]=v
    return result


def mismatch(d,cell):
    return ["declaration "+k for k in ("role","n","R") if d.get(k)!=cell[k]]


def policy_declarations(props):
    # This adapter has FIT_SETS rather than declared_cells(). Mirror only target
    # selection in mtp_policy_variance_properties.py:450–469, never fit_rows().
    for family,label,n in props.FIT_SETS:
        config = props.config_of(family,label)
        for cell,role in props.own_cells(family,label).items():
            mean = family in ("policy_variance","tail_option") and cell.split("__")[1]=="ey"
            d = dict(role=role,n=n,R=props.REPLICATES[label],target=config.names[0 if mean else 1],
                     law=dict(kind=config.kind,tau=config.tau,plan=config.plan),
                     kwargs=dict(setting=label,estimator=config.estimator,ratio=config.ratio,
                                 outcome=config.outcome,pseudo=config.pseudo))
            yield (family,cell),d
            for derived in props.DERIVED_CELLS.get(family+"/"+cell,()):
                yield tuple(derived.split("/",1)),d | {"role":"control"}


def compare(slug, record, measured, lh_gates, issues, cfg):
    """D-2 locations are checked against live subjects. Preserve every failed or ungraded row."""
    folder = record.artifacts
    vals = defaultdict(list)
    for i,v in table(folder/"performance-tests.csv"):
        if v.get("implementation",record.implementation)==record.implementation:
            vals[v["scenario"],v["estimand"]].append((i,v))
    decls = defaultdict(list)
    try:
        props = record.properties()
        if slug=="mtp-policy-variance":
            for pair,d in policy_declarations(props):
                decls[pair].append(d)
        else:
            for p in props.declared_cells():
                decls[str(p.property),str(p.cell)].append(declaration(p))
    except Exception as exc:
        decls.clear()
        issues.append([slug,type(exc).__name__,str(exc)[:250]])
    cells = {}
    # Retain every check record even when it has no row link. See main().
    for file in ("summary","properties"):
        summary = file=="summary"
        for i,v in table(folder/(file+".csv")):
            if v.get("implementation",record.implementation)!=record.implementation:
                continue
            loc = f"{folder.name}/{file}:{i}"
            orig = measured[loc]
            a,b = (v["scenario"],v["estimand"]) if summary else (v["property"],v["cell"])
            assert (orig["a"],orig["b"]) == (a,b), (slug,loc)
            flags = []
            if orig["status"]=="exclude" and orig["role"] in ("primary","point_only","positive"):
                flags.append("registry")
            cell = dict(slug=slug,a=a,b=b,role=orig["role"],n=plain_number(v.get("n")),
                        R=plain_number(v.get("replicates")),coverage=plain_number(v.get("coverage")),
                        issues=flags)
            if slug in long_tags:
                cell["gated"] = (long_tags[slug],a,b) in lh_gates[file]
            if summary:
                pairs = vals[a,b]
                if len(pairs)!=1:
                    flags.append("performance cardinality "+str(len(pairs)))
                line,test = pairs[0] if pairs else (None,{})
                if pairs and plain_number(test.get("replicates")) != cell["R"]:
                    flags.append("performance R")
                cell.update(target=b,performance=line,scale=test.get("inference_scale"),
                            legs={k:test[k] for k in ("bias_equivalent","coverage_valid","se_calibrated",
                                  "point_only","reported") if test.get(k)})
                red = RedKey(slug,"truth","/".join((record.implementation,a,b)))
            else:
                test = v
                group = decls[a,b]
                if len(group)!=1:
                    flags.append("declaration cardinality "+str(len(group)))
                d = group[0] if group else {}
                cell.update(target=d.get("target",""),law=d.get("law"),kwargs=d.get("kwargs"),
                            family_pass=v.get("property_passed","").lower(),
                            failed_draws=plain_number(v.get("failed_replicates")))
                flags.extend(mismatch(d,cell))
                kwargs = cell.get("kwargs")
                settings = cfg.get("settings")
                if isinstance(kwargs,dict) and isinstance(settings,dict):
                    setting = kwargs.get("setting")
                    if isinstance(setting,str) and setting in settings:
                        cell["manifest_setting"] = safe(settings[setting])
                if flags:
                    cell["declarations"]=group
                if v.get("rate_sizes"):
                    cell["sizes"]=v["rate_sizes"]
                red = RedKey(slug,"property",a+"/"+b)
            cell["pass"]=test.get("passed","").lower()
            if red in DISPOSITIONS:
                dec = DISPOSITIONS[red]
                cell["disposition"]=[dec.row,dec.disposition]
            cell["status"]=verdict(cell)
            if cell["status"]=="check":
                if cell["pass"] not in ("true","false"):
                    flags.append("missing or invalid verdict")
                if summary:
                    cell["performance_matches"]=[dict(line=i,R=plain_number(t.get("replicates")),
                                                       passed=t.get("passed")) for i,t in pairs]
                else:
                    cell["declarations"]=group
            cells[loc]=cell
    assert cells.keys()==measured.keys(),slug
    return cells


def inventory():
    # D-3 kept all matched rows, including failed and control rows. Its 'ok' list is unused.
    aliases = defaultdict(lambda:defaultdict(set))
    sources = defaultdict(list)
    for r,role,s,t,mode,hits,_ in read("D-3/aliases.jsonl"):
        sources[r].append([role,s,t,mode,len(hits)])
        for loc in hits:
            aliases[r][loc].add(mode)
    cites = defaultdict(lambda:defaultdict(set))
    for link in read("D-2/links.jsonl"):
        for _,refs in link["citations"]:
            for hits in refs.values():
                for loc,mode,_ in hits:
                    cites[link["row"]][loc].add(mode)
    return aliases,cites,sources


def join(row, studies, aliases, cites, sources, lg):
    rid = row["id"]
    matches = defaultdict(list)
    matched = set()
    excluded = Counter()
    for slug in row["evidence"]:
        for loc,c in studies[slug].items():
            summary = "/summary:" in loc
            a,b = c["a"],c["b"]
            ah,ch = aliases.get(loc,set()),cites.get(loc,set())
            rel = relation(row,slug,a,b,summary,ah,ch)
            if slug in long_tags and not summary and a=="interval_calibration":
                k = row["key"]
                geometry = (long_tags[slug],len(k["treatment"]),int(k["treatment"][0]),
                            5 if "cross_fitted" in k["splitting"] else 1,"msm" in k["family"])
                fit = "known_treatment@1" in k["qualifiers"] and (geometry,b.split("__known_mechanism")[0]) in lg
                rel = "fit" if fit else "other:setting"
            if not rel or (rel.startswith("other:") and not (ah or ch)):
                continue
            if rel.startswith("other:") or c["status"]=="excluded":
                reason = rel if rel.startswith("other:") else c["role"]
                excluded[reason]+=1
                matches["excluded"].append([loc,reason])
                continue
            matches[rel].append(loc)
            matched.add(slug)
    return dict(id=rid,links=matches,excluded=excluded,unmatched=sorted(set(row["evidence"])-matched),
                anchors=sources)


def report(row, links, cells, opts):
    blocks = defaultdict(set)
    seen, names = set(), set()
    required_policy=set(POLICY_CELLS.get(row["id"],()))
    policy_hits=set()
    pending = []
    for group,locations in links["links"].items():
        if group=="excluded":
            continue
        for loc in locations:
            c = cells[loc]
            state = c["status"]
            kind = reading(c,row)
            name = c["target"] or "?"
            if kind in ("joint","bootstrap-band"):
                name=c["b"]
            if kind in ("policy_variance","policy_calibration"):
                name += " ["+c["b"]+"]"
            blocks[group,state,kind,c["n"]].add(name)
            if group in ("case","fit") and state=="pass":
                if kind not in ("joint","bootstrap-band","other-property"):
                    names.add(target_name(name))
                if kind in ("primary","calibration","few_cluster_reference","replicate_variance",
                            "conservative_coverage","clustered_inference","coverage_floor") and c["coverage"] is not None:
                    seen.add("marginal")
                if kind in ("policy_variance","policy_calibration") and c["coverage"] is not None:
                    policy_hits.add(c["slug"]+":"+c["a"]+"/"+c["b"])
                if kind in ("joint","bootstrap-band","bootstrap","BCa"):
                    seen.add(kind)
    key=row["key"]
    if key["treatment"]==["binary"] and set(key["family"]) <= ARMS.keys():
        wanted = {t for f in key["family"] for t in ARMS[f].split()}
        missing = wanted-names
        if missing:
            pending.append("inspect "+", ".join(sorted(missing)))
    if required_policy and required_policy <= policy_hits:
        seen.add("policy")
    for kind,tag in {"wald":"marginal","wald_t":"marginal","wald_policy":"policy",
                     "band":"joint","bootstrap":"bootstrap",
                     "bootstrap_bca":"BCa","bootstrap_band":"bootstrap-band"}.items():
        if kind in row["kinds"] and tag not in seen:
            detail = " "+", ".join(sorted(required_policy-policy_hits)) if kind=="wald_policy" else ""
            pending.append("inspect "+kind+detail)
    if links["unmatched"]:
        pending.append("unmatched "+", ".join(links["unmatched"]))
    if opts["mutation_misses"]:
        pending.append("key mutation")
    def text(k,v):
        g,s,kind,n = k
        return f"{g} {s} {kind} n={n} "+", ".join(sorted(v))
    grid = "<br>".join(text(k,v) for k,v in blocks.items())
    parts = [row["id"],"/".join(row["kinds"]),grid or "no linked positive",
             ", ".join(k+" "+str(v) for k,v in links["excluded"].items()) or "—",
             ", ".join(pending) or "review options"]
    return "| "+" | ".join(x.replace("|","&#124;").replace("\n"," ") for x in parts)+" |"


def controls(rows, links, cells, options):
    """Fixed witnesses and synthetic faults. No mutation touches any file or package class."""
    def get(r):
        return [cells[x] for k,ls in links[r]["links"].items() if k in ("case","fit") for x in ls]
    # Hold the replicate count fixed on both sides of the sample-size mutation.
    a = dict(role="positive",R=100,issues=[],**{"pass":"true","family_pass":"true"})
    replicate = [c for c in get("T59.linearized_in_sample_brr") if c["a"]=="replicate_variance"]
    t53 = get("T53.stacked.binary")
    g15 = get("G15")
    altered = dict(rows["T59.linearized_in_sample_brr"])
    k = dict(altered["key"])
    k["options"] = list((dict(k["options"]) | {"replicate_type":"Fay"}).items())
    altered["key"] = k
    def accepts(r):
        return relation(r,"replicate-weight-tmle","replicate_variance","A15__linearized_brr",
                        False,{"stem"},{"exact"})=="fit"
    def policy_screen(rid):
        row = rows[rid]
        def inspect(data):
            return "inspect wald_policy" in report(row,links[rid],data,options[rid])
        if inspect(cells):
            return False
        for loc in (x for k,ls in links[rid]["links"].items() if k in ("case","fit") for x in ls):
            c = cells[loc]
            if c["slug"]+":"+c["a"]+"/"+c["b"] in POLICY_CELLS[rid]:
                return inspect(cells | {loc:c | {"coverage":None}})
        return False
    policy_rows={r for r,row in rows.items() if "wald_policy" in row["kinds"]}
    return {
        "policy_screen":len(policy_rows)==6 and policy_rows==set(POLICY_CELLS)
                        and all(policy_screen(r) for r in sorted(policy_rows)),
        "positive":verdict(a)=="pass",
        "control":verdict(a|{"role":"control"})=="excluded",
        "primary_failed":verdict(a|{"role":"primary","pass":"false"})=="failed",
        "red_family":verdict(a|{"family_pass":"false"})=="red-family",
        "declared_size":mismatch(a|{"n":10},a|{"n":11})==["declaration n"],
        "ungated":verdict(a|{"gated":False})=="reported",
        "point_only":reading({"role":"point_only","a":"x","b":"ate"},rows["T01.binary"])=="point",
        "replicate_brr":len(replicate)==3 and all(c["b"].endswith("__linearized_brr") for c in replicate),
        "swap_brr_fay":accepts(rows["T59.linearized_in_sample_brr"]) and not accepts(altered),
        "stacked_not_primary":len(t53)==1 and t53[0]["target"]=="ate" and t53[0]["status"]=="pass",
        "weighted_failed_contrast":len(g15)==1 and g15[0]["status"]=="failed" and " vs " in g15[0]["target"],
        "rmst":any("rmst" in c["target"] for c in get("G14.survival")),
        "secondary": "point-survival-curve" in links["G30.survival"]["unmatched"],
        "key_mutations":not any(o["mutation_misses"] for o in options.values())}


def main():
    rows = dict(read("D/grid_rows.jsonl"))
    live = {r.id:r for r in registered_rows()}
    assert len(rows)==459 and live.keys()==rows.keys()
    defaults = defaultdict(set)
    for _,v in table(runs/"D/grid_defaults.csv"):
        defaults[v["class"]].add(v["option"])
    recs = {r.slug:r for r in registered()}
    aliases,cites,sources = inventory()
    assert sources.keys()==rows.keys()
    issues,studies,meta = [],{},{}
    gates = {"summary":set(lh.gated_rows()),"properties":set(lh.gated_cells())}
    lg = {((c.study,c.quantity.K,c.quantity.m,c.folds,c.msm),c.name) for c in lh.calibration_cells()}
    for slug,_,ms in read("D-2/measurements.jsonl"):
        rec = recs[slug]
        cfg = json.loads((rec.artifacts/"manifest.json").read_text(encoding="utf8"))["configuration"]
        studies[slug]=compare(slug,rec,ms,gates,issues,cfg)
        meta[slug]=dict(slug=slug,folder=rec.artifacts.name,implementation=rec.implementation,
                        runner=rec.runner_module,adapter=rec.properties_module,alpha=rec.margins.alpha,
                        settings=projected_options(cfg))
    assert len(studies)==157
    data = {loc:c for ms in studies.values() for loc,c in ms.items()}
    assert len(data)==sum(map(len,studies.values()))
    options,links = {},{}
    md = ["# Support scope by declared estimand and recorded verdict","",
          "Read [the key and limitations](../../D-scope.md) before using this index. Each group has a separate provenance. A pass is a recorded cell result. No row is cleared.","",
          "| Row | Label kinds | Link, result, reading, n and declared targets | Excluded | Follow-up |",
          "|---|---|---|---|---|"]
    for rid,row in rows.items():
        options[rid]=profile(row,live[rid],defaults)
        links[rid]=join(row,studies,aliases[rid],cites[rid],sources[rid],lg)
        md.append(report(row,links[rid],data,options[rid]))
    checks=controls(rows,links,data,options)
    used = {loc for v in links.values() for g,ls in v["links"].items() if g!="excluded" for loc in ls}
    for slug,all_cells in studies.items():
        m=meta[slug]
        m["records"]={k:{f:v for f,v in c.items() if f!="slug" and
                         (c["status"]=="check" or v not in (None,"",[],{}))}
                      for k,c in all_cells.items() if k in used or c["status"]=="check"}
        m["remaining"]=[k for k,c in all_cells.items() if k not in used and c["status"]!="excluded"]
        m["counts"]=Counter(c["status"] for c in all_cells.values())
    stats = dict(rows=len(rows),studies=len(studies),all_records=len(data),linked_records=len(used),
                 issues=issues,controls=checks,linked_status=Counter(data[loc]["status"] for loc in used),
                 no_fit_or_case=[r for r,v in links.items() if not (set(v["links"]) & {"case","fit"})],
                 no_constructor=[r for r,p in options.items() if not p["gate"]],
                 unresolved_studies={r:v["unmatched"] for r,v in links.items() if v["unmatched"]})
    files={"rows.md":"\n".join(md)+"\n","checks.json":json.dumps(stats,indent=2,sort_keys=True)+"\n"}
    for name,records in (("studies",meta),("cells",links),("options",options)):
        files[name+".jsonl"]="".join(compact(v)+"\n" for v in records.values())
    print("Expected 459 rows, 157 studies, all controls true. Observed",compact(stats),flush=True)
    out.mkdir()
    for name,body in files.items():
        (out/name).write_text(body,encoding="utf8",newline="\n")
    print("Bytes", {n:len(s.encode()) for n,s in files.items()})
    if not all(checks.values()):
        print("INCONCLUSIVE: retain output and review failed controls",flush=True)


if __name__ == "__main__":
    main()
