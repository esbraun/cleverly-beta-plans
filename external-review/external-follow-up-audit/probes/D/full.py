"""D, frozen ledgers and source defaults only. No estimates, verdicts or imports of study code."""
import ast
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
import random
import sys

random.seed(78023)
lib = Path(sys.argv[1]).resolve()
runs = Path(__file__).resolve().parents[2] / "runs"
out = runs / "D-full"


def read(file):
    with (runs / file).open(encoding="utf8") as f:
        yield from map(json.loads, f)


def indexed(file, field="id"):
    entries = list(read(file))
    result = {r[field]: r for r in entries}
    assert len(result) == len(entries)
    return result


def dump(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def union(records):
    return {k:v for s in records for k,v in s["records"].items()}


def source_defaults():
    # Keep the old inventory intact. Add the actual Riesz groups, IPW and fit signatures.
    defs = defaultdict(dict)
    with (runs / "D/grid_defaults.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            defs[row["class"]][row["option"]] = [row["default expression"], row["source"]]
    for rel, wanted in {
        "methods.py":["RieszTargeting"], "riesz/representers.py":["DirectRiesz"],
        "estimators/tmle.py":["TMLE"],
        "longitudinal/estimator.py":["SequentialIPW","_SequentialEstimator"],
        "longitudinal/blip.py":["BlipProjection"],
        "longitudinal/structural.py":["StructuralNestedMean"]
    }.items():
        src = "src/cleverly/" + rel
        for cls in ast.parse((lib / src).read_text(encoding="utf8")).body:
            if not isinstance(cls, ast.ClassDef) or cls.name not in wanted:
                continue
            for part in cls.body:
                if isinstance(part, ast.AnnAssign) and part.value and cls.name in ("RieszTargeting","DirectRiesz"):
                    defs[cls.name][ast.unparse(part.target)] = [ast.unparse(part.value), f"{src}:{part.lineno}"]
                if isinstance(part, ast.FunctionDef) and part.name in ("__init__", "fit"):
                    group = cls.name + (".fit" if part.name == "fit" else "")
                    a = part.args
                    for k,v in list(zip(reversed(a.args),reversed(a.defaults)))+list(zip(a.kwonlyargs,a.kw_defaults)):
                        if v and not k.arg.startswith("_"):
                            defs[group][k.arg] = [ast.unparse(v), f"{src}:{k.lineno}"]
    assert defs["SequentialIPW"]["normalization"][0] == "'hajek'"
    assert defs["RieszTargeting"]["submodel_alpha"][0]=="0.9995"
    assert "treatment_covariates" in defs["TMLE.fit"] and "eliminate" in defs["_SequentialEstimator.fit"]
    return defs


def groups(row, prior):
    names = list(prior["constructors"])
    engine = row["key"]["engine"][0]
    if engine=="ipw":
        names.append("SequentialIPW")
    if engine=="riesz_tmle":
        names[names.index("Targeting")] = "RieszTargeting"
        if prior["options"].get("representer")=="direct":
            names.append("DirectRiesz")
    fit = {"snmm":"StructuralNestedMean", "blip_tmle":"BlipProjection"}.get(engine,
          "TMLE" if row["key"]["kind"]=="point" else "_SequentialEstimator")
    return names, fit+".fit"


def words(s):
    return set(s.split())


SELECT = words("selection_folds selection_inner_folds selection_estimand selection_split loss penalty")
SEARCH = SELECT | words("candidates lambdas treatment_candidates ordering preorder")
BAND = words("simultaneous n_multiplier multiplier_kind band_scale band_reference")
BOOT = words("n_bootstrap bootstrap_resampling bootstrap_interval")
SURV = BOOT | words("survival_model targeting repeats q_bounds node_bounds ratio_trim msm isotonic "
                    "pseudo_learner competing_learner density_bins ratio stopping iterate step_bound")
DRIFT = words("reduction reduced_outcome_learner reduced_treatment_learner reduced_mechanism_residual_learner "
              "reduced_crossfit update_order evaluation randomized step_size step_search tol")
RZ = BOOT | words("fold_evaluation targeting_scheme intermediate_learner competing_learner "
                  "screen_treatment min_retain hazard_pooling outcome_by_arm survival_model hazard_library "
                  "censoring_library variance cluster_variance keep_learners")
RZ_MECH = words("treatment_learner missingness_learner censoring_learner density_bins ratio")
AI = words("fluctuation q_bounds alpha target_weights step_size targeting outcome_by_arm conditional_form "
           "iterate stopping step_bound step_search ratio density_bins learned_rule policies incremental "
           "msm intermediate_learner max_memory_bytes targeting_scheme cv_evaluation n_bootstrap bootstrap_resampling")
POINT_AXES = {"interventions":{"P5","P6","P11","P12"}, "policies":{"P7"}, "incremental":{"P8","P9"},
              "learned_rule":{"P11","P12"}, "effect_modification":{"P13","P14"}, "msm":{"P10"}}


def disposition(row, group, name):
    k = row["key"]
    eng = k["engine"]
    point = k["kind"]=="point"
    o = dict(k["options"])
    families = set(k["family"])
    kinds = set(row["kinds"])
    split = set(k["splitting"])
    direct = o.get("representer")=="direct"
    # Put the outer option group first. Inference.alpha and TMLE.alpha are unrelated.
    if group=="DirectRiesz":
        return "restricted" if name in {"target","max_iter","c3"} else "representer profile"
    if group=="Inference" and name=="alpha":
        name="alpha_sig"
    if group=="RieszTargeting" and name=="kind":
        name="fluctuation"
    if eng[0]=="riesz_tmle":
        if name in RZ or (direct and name in RZ_MECH):
            return "restricted"
        if not point and name in words("stratify_by split_plan missingness_learner"):
            return "restricted"
        if point and name in {"pseudo_learner","censoring_learner"}:
            return "restricted"
        if name in words("models cross_fitting targeting inference runtime name"):
            return "container"
        if name in words("mediated_treatment_learner mediated_intermediate_learner sampling_learner phase_one_learner"):
            return "other route"
    if eng[0]=="adaptive_iptw" and name in AI:
        return "restricted"
    if eng[0]=="collaborative_tmle":
        if not point and name in (SURV | BAND | SEARCH | words("strategy patience oat_design treatment_learner censoring_learner")):
            return "restricted"
        if point and name in words("targeting_scheme cv_evaluation learned_rule conditional_form"):
            return "restricted"
        if eng[1] in {"derivative","oat"} and name in SELECT:
            return "restricted"
        if eng[1]=="derivative" and name in words("target_weights screen_treatment min_retain patience"):
            return "restricted"
        if name=="lambdas" and eng[1] not in {"derivative","lasso"}:
            return "other route"
        if name=="treatment_candidates" and eng[1] not in {"derivative","learners"}:
            return "other route"
        if name=="candidates" and eng[1]!="discrete":
            return "other route"
        if name in {"ordering","preorder"} and eng[1]!="ordered":
            return "other route"
    if eng[0]=="drtmle":
        if not point and name in (SURV|DRIFT|{"simultaneous"}):
            return "restricted"
        if not point and name=="guard":
            return "drift on/off"
        if point and name=="conditional_form":
            return "restricted"
    if eng[0] in ("ipw","gcomp","parametric_gformula") and name=="msm":
        return "restricted"
    if eng[0]=="ipw" and name in {"outcome_learner","pseudo_learner","density_bins"}:
        return "restricted"
    if eng[0]=="parametric_gformula" and name=="pseudo_learner":
        return "restricted"
    if name in words("n_jobs threads_per_fit max_memory_bytes keep_learners run_id"):
        return "execution"
    if name=="random_state":
        return "seed"
    if name=="alpha_sig":
        return "confidence" if kinds-{"point"} else "no interval kind"
    if name in BAND:
        if "band" in kinds:
            return "band profile"
        return "bootstrap joint" if "bootstrap_band" in kinds else "no band kind"
    if name in BOOT:
        return "bootstrap settings" if any(x.startswith("bootstrap") for x in kinds) else "no bootstrap kind"
    if name in words("strategy oat_design"):
        return "engine"
    if name=="variance":
        return "policy variance" if "wald_policy" in kinds else "no policy kind"
    if name=="cluster_variance":
        return "jackknife unmatched" if k["dependence"] in {"clustered","t"} else "other route"
    if name=="joint_learner":
        return "network settings" if name in o else "other route"
    if name=="joint_initial" and "joint_learner" not in o:
        return "other route"
    if name in {"phase_one_learner","sampling_learner","sampling_bounds"}:
        if "sampling" not in o:
            return "other route"
        if name=="sampling_bounds":
            return "sampling floor"
    if name=="intermediate_learner" and "intermediate" not in k["missing"]:
        return "other route"
    if name=="missingness_learner" and k["missing"]==["complete"]:
        return "other route"
    if name=="replicate_variance" and "replicate_type" not in o:
        return "other route"
    if name in words("screen_treatment min_retain"):
        return "restricted" if "known_mechanism" in k["qualifiers"] else "treatment screen"
    if name=="horizons" or name=="restricted_horizons":
        return "time grid" if families & words("survival competing repeated") else "other route"
    if name in ("family","q_bounds"):
        return "outcome" if name=="family" or "bounded" in k["outcome"] else "other route"
    if name in words("g_bounds nuisance_bound"):
        return "bound screen"
    if name in ("alpha","submodel_alpha"):
        return "other route" if o.get("fluctuation")=="linear" else "logistic bound"
    if name in ("node_bounds","ratio_trim","patience","evaluation"):
        return "presence plus value" if o.get(name) else "absent on row"
    if name in words("iterate step_bound step_search"):
        if o.get("stopping")=="relative":
            return "relative rule"
        return "step class" if name!="iterate" else "key"
    if name in words("step_size tol max_iter max_outer"):
        return "numerical path"
    if name in words("enabled cross_fit cv_evaluation targeting_scheme fold_evaluation"):
        return "split"
    if name=="n_folds":
        return "outer count" if "outer_folds" in o else ("in sample" if "in_sample" in split else "fold count")
    if name=="repeats":
        return "odd minimum" if "repeats" in o else ("repeat count" if "repeated" in split else "single split")
    if name=="split_plan":
        return "partition" if "supplied_plan" in split else "no external plan"
    if name in ("stratify_folds","stratify_by"):
        return "other route" if "in_sample" in split else "partition"
    if name.endswith("_learner") or name=="learner_folds":
        return "learner role"
    if name in o:
        return "key"
    if name in ("ratio","density_bins"):
        return "density detail" if (o.get("ratio")=="density" or "P10" in families) and (
            set(k["treatment"]) & {"continuous","mixed","vector"}) else "other route"
    if name in POINT_AXES:
        active = families & POINT_AXES[name] if point else (name=="msm" and "msm" in families)
        return "target details" if active else "other route"
    if name in words("estimands reference regimens features weights weights_kind blip_features"):
        return "target details"
    if name in SEARCH:
        return "search design"
    if name in words("n_draws n_derivative_draws covariate_types"):
        return "simulation recipe"
    if name in words("positivity_margin min_eigenvalue"):
        return "refusal threshold"
    return "inspect"

def passes_route(row, design):
    # The full-refit anchors span unrelated laws and splits.
    k = row["key"]
    law = ("point" if k["kind"]=="point" else "clustered" if k["dependence"]!="iid"
           else "survival" if "survival" in k["family"] else "end_of_study")
    if design.get("law") != law:
        return "other law"
    if (design.get("folds")==1) != ("in_sample" in k["splitting"]):
        return "other split"
    if design.get("bootstrap") and "bootstrap" not in row["kinds"]:
        return "no bootstrap kind"
    return None


def local_sources(c, issue, extra):
    # Do not borrow any field from a sibling, a constructor or the global manifest.
    src = {key:c[key] for key in ("kwargs","manifest_setting","law") if c.get(key)}
    ds = issue.get("declarations") or []
    if len(ds)==1 and ds[0].get("setting") is not None:
        src["supplement"] = {"setting":ds[0]["setting"]}
    if extra.get("plan",{}).get("design"):
        src["residual"] = extra["plan"]["design"]
    return src


def target(c, issue, extra):
    ds = issue.get("declarations") or []
    return extra.get("plan",{}).get("target") or (ds[0].get("target") if len(ds)==1 else None) or c.get("target")


def evidence(row, old, weak, data, issues, residual):
    kept, other, ledger = {}, {}, defaultdict(set)
    for group,locs in old["links"].items():
        if group=="excluded":
            continue
        for loc in locs:
            s,c = data[loc]
            assert s["slug"] in row["evidence"]
            extra = residual.get(loc,{})
            issue = issues.get(loc,{})
            link = weak["records"][loc]["relation"] if weak else group
            context = local_sources(c, issue, extra)
            scope = "weak" if weak else "anchor"
            if link in {"outside","ineligible","transfer","stem","citation-stem","citation"}:
                scope = link
            if s["folder"]=="full_refit_bootstrap" and "residual" in context:
                scope = passes_route(row,context["residual"]) or "refit design"
            if scope not in {"anchor","weak","refit design"} or c["status"] in {"excluded","reported"}:
                other[loc] = scope if c["status"] not in {"excluded","reported"} else c["status"]
                continue
            tag = "primary" if "/summary:" in loc else c["a"]
            if c["role"]=="point_only":
                tag = "point primary"
            if scope=="refit design":
                tag = "refit" if context["residual"].get("bootstrap") else "derived"
            if tag=="interval_calibration" and ("__boot" in c["b"] or "bca" in c["b"]):
                tag = "bootstrap calibration"
            marker = "!" if c.get("pass")=="false" else ("~" if c.get("family_pass")=="false" else
                     ("?" if c["status"]!="pass" else ""))
            ledger[tag+marker].add(str(c.get("n","—")))
            kept[loc] = dict(scope=scope, via=link, n=c.get("n"), status=c["status"],
                target=target(c,issue,extra), check=tag, cell=c.get("pass"), family=c.get("family_pass"),
                repair=("residual" if extra else issue.get("match")), local=context)
    return kept, other, {tag:sorted(v,key=lambda x:(len(x),x)) for tag,v in ledger.items()}


def data_axes(row, prior):
    k, o = row["key"], prior["options"]
    axes = dict(outcome=k["outcome"],arity=k["treatment"], splitting=k["splitting"],
        dependence=k["dependence"], learner_pin=row.get("stacked_score_learners"),
        bound=prior.get("studied_g_bounds"), maps=prior.get("maps"))
    axes["units_min"] = o.get("units")
    for name in ("cluster_count","cluster_size","tilt_ratio","rr_delta","repeats","outer_folds",
                 "split_source","replicate_type","replicate_variance","density_bins","density_learner",
                 "density_learner_family","markov_order","covariate_features","treatment_adjustment",
                 "dose_atoms","node_bounds","fitted_policy","tuned_cap","ratio_trim","sampling","prevalence"):
        if name in o:
            axes[name] = o[name]
    spaces = ["width/n","category levels","overlap and response law","learner and tuning"]
    if "units" not in o:
        spaces.append("n below grid")
    if k["dependence"] in {"clustered","t"}:
        spaces.append("J and composition inside tier")
    if "replicate_type" in o:
        spaces.append("replicate count/layout within design")
    if k["weighting"]!="none":
        spaces.append("weight concentration")
    if k["missing"]!=["complete"]:
        spaces.append("missingness pattern")
    if "strata" in k["qualifiers"]:
        spaces.append("strata and cell sizes")
    if "gaussian" in k["outcome"]:
        spaces.append("tail and numerical range")
    if o.get("treatment_adjustment"):
        spaces.append("treatment covariate list")
    if o.get("sampling"):
        spaces.append("selection probabilities")
    if o.get("prevalence"):
        spaces.append("prevalence and case mix")
    if k["kind"]=="longitudinal":
        spaces.append("history and regimen values")
        if set(k["family"]) & {"competing","survival"}:
            spaces.append("event, horizon and cause")
    if o.get("markov_order"):
        spaces.append("history order")
    if o.get("dose_atoms"):
        spaces.append("atom locations and mass")
    if set(k["family"]) & words("P5 P6 P7 P8 P9 P10 P11 P12 P13 P14 mtp msm tilt stochastic learned rule"):
        spaces.append("intervention, rule or basis within profile")
    if "continuous" in k["treatment"] or "vector" in k["treatment"]:
        spaces.append("dose support or components")
    return dict(axes=axes, inside_or_outside_grid=spaces)


def main():
    rows = dict(read("D/grid_rows.jsonl"))
    studies = indexed("D-scope/studies.jsonl","slug")
    data = {loc:(s,c) for s in studies.values() for loc,c in s["records"].items()}
    supplement = indexed("D-supplement/links.jsonl")
    issues = union(read("D-supplement/issues.jsonl"))
    residual = indexed("D-residual/records.jsonl","loc")
    options = indexed("D-scope/options.jsonl")
    old = indexed("D-scope/cells.jsonl")
    defs = source_defaults()
    assert len(rows)==459 and rows.keys()==old.keys()==options.keys()
    assert len(supplement)==77 and len(studies)==157 and len(residual)==1144
    assert set(supplement)=={r for r in rows if not {"fit","case"} & set(old[r]["links"])}
    for name in ("D-scope","D-supplement","D-residual"):
        assert all(json.loads((runs/name/"checks.json").read_text(encoding="utf8"))["controls"].values())
    by_study = {}
    for slug,s in studies.items():
        cfg = json.loads((lib/"tests/canonical"/s["folder"]/"manifest.json").read_text(encoding="utf8"))["configuration"]
        # Extract exact-name fields only, clearly separate from cell values.
        by_study[slug] = dict(folder=s["folder"], margin_alpha=s["alpha"],
            context={name:v for name,v in cfg.items() if (
                any(name in d for d in defs.values()) or name in words("folds K p J clusters categories learner "
                    "learners overlap propensity delta truncation arms covariates horizon treatment_levels"))
                    and len(dump(v))<500})
    records, profiles, counts = {}, {}, Counter()
    md = ["# D · Row-specific option and sample-size screens","",
        "Read [the interpretation](../../D-full.md) first. A listed measurement is a candidate. "
        "Values under manifest are context only. A dash gives no local reading.","",
        "| ID | Route and profile | Candidate check and n | Cell-local field names | Manifest context by cited study | Further data or design variation |",
        "|---|---|---|---|---|---|"]
    def fmt(values):
        return ", ".join(sorted(values)) or "—"
    for rid,row in rows.items():
        prior = options[rid]
        names, fit = groups(row,prior)
        flags = defaultdict(list)
        for group in names:
            assert group in defs and defs[group], group
            for name in defs[group]:
                key = name if (group not in {"Inference","DirectRiesz","RieszTargeting"}) else group+"."+name
                flags[disposition(row,group,name)].append(key)
        for label in flags:
            flags[label] = sorted(set(flags[label]))
        fingerprint = dump([names,fit,flags])
        profile = profiles.setdefault(fingerprint, f"V{len(profiles)+1}")
        kept,other,ledger = evidence(row,old[rid],supplement.get(rid),data,issues,residual)
        local = set()
        for c in kept.values():
            for src,obj in c["local"].items():
                if isinstance(obj,dict):
                    local.update(src+"."+str(k) for k in obj)
        details = data_axes(row,prior)
        context = {slug:by_study[slug]["context"] for slug in row["evidence"]}
        mode = "refined" if rid in supplement else "anchor"
        if not kept:
            mode = "transfer only" if "transfer" in other.values() else "none retained"
        counts[mode]+=1
        if not local:
            counts["no local field"]+=1
        if flags.get("inspect"):
            counts["inspect"]+=1
        record = dict(id=rid, profile=profile, route=mode, studies=row["evidence"],
            unresolved_citations=old[rid].get("unmatched"), measurements=kept, separate=other, **details)
        records[rid]=record
        parts = [rid, mode+" "+profile, "<br>".join(tag+" "+"/".join(vals) for tag,vals in ledger.items()) or "—",
            fmt(local), "<br>".join(slug+" "+fmt(vals) for slug,vals in context.items()),
            fmt(details["inside_or_outside_grid"])]
        md.append("| "+" | ".join(s.replace("|","&#124;").replace("\n"," ") for s in parts)+" |")
    md += ["","## Constructor profiles","","Expand defaults and source positions in [defaults](defaults.json). "
        "The fit argument list is a role inventory for the shared family. Applicability depends on the row.","",
        "| Profile | Constructors and fit surface | Disposition and names |","|---|---|---|"]
    for fp,p in profiles.items():
        names,fit,flags=json.loads(fp)
        md.append("| "+p+" | "+fmt(names+[fit])+" | "+"<br>".join(tag+" → "+fmt(vals) for tag,vals in flags.items())+" |")
    def how(r,n):
        return disposition(rows[r],options[r]["constructors"][0],n)
    def mutate(r,name,value):
        row=rows[r]
        opt=dict(row["key"]["options"])
        opt[name]=value
        return row|{"key":row["key"]|{"options":list(opt.items())}}
    # Changes in memory only, re-evaluated through the same readers.
    mutation = mutate("T01.binary","treatment_adjustment",True)
    witness = {"law":"point","folds":1,"bootstrap":200}
    tests = dict(
        ids=len(records)==459, slots=len(profiles)>1,
        fold_switch=how("T01.binary","n_folds")=="in sample" and how("T02.binary","n_folds")=="fold count",
        count_key=how("G42.repeated","n_folds")=="outer count",
        disabled_band=how("T04","n_multiplier")=="no band kind",
        refusal=how("C10.multi_arm","penalty")=="restricted" and how("C02.greedy","penalty")=="search design",
        guard=how("G51.estimated","guard")=="drift on/off",
        normalization=how("G28.d2.ipw.hajek","normalization")=="key",
        alpha=disposition(rows["RZ01"],"Inference","alpha")=="confidence" and
              disposition(rows["RZ01"],"RieszTargeting","submodel_alpha")=="logistic bound",
        adjustment="treatment covariate list" not in records["T01.binary"]["inside_or_outside_grid"] and
             "treatment covariate list" in data_axes(mutation,{"options":dict(mutation["key"]["options"])})["inside_or_outside_grid"],
        law_shift=passes_route(rows["T01.binary"],witness) is None and
                  passes_route(rows["T01.binary"],witness|{"law":"survival"})=="other law",
        fold_shift=passes_route(rows["T01.binary"],witness|{"folds":5})=="other split",
        refit="full_refit_bootstrap/properties:6" in records["T01.binary"]["measurements"] and
              "full_refit_bootstrap/properties:6" not in records["G01"]["measurements"],
        g46=records["G46.tmle.categorical_k5_learned"]["route"]=="none retained",
        t58=records["T58.stochastic.stacked"]["route"]=="transfer only",
        missing_context=local_sources({"settings":{"n_folds":9}}, {}, {})=={} and
            local_sources({"kwargs":{"n_folds":3}}, {}, {})=={"kwargs":{"n_folds":3}},
        target_overlay=target({"target":"a"},{},{"plan":{"target":"b"}})=="b")
    summary = dict(rows=len(rows), studies=len(studies), profiles=len(profiles), counts=counts,
        inspect=sorted({x for fp in profiles for x in json.loads(fp)[2].get("inspect",[])}),
        controls=tests, expected="459 IDs, 157 studies, all controls true. Inspect counts are descriptive.")
    out.mkdir()
    for name,obj in {"checks":summary, "defaults":defs, "studies":by_study,
                     "profiles":{p:json.loads(fp) for fp,p in profiles.items()}}.items():
        (out/(name+".json")).write_text(json.dumps(obj,indent=2,ensure_ascii=False,sort_keys=True)+"\n",encoding="utf8")
    (out/"rows.md").write_text("\n".join(md)+"\n",encoding="utf8")
    (out/"rows.jsonl").write_text("".join(dump(r)+"\n" for r in records.values()),encoding="utf8")
    print(dump(summary), flush=True)
    if not all(tests.values()):
        print("Inconclusive. Check failed discriminators before interpreting.")


if __name__ == "__main__":
    main()
