"""Join row cases, citations, option-specific maps, declarations and observations. No fits."""
import csv
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

root = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root), str(root/"src")]
random.seed(712)
from cleverly._support_rows import BAND_CELLS, T_BAND_CELLS, POLICY_CELLS, PROJECTION_BAND_CELLS
from tests.studies.evidence.registry import registered
from tests.studies.support_cases import CASES

audit = Path(__file__).resolve().parents[2]
out = audit / "runs/D-2"
out.mkdir(exist_ok=True, parents=True)
rows = dict(map(json.loads, (audit/"runs/D/grid_rows.jsonl").read_text(encoding="utf8").splitlines()))
records = {r.slug:r for r in registered()}
slugs = {s for row in rows.values() for s in row["evidence"]}
assert len(rows) == 459 and len(slugs) == 157 and slugs <= records.keys()
cases = defaultdict(list)
for c in CASES:
    cases[c.row].append(c)
assert set(cases) == set(rows)
by_slug = defaultdict(dict)
folders = {}
configs = {}
checks = []
arm = dict(ey="P1", ey1="P1", ey0="P1", ate="P1", rr="P2", **{"or":"P2"},
           att="P3", atc="P3", ey_obs="P4", par="P4", paf="P4")

def write(name, data):
    with (out/name).open("w", encoding="utf8", newline="") as f:
        for item in data:
            print(json.dumps(item, sort_keys=True, separators=(",",":")), file=f)

for slug in sorted(slugs):
    rec = records[slug]
    folder = rec.artifacts
    folders[folder.name] = slug
    cfg = json.loads((folder/"manifest.json").read_text(encoding="utf8"))["configuration"]
    configs[slug] = {k:v for k,v in cfg.items() if re.search(
        "fold|split|repeat|learner|bin|bound|clip|trunc|bootstrap|multiplier|polic|shift|delta|cluster|arm|visit|regim|horizon|tilt|targ|cross|fluct|kernel|degree|dose|censor|miss|weight|overlap|strat", k)}
    for typ in ("summary", "properties"):
        primary = typ == "summary"
        want = rec.scenarios if primary else rec.property_cells
        required = {(a,b) for a,bs in want.items() for b in bs}
        seen = set()
        path = folder/(typ+".csv")
        if path.exists():
            with path.open(newline="",encoding="utf-8-sig") as f:
                for i,v in enumerate(csv.DictReader(f), 2):
                    if v.get("implementation",rec.implementation) != rec.implementation:
                        continue
                    a,b = (v["scenario"],v["estimand"]) if primary else (v["property"],v["cell"])
                    name = f"{folder.name}/{typ}:{i}"
                    issues = []
                    if (a,b) not in required: issues.append("not_declared")
                    if (a,b) in seen: issues.append("duplicate")
                    seen.add((a,b))
                    if primary:
                        if float(v["n"]) != rec.n_of(a): issues.append("size")
                        if float(v["replicates"]) != rec.replicates: issues.append("replicates")
                        role = ("report_only" if a in rec.reported_scenarios else
                                "point_only" if a in rec.point_only_scenarios else "primary")
                    else:
                        role = v["role"]
                    if issues: checks.append([slug,name,issues,a,b])
                    verdict = ("exclude" if issues or role not in ("positive","primary","point_only")
                               else "failed" if not primary and v["passed"].lower() != "true"
                               else "candidate")
                    by_slug[slug][name] = dict(a=a,b=b,role=role,status=verdict,
                        **{k:v[k] for k in ("n","replicates","failed_replicates","coverage","coverage_se",
                            "rate_sizes","passed","property_passed") if v.get(k)})
        for a,b in sorted(required-seen): checks.append([slug,typ,"missing",a,b])
write("declaration_checks.jsonl", checks)
write("measurements.jsonl", ([s,configs[s],by_slug[s]] for s in sorted(slugs)))

def matches(slug, token):
    # Keep all boundary matches for citations. Exact names take precedence only for the case anchor.
    for name,m in by_slug[slug].items():
        names = (m["a"],m["b"],m["a"]+"/"+m["b"])
        if token in names:
            yield name,"exact"
        elif any(n.startswith((token+"_",token+"/")) for n in names):
            yield name,"stem"

def keyed(r, m):
    if m["status"] != "candidate": return m["status"]
    fs = set(r["key"]["family"])
    if fs and fs <= {"P1","P2","P3","P4"} and m["role"] in ("primary","point_only"):
        if m["b"] in arm and arm[m["b"]] not in fs: return "other_family"
    return "candidate"

def index_anchor(r,slug,token):
    if slug not in r["evidence"]: return "outside",[]
    hits = list(matches(slug,token))
    selected = [k for k,t in hits if t=="exact"]
    if selected: return "exact",selected
    if hits: return "stem",[k for k,t in hits]
    return "unresolved",[]

def compact(values):
    return ", ".join(sorted(set(values))) or "—"

detail, md = [], ["| Row | Matched case or mapped interval and observed n | Further citations | Review |",
                  "| --- | --- | --- | --- |"]
totals = Counter()
for rid,r in rows.items():
    refs = r["evidence"]
    links,anchors,flags = [],[],set()
    hitsets = defaultdict(set)
    displays = []
    for source,inputs in [
        ("case",[(c.slug,c.cell,c.source) for c in cases[rid]]),
        *[(label,[(folders.get(t.partition(":")[0],t.partition(":")[0]),t.partition(":")[2],"")
                   for t in mapping.get(rid,())]) for label,mapping in (
                      ("band",BAND_CELLS),("t_band",T_BAND_CELLS),("projection_band",PROJECTION_BAND_CELLS),
                      ("policy_weighted",POLICY_CELLS))]]:
        for slug,token,loc in inputs:
            mode,hits = index_anchor(r,slug,token)
            good = [k for k in hits if keyed(r,by_slug[slug][k])=="candidate"]
            if not good: flags.add(source+"_"+(mode if not hits else "no_positive"))
            if mode=="stem": flags.add(source+"_stem")
            if mode=="exact":
                hitsets[slug].update(good)
            anchors.append([source,slug,token,loc,mode,hits,good])
            identified = defaultdict(set)
            for k in good:
                m=by_slug[slug][k]
                prefix = m["role"] if m["role"]!="positive" else m["a"]
                identified[prefix].add(m["n"])
            ns = " ".join(t+"="+"/".join(sorted(nums)) for t,nums in identified.items())
            displays.append(f"{source} {slug}/{token} {mode} {ns or '—'}")
    cited = defaultdict(set)
    for citation in r["cells"]:
        prefix,_,name = citation.partition(":")
        targets,token = ([prefix],name) if prefix in records else (refs,citation)
        resolution = {}
        for slug in targets:
            hits = [[k,mode,keyed(r,by_slug[slug][k])] for k,mode in matches(slug,token)]
            if hits:
                resolution[slug] = hits
                cited[slug].update(k for k,mode,status in hits if status=="candidate")
        status = {x[2] for hits in resolution.values() for x in hits}
        if not status: flags.add("citation_unresolved")
        elif "candidate" not in status: flags.add("citation_no_positive")
        links.append([citation,resolution])
    for slug in refs:
        if not cited[slug] and not hitsets[slug]: flags.add("study_unattached")
    exact = set().union(*hitsets.values())
    candidates = set().union(*cited.values())
    if not exact: flags.add("no_exact_positive")
    if not candidates & exact: flags.add("no_case_citation_overlap")
    if "band" in r["kinds"] and not any("band" in x[0] for x in anchors):
        flags.add("band_without_map")
    if exact: totals["rows_with_exact_candidate"] += 1
    totals.update(flags)
    detail.append(dict(row=rid,anchors=anchors,citations=links,flags=sorted(flags),
                       unmatched_studies=[s for s in refs if not (hitsets[s] or cited[s])],
                       extra=sorted(candidates-exact)))
    md.append("| "+" | ".join(v.replace("|","&#124;") for v in (
        rid,"<br>".join(displays),str(len(candidates-exact)),compact(flags)))+" |")
write("links.jsonl",detail)
(out/"cases.md").write_text("\n".join(md)+"\n",encoding="utf8")
print("Rows",len(rows),"studies",len(slugs),"cells",sum(map(len,by_slug.values())),
      "declaration exceptions",len(checks),checks[:4])
print(totals)
for d in detail:
    if "no_exact_positive" in d["flags"] or d["unmatched_studies"]:
        print(d["row"],d["flags"],d["unmatched_studies"],[(x[1],x[2]) for x in d["anchors"] if not x[-1]])
