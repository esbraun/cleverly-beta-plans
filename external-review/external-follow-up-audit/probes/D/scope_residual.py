"""Read-only D residual. No study imports, evaluation of library code or fitted object construction."""
import ast
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

root = Path(sys.argv[1]).resolve()
runs = Path(__file__).resolve().parents[2]/"runs"
out = runs/"D-residual"
assert not out.exists()


def load(path):
    with (runs/path).open(encoding="utf8") as f:
        yield from map(json.loads, f)


def jsonline(v):
    return json.dumps(v, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def number(value):
    return int(float(value)) if value and value.lower() not in {"nan", "na"} else None


def module_path(name):
    return "tests/studies/"+name+".py"


def source_name(name):
    assert name.startswith("tests.studies.") and name.count(".") == 2, name
    return name.rsplit(".", 1)[1]


def literal(node, env):
    # No attribute lookup, function calls, imports, comprehensions, exec or eval.
    if isinstance(node, ast.Constant) and type(node.value) in (int, float, str, bool, type(None)):
        return node.value
    if isinstance(node, ast.Name):
        return env[node.id]
    if isinstance(node, (ast.List, ast.Tuple)):
        return [literal(x, env) for x in node.elts]
    if isinstance(node, ast.Dict):
        vals = {}
        for k, value in zip(node.keys, node.values):
            if k is None:
                vals.update(literal(value, env))
            else:
                vals[literal(k, env)] = literal(value, env)
        return vals
    raise ValueError(type(node).__name__)


@lru_cache(None)
def source(name):
    path = root/module_path(name)
    body = path.read_text(encoding="utf-8-sig")
    tree = ast.parse(body)
    env, refs, groups, readers = {}, {}, {}, {}
    if name == "stratified_drtmle_foldwise_ladder":
        shared = source("stratified_drtmle_foldwise")[0]
        for k in ("POSITIVE","CONTROL"):
            env[k] = shared[k]
            refs[k] = next((v.lineno for v in tree.body if isinstance(v,ast.ImportFrom)
                            and any(a.name==k for a in v.names)),None)
    for item in tree.body:
        if isinstance(item, ast.FunctionDef):
            if re.search(r"cell|fit|replic|row|verdict|parameter|measure|summarize", item.name):
                readers[item.name] = [item.lineno, item.end_lineno]
        if not isinstance(item, (ast.Assign, ast.AnnAssign)):
            continue
        dest = item.targets[0] if isinstance(item, ast.Assign) else item.target
        if not isinstance(dest, ast.Name):
            continue
        key = dest.id
        refs[key] = item.lineno
        try:
            env[key] = literal(item.value, env)
        except (KeyError, ValueError, TypeError):
            env.pop(key, None)
        if key == "GROUPS" and item.value:
            for obj in ast.walk(item.value):
                if not isinstance(obj, ast.Call) or not isinstance(obj.func, ast.Name):
                    continue
                if obj.func.id != "Group" or len(obj.args) < 3:
                    continue
                try:
                    label, law, n = [literal(x, env) for x in obj.args[:3]]
                    if isinstance(label, str) and isinstance(n, int):
                        groups[label] = [law, n, obj.lineno]
                except (ValueError, KeyError, TypeError):
                    continue
    return env, refs, groups, readers


def sources_for(slug, meta):
    p, s = source_name(meta["adapter"]), source_name(meta["runner"])
    aux = []
    if slug.startswith("canonical-categorical-ltmle"):
        aux = ["categorical_longitudinal_properties", "categorical_longitudinal_common"]
    if slug == "canonical-ltmle-competing-crossfit":
        aux = ["ltmle_competing_properties"]
    if slug.startswith("weighted-ltmle"):
        aux = ["weighted_longitudinal_properties_common"]
    if slug in ("deterministic-regimes", "stochastic-regimes"):
        aux = ["regime_property_helpers"]
    if slug in ("deterministic-regimes", "stochastic-regimes", "incremental-interventions", "shift-policies"):
        aux += ["intervention_study_helpers"]
    if slug in ("fold-evaluated-strata","learned-rule-strata","learned-rule-contrast"):
        aux += ["_"+slug.replace("-", "_")+"_law"]
    if slug.startswith("learned-regimen-"):
        aux.append("_learned_regimen_k3_law" if "three-node" in slug else "_learned_regimen_law")
    if slug == "stratified-drtmle-foldwise":
        aux.append("stratified_drtmle_foldwise")
    if slug == "canonical-multi-arm-drtmle":
        aux.append("multi_arm_properties")
    if slug == "projection-evidence":
        aux.append("projection_evidence_law")
    return list(dict.fromkeys([p, *aux, s]))


class Metadata:
    def __init__(self, names):
        self.names = names
        self.used = {}

    def get(self, *keys, otherwise=None):
        for key in keys:
            for name in self.names:
                env, refs, _, _ = source(name)
                if key in env:
                    self.used[key] = f"{name}:{refs[key]}"
                    return env[key]
        return otherwise

    def name(self, key, label):
        table = self.get(key)
        return table.get(label) if isinstance(table, dict) else None


def catalog(names):
    for name in names:
        env, refs, groups, readers = source(name)
        yield dict(module=module_path(name), readers=readers, groups=groups,
                   constants={key:[refs[key],v] for key,v in env.items()
                              if re.search(r"REPLICATES$|_N$|_SIZES$|^N$|BUDGET|^LADDER$|^CONTRASTS$",key)
                              and isinstance(v,(int,str,list,dict)) and len(str(v))<3000})


def subjects(meta):
    data = {}
    path = root/"tests"/"canonical"/meta["folder"]/"properties.csv"
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, v in enumerate(csv.DictReader(f), 2):
            if v.get("implementation", meta["implementation"]) != meta["implementation"]:
                continue
            loc = f'{meta["folder"]}/properties:{i}'
            data[loc] = dict(a=v["property"], b=v["cell"], n=number(v.get("n")), role=v["role"],
                             R=number(v.get("replicates")), failed=number(v.get("failed_replicates")),
                             passed=v.get("passed","").lower(), family_pass=v.get("property_passed","").lower(),
                             sizes=v.get("rate_sizes",""))
    return data


def rate_label(slug, b):
    if slug == "riesz-direct":
        m = re.fullmatch(r"(dl_\w+)__D-sieve_ate_n(\d+)",b)
    else:
        m = re.fullmatch(r"(?:(.+)__)?n_(\d+)",b)
    return (m[1] or "",int(m[2])) if m else (None,None)


def ladder(slug, c, data):
    label = re.sub(r"^(?:(.+)__)?(?:empirical_sd|reported_se)$", r"\1", c["b"])
    family = "root_n_points" if slug == "adaptive-iptw" else "root_n_and_efficiency"
    selected = {}
    for loc,v in data.items():
        if v["a"] != family:
            continue
        prefix,n = rate_label(slug,v["b"])
        if prefix == label and n == v["n"]:
            # A first-rung control is part of the slope, never a new positive target.
            selected[loc] = {k:v[k] for k in ("b","n","R","role","failed")}
    sizes = sorted(x["n"] for x in selected.values())
    declared = [int(v.replace(",","")) for v in c["sizes"].split(";") if v.strip()]
    ok = len(set(sizes)) == len(sizes) >= 2 and (not declared or sizes == declared)
    ok = ok and all(x["R"] for x in selected.values())
    return dict(label=label, statistic=c["b"].split("__")[-1], rungs=selected,
                n=max(sizes) if ok else None, R=sum(x["R"] for x in selected.values()) if ok else None,
                failures=sum(x["failed"] or 0 for x in selected.values()) if ok else None,
                sizes=declared, unique=bool(ok))


def ctmle(slug,a,b,m):
    # Group is authoritative for law and sample size. The explicit cell constructors in
    # each canonical module use the group budget, not the primary replication count.
    name = next((name for name in m.names if name.startswith("canonical_ctmle_")),None)
    if name is None:
        raise KeyError("canonical C-TMLE module")
    p = b.split("__")
    group = p[0]
    fit = "main"
    target = "ate"
    if a == "generated_design":
        group = ("three_arm_generated_design" if slug.endswith("extensions") else
                 "crossfit_generated_design" if slug.endswith("crossfit") else "generated_design")
        if (p[0],len(p)) != (("three_arm_active",3) if slug.endswith("extensions") else ("binary_active",2)):
            raise ValueError("unexpected generated-design cell")
        fit = {"oracle_design":"oracle","estimated":"estimated"}[p[1]]
        target = p[-1] if len(p)==3 else "ate"
    elif a == "type_i_error":
        group = "crossfit_null" if slug.endswith("crossfit") else p[0]
        target = p[-1] if len(p)>1 else "ate"
    elif a == "power":
        group = "power"
    elif a == "simultaneous_coverage":
        target = "max_t"
        if group == "three_arm":
            fit = "band"
    elif a == "interval_calibration" and p[-1] == "corrected":
        target = p[1]
        if group.startswith("n_"):
            group = "ladder_"+group[2:]
        if group in {"kappa_linear","kappa_cubic"}:
            fit,group = group[6:],"kappa_law"
    else:
        raise ValueError("unmapped parametric recipe")
    law,n,line = source(name)[2][group]
    m.used["group"] = f"{name}:{line}"
    target = re.sub(r"^(ate|log_rr|log_or)_(\d+)_vs_(\d+)$",r"\1[\2 vs \3]",target)
    target = re.sub(r"^(ey|par|paf)_(\d+)$",r"\1[\2]",target)
    design = dict(law=law,group=group,fit=fit)
    if a=="simultaneous_coverage":
        key = {"three_arm":"BAND_REF1","three_arm_crossfit":"BAND_REF0","binary_population":"POPULATION"}[group]
        design["members"] = source(name)[0][key]
        m.used[key] = f"{name}:{source(name)[1][key]}"
    return n,m.name("BUDGETS",group),target,design


def bootstrap(b,m):
    label, suffix = b.split("__")
    if suffix != "correctly_specified":
        raise ValueError("wrong bootstrap role")
    [spec] = [x for x in m.get("CELLS",otherwise=[]) if x["label"]==label]
    if label.startswith("boot_") != bool(spec["bootstrap"]):
        raise ValueError("incompatible bootstrap group")
    if label.startswith("boot_ate_point"):
        name = "ate"
    elif label.startswith("boot_ate"):
        name = "ate_regimen[always vs never]"
    elif label.startswith("boot_ey"):
        name = "ey_regimen[always]"
    elif label.startswith("boot_risk"):
        name = "risk_regimen[always @ t="+label.split("_")[1][4:]+"]"
    elif "rmst" in label:
        name = "RMST always"+(" vs never" if "contrast" in label else "")+" t=5"
    elif label in ("rr_end_of_study","or_end_of_study"):
        name = "log "+label.split("_")[0]+" always vs never"
    elif label in ("rr_survival","survival_rr_survival"):
        name = "log RR "+("survival" if label.startswith("survival") else "risk")+" always vs never"
    else:
        name = None
    return spec["n"],spec["replicates"],name,spec


def budget(slug,a,b,m):
    """Specific positive arm budgets only. No CSV n or R is an input."""
    prefix = b.split("__")[0]
    if a=="root_n_and_efficiency":
        hit = re.search(r"(?:^|__)n_(\d+)$",b)
        if not hit or int(hit[1]) not in m.get("RATE_SIZES",otherwise=[]):
            raise ValueError("rung outside declared ladder")
        return int(hit[1]),m.get("RATE_REPLICATES")
    if a=="double_robust_contraction":
        sizes = m.get("CONTRACTION_SIZES")
        if b.startswith("rate_"):
            return max(sizes),sum(m.get("CONTRACTION_REPLICATES"))
        n = int(b.rsplit("_n",1)[1])
        return n if n in sizes else None,m.get("CONTRACTION_VERDICT_REPLICATES")
    if a=="stratified_contraction":
        if "__rate_" in b:
            budgets = m.get("BUDGETS")
            return max(m.get("SIZES")),sum(budgets[m.get("POSITIVE")]) if budgets else None
        n = int(b.rsplit("_n",1)[1])
        return n if n in m.get("SIZES") else None,m.get("VERDICT_REPLICATES")
    if slug=="drtmle-foldwise-n1500":
        return m.get("PRIMARY_N"),m.name("BUDGETS","cells")
    if slug=="drtmle-foldwise":
        key = b.split("__")[-1]
        if a=="fold_locality":
            return m.get("LEAK_N"),m.name("BUDGETS","fold_locality")
        if prefix=="multi_arm_drtmle":
            return m.get("MULTI_ARM_N"),m.name("BUDGETS","multi_arm")
        return m.get("STRATIFIED_N" if key=="stratified" else "PAPER_N"),m.name("BUDGETS",key)
    if slug.startswith("riesz-"):
        return m.get("N") if a=="coverage_floor" else None,m.get("PROPERTY_REPLICATES")
    if slug in {"conditional-projection","projection-compositions","projection-evidence"}:
        if a in {"type_i_error","power"}:
            return (2000,2400) if a=="type_i_error" else (4000,1000)
        return 4000,m.get("BAND_R") if a=="simultaneous_coverage" else 1000
    if slug=="learned-rule-ep-declared":
        return m.get("CALIBRATION_N"),m.name("BUDGETED_R",b.split("__")[-1])
    if slug.startswith(("learned-rule-","learned-regimen-")) or slug=="fold-evaluated-strata":
        if prefix=="clustered_few":
            return m.get("FEW_CLUSTER_N"),m.get("FEW_CLUSTER_REPLICATES")
        n = m.get("CALIBRATION_N","DECLARED_N","PRIMARY_N")
        if a=="fold_locality":
            return n,m.get("LOCALITY_REPLICATES","FOLD_LOCALITY_REPLICATES")
        if a=="targeting_necessity":
            return n,m.get("NECESSITY_REPLICATES")
        return n,m.get("COVERAGE_REPLICATES" if a=="conservative_coverage" else "CALIBRATION_REPLICATES")
    if slug=="longitudinal-repeated-outcome":
        config = {"interval_calibration":"CALIBRATION","simultaneous_coverage":"CALIBRATION",
                  "targeting_necessity":"TARGETING","full_history_necessity":"FULL_HISTORY",
                  "outcome_history_necessity":"HISTORY_FREE","rule_necessity":"RULE",
                  "repeated_outcome_necessity":"ABSORBING","double_robustness":"DOUBLE_ROBUST"}[a]
        return m.get(config+"_N","N"),m.get(config+"_REPLICATES")
    if a=="simultaneous_coverage" and prefix=="curve_always":
        return m.get("CURVE_N"),m.get("CURVE_REPLICATES")
    if a in {"interval_calibration","simultaneous_coverage"}:
        return m.get("CALIBRATION_N"),m.get("CALIBRATION_REPLICATES","INTERVENTION_CALIBRATION_REPLICATES")
    if a in {"type_i_error","power"}:
        if a=="power" and m.get("POWER_N"):
            return m.get("POWER_N"),m.get("POWER_REPLICATES")
        return m.get("NULL_N","TEST_N"),m.get("NULL_REPLICATES")
    if a=="double_robustness" and slug=="canonical-drtmle":
        return 1500,m.get("DOUBLE_ROBUST_REPLICATES")
    if a=="double_robustness" and slug=="eliminated-competing-events":
        return 16000,m.get("ROBUSTNESS_REPLICATES")
    if slug.startswith("weighted-ltmle") and a=="targeting_necessity":
        return m.get("NECESSITY_N"),m.get("TARGETING_REPLICATES").get(slug,m.get("NECESSITY_REPLICATES"))
    selector = {"ordinary_targeting":"ORDINARY","corrected_mar_inference":"ROBUSTNESS",
                "correction_necessity":"CORRECTION","known_mechanism_accuracy":"ACCURACY",
                "bootstrap_coverage":"BOOTSTRAP","crossfit_overfitting":"OVERFIT",
                "treatment_score_necessity":"SCORE","mechanism_requirement":"MECHANISM",
                "projection_necessity":"PROJECTION","targeting_necessity":"TARGETING",
                "competing_risk_recursion_necessity":"RECURSION","survival_recursion_necessity":"RECURSION",
                "rule_necessity":"MUTATION","categorical_probability_necessity":"MUTATION"}
    if a in {"double_robustness","mar_robustness","cde_robustness"}:
        return m.get("DOUBLE_ROBUST_N","ROBUSTNESS_N"),m.get("DOUBLE_ROBUST_REPLICATES","ROBUSTNESS_REPLICATES")
    config = selector.get(a,"NECESSITY")
    return m.get(config+"_N","NECESSITY_N"),m.get(config+"_REPLICATES","NECESSITY_REPLICATES")


def learned(slug,b,m):
    p = b.split("__")[0]
    if slug.startswith("learned-regimen-"):
        return m.get("ESTIMAND")
    if slug=="fold-evaluated-strata" or slug=="learned-rule-strata":
        code = p.split("_")[-1]
        if code not in ("s0","s1","s2","all"):
            return None
        target = (m.name("TARGETS",p.split("_")[-2]) if slug=="fold-evaluated-strata"
                  else "ey_learned_rule[learned rule]")
        return (target if code=="all" else f"{target}[S={code[1:]}]") if target else None
    if slug=="learned-rule-contrast":
        tags = m.get("TAGS",otherwise={})
        vals = [v for k,v in tags.items() if p.endswith("_"+k)]
        return vals[0] if len(vals)==1 else None
    if slug=="learned-rule-contrast-comparators":
        return "ate_learned_rule[learned rule vs offer]" if p=="drop_w1_contrast_offer" else None
    if slug.startswith("learned-rule-optimal-") or p.startswith("optimal"):
        if p.startswith("contrast_"):
            return f"ate_optimal_rule[learned rule vs always {p[-1]}]"
        base = "ey_optimal_rule[learned rule]"
        if p.startswith("strata_s"):
            return f"{base}[W2={p[-1]}.0]"
        if p in ("intermediate_z0","intermediate_z1"):
            return f"{base}[Z={p[-1]}]"
        return base
    return "ey_learned_rule[learned rule]"


def arm_name(p):
    # Positive L1--4 property labels are separate even when public names coincide.
    term = p.split("_",1)[1]
    if term.startswith("ey_"):
        return "ey["+term[3:]+"]"
    match = re.fullmatch(r"(ate|rr|or)_(low|mid)",term)
    return f"{match[1]}[{match[2]} vs high]" if match else term


def endpoint(slug,a,b,m):
    p = b.split("__")[0]
    if a=="simultaneous_coverage":
        return "joint "+p
    if a in ("oracle_condition","representer_level","diagnostic_response","crossfit_overfitting",
             "correction_necessity","fold_locality","static_reduction","natural_course_identity"):
        return None  # witness only, retain its exact tested and required text
    if slug in ("conditional-projection","projection-compositions","projection-evidence"):
        if a in ("type_i_error","power"):
            return "heterogeneity test"
        if a=="bias":
            hit = re.fullmatch(r"(?:mtreat_dr_4k|cde_dr_4k_z([01]))_(intercept|W1)",p)
            if not hit or (slug=="projection-evidence") != bool(hit[1]):
                return None
            term = "(intercept)" if hit[2]=="intercept" else hit[2]
            if hit[1] and (int(hit[1]) not in m.get("LEVELS",otherwise=[]) or
                           term not in m.get("TERMS",otherwise=[])):
                return None
            return (f"z{hit[1]}:" if hit[1] else "")+f"cate_projection[{term}]"
    if a in ("stratified_contraction","double_robust_contraction") or slug=="drtmle-foldwise":
        if slug=="canonical-multi-arm-drtmle":
            return m.get("ESTIMAND")
        if p=="multi_arm_drtmle":
            return "ate[medium vs high]"
        return f"ate[V={p[1]}]" if re.match(r"v[012]_ate",p) else "ate"
    if slug.startswith(("learned-rule-","learned-regimen-")) or slug=="fold-evaluated-strata":
        return learned(slug,b,m)
    if slug=="composite-missing-drtmle":
        if a=="ordinary_targeting":
            return {"binary":"ate","three_arm":m.get("THREE_ARM_TARGET"),
                    "binary_msm":m.get("MSM_NAME"),"binary_regime":m.get("REGIME_NAME")}.get(p)
        if p.startswith("composite_three_arm_ate_"):
            return "ate["+p.split("_")[-1]+" vs high]"
        return "ate"
    if slug=="stacked-mar-arm-indexed-cvtmle":
        return arm_name(p)
    if slug in ("stacked-mar-natural-course-cvtmle","mar-natural-course-tmle"):
        return "ey_obs"
    if slug=="longitudinal-repeated-outcome":
        plan,t = p.rsplit("_t",1)
        plan = plan.replace("rule","treat then treat after an outcome")
        if "_vs_" in plan:
            return "ate_regimen["+plan.replace("_vs_"," vs ")+f" @ t={t}]"
        return f"ey_regimen[{plan} @ t={t}]"
    if slug in ("point-msm","longitudinal-msm"):
        return ("msm" if slug=="point-msm" else "msm_regimen")+f"[{p}]"
    if slug.startswith(("canonical-ltmle","canonical-categorical-ltmle","weighted-ltmle")):
        if a=="survival_recursion_necessity":
            return "risk_regimen[always @ t=2]"
        if a=="competing_risk_recursion_necessity":
            return "cif_regimen[always, "+p.split("_")[0]+" @ t=2]"
        if a=="categorical_probability_necessity":
            return None
        return m.name("WEIGHT_MEANS" if a=="weight_necessity" else "CONTRASTS",p)
    if slug=="survival-dr-tmle":
        return "risk_regimen[a1 @ t=5]" if a=="double_robustness" else "ate_regimen[a1 vs a0 @ t=5]"
    if slug=="separable-effects":
        if a=="double_robustness":
            return m.get("ROBUSTNESS_ESTIMAND")
        return {"in_sample_sde_relapse_t3":"ate_regimen[sep10 vs a0, relapse @ t=3]",
                "cross_fitted_sep01_death_t3":"cif_regimen[sep01, death @ t=3]"}.get(p)
    if slug=="eliminated-competing-events":
        return {"ltmle_always_t2":"ate_regimen[always vs never @ t=2]",
                "hazard_a1_t3":"ate_regimen[a1 vs a0 @ t=3]",
                "tv_rule_t2":"risk_regimen[continue_if_l2 @ t=2]",
                "hb_a1_t2":"risk_regimen[a1 @ t=2]"}.get(p)
    if slug=="known-node-mechanisms":
        return m.get("ESTIMAND")
    if slug=="known-treatment-mechanism" and a=="known_mechanism_accuracy":
        if "__multi_arm__" in b:
            return f"ey[{p[-1]}.0]" if p.startswith("ey") else f"ate[{p[4]}.0 vs 0.0]"
        return p if p in ("ate","att","atc") else ("ey_ipsi[odds x2]" if p=="ey_ipsi" else None)
    if slug in ("deterministic-regimes","stochastic-regimes","shift-policies","incremental-interventions","cde-tmle"):
        return m.get("SCORE_TARGET" if a=="treatment_score_necessity" else "TARGET")
    if slug in ("canonical-drtmle","drtmle-foldwise-n1500","weighted-tmle","learned-weighted-tmle",
                "mar-drtmle","mar-tmle","known-treatment-mechanism","known-treatment-mechanism-drtmle",
                "riesz-weak-overlap"):
        return "ate"
    return None


def check_plan(c, plan):
    flags = []
    if c["role"] != "positive":
        flags.append("not positive")
    if plan.get("identity") != [c["a"],c["b"]]:
        flags.append("identity")
    for key in ("n","R"):
        if plan.get(key) is None:
            if key=="n" and c["a"] in {"diagnostic_response","representer_level","oracle_condition"} and c["n"] is None:
                continue
            flags.append("missing "+key)
        elif plan[key] != c[key]:
            if key=="R" and c.get("failed") and c["R"] is not None and plan[key]==c["R"]+c["failed"]:
                flags.append("R plus failures")
            else:
                flags.append("different "+key)
    if c["a"]=="root_n_rate":
        item = plan.get("design",{})
        if not item.get("unique"):
            flags.append("ladder")
        if item.get("failures") != (c.get("failed") or 0):
            flags.append("ladder failures")
    return flags


WITNESSES = {"oracle_condition","diagnostic_response","representer_level","crossfit_overfitting",
             "correction_necessity","fold_locality","static_reduction","natural_course_identity",
             "categorical_probability_necessity"}


def resolve(slug,c,modules,rows):
    a,b = c["a"],c["b"]
    m = Metadata(modules)
    design = {}
    kind = "quantity"
    if a=="root_n_rate":
        design = ladder(slug,c,rows)
        n,R = design["n"],design["R"]
        target = (design["label"] or "single ladder")+" / "+design["statistic"]
        if slug=="canonical-multi-arm-drtmle":
            design["estimand"] = m.get("ESTIMAND")
            target = design["estimand"]+" / "+design["statistic"]
        kind = "derived slope"
    elif slug.startswith("ctmle-oat-per-arm-parametric"):
        n,R,target,design = ctmle(slug,a,b,m)
    elif slug=="full-refit-bootstrap-and-derived-contrasts":
        n,R,target,design = bootstrap(b,m)
    else:
        n,R = budget(slug,a,b,m)
        target = endpoint(slug,a,b,m)
    if a in WITNESSES:
        kind = "witness"
    elif a in ("stratified_contraction","double_robust_contraction") and "rate_" in b:
        kind = "contraction slope"
    elif a=="simultaneous_coverage":
        kind = "joint"
    elif a in ("power","type_i_error"):
        kind = "test"
    if a=="ordinary_targeting":
        design["engine"] = "TMLE (guard empty)"
    if slug=="composite-missing-drtmle" and a=="corrected_mar_inference":
        design["engine"] = "DR-TMLE"
    if slug=="learned-rule-contrast":
        design["report"] = next((tag for tag in ("fold_evaluated","stacked") if "_"+tag+"_" in b),None)
    if slug in ("cde-tmle","learned-rule-intermediate","learned-rule-optimal-compositions","projection-evidence"):
        level = re.search(r"(?:^|_)z([01])(?:_|$)",b)
        if level:
            design["level"] = int(level[1])
            if slug=="learned-rule-optimal-compositions" and target:
                design["result_key"] = target.split("[Z=")[0]
    if a=="stratified_contraction" and "__rate_" in b:
        design["slope_read"] = b.split("__")[0] in m.get("READ_LABELS")
    # Keep the actual arm even where the display name is repeated across laws or levels.
    plan = dict(identity=[a,b],n=n,R=R,target=target,kind=kind,design=design,source=m.used)
    flags = check_plan(c,plan)
    if not target and kind!="witness":
        flags.append("missing target")
    return plan,flags


def controls(records,prior):
    idx = {(r["slug"],r["cell"]):r for r in records}
    def pick(s,b):
        return idx.get((s,b),{}).get("plan",{})
    def design(s,b):
        return pick(s,b).get("design",{})
    def target(s,b):
        return pick(s,b).get("target")
    x = dict(a="interval_calibration",b="static__correctly_specified",role="positive",n=2000,R=2400,failed=0)
    p = dict(identity=[x["a"],x["b"]],n=2000,R=2400)
    r = dict(a="root_n_rate",b="arm__empirical_sd",sizes="500;2,000;8,000")
    rows = {str(n):dict(a="root_n_and_efficiency",b=f"arm__n_{n}",n=n,R=400,failed=0,
                        role="control" if n==500 else "positive") for n in (500,2000,8000)}
    mutant = rows | {"new":rows["500"] | {"b":"arm_alt__n_500"}}
    cold = ladder("synthetic",r,mutant)
    boot = "full-refit-bootstrap-and-derived-contrasts"
    ct = "ctmle-oat-per-arm-parametric"
    cm = "composite-missing-drtmle"
    c1 = design(boot,"boot_ate_clustered__correctly_specified")
    c2 = design(boot,"boot_ate_crossfit__correctly_specified")
    c3 = design(boot,"boot_ate_point_tmle__correctly_specified")
    dr = "canonical-drtmle"
    def mutate(s,b,*,study=None,cell=None):
        # Change the selector before resolving it. Keep the source arm's family and counts.
        try:
            r0 = idx[s,b]
            c = dict(a=r0["family"],b=cell or b,n=r0["n"],R=r0["R"],role=r0["role"],failed=r0["failed"])
            slug = study or s
            return resolve(slug,c,sources_for(slug,prior[slug]),{})
        except (ValueError,KeyError,TypeError,IndexError,AttributeError):
            return {},["mutation exception"]
    def switch_study():
        for b in ("rate_outcome_correct","rate_treatment_correct"):
            plan,flags = mutate(dr,b,study="canonical-multi-arm-drtmle")
            if (flags!=["different n","different R"] or target(dr,b)!="ate" or
                    plan.get("target")!="ate[medium vs high]" or (plan.get("n"),plan.get("R"))!=(8000,146600)):
                return False
        return True
    def switch_level():
        b = "cde_dr_4k_z0_W1"
        plan,flags = mutate("projection-evidence",b,cell="cde_dr_4k_z1_W1")
        return (not flags and target("projection-evidence",b)=="z0:cate_projection[W1]" and
                plan.get("target")=="z1:cate_projection[W1]" and plan["design"].get("level")==1)
    def switch_fit():
        b = "binary_active__oracle_design"
        plan,flags = mutate(ct,b,cell="binary_active__estimated")
        return (not flags and design(ct,b).get("fit")=="oracle" and
                plan.get("design",{}).get("fit")=="estimated" and
                design(ct,b).get("group")==plan["design"].get("group")=="generated_design")
    def arm(g):
        return design(ct,"kappa_"+g+"__ate__corrected")
    def generated():
        for label,fit in (("oracle_design","oracle"),("estimated","estimated")):
            for suffix in ("","-crossfit"):
                if design(ct+suffix,"binary_active__"+label).get("fit") != fit:
                    return False
            for i in (1,2):
                b = f"three_arm_active__{label}__ate_{i}_vs_0"
                if (design(ct+"-extensions",b).get("fit") != fit or
                        target(ct+"-extensions",b) != f"ate[{i} vs 0]"):
                    return False
        return True
    def joint_members():
        ext = ct+"-extensions"
        for group,contrast,fit in [("three_arm","ate[0 vs 1]","band"),
                                   ("three_arm_crossfit","ate[1 vs 0]","main"),
                                   ("binary_population","ey_obs","main")]:
            d = design(ext,group+"__simultaneous_band")
            if d.get("fit")!=fit or contrast not in d.get("members",()):
                return False
        return True
    def projection_levels():
        for label,term in (("intercept","(intercept)"),("W1","W1")):
            base = f"cate_projection[{term}]"
            if target("projection-compositions","mtreat_dr_4k_"+label) != base:
                return False
            for z in (0,1):
                cell = f"cde_dr_4k_z{z}_{label}"
                if target("projection-evidence",cell) != f"z{z}:{base}":
                    return False
        return True
    def wrong_literal():
        try:
            literal(ast.parse("x = untrusted()").body[0].value,{})
        except ValueError:
            return True
        return False
    return {
        "static_only":wrong_literal(),
        "correct_size":not check_plan(x,p),
        "wrong_size":check_plan(x|{"n":2001},p)==["different n"],
        "wrong_budget":check_plan(x|{"R":2401},p)==["different R"],
        "lost_draw":check_plan(x|{"R":2399,"failed":1},p)==["R plus failures"],
        "wrong_role":check_plan(x|{"role":"control"},p)==["not positive"],
        "wrong_arm":check_plan(x|{"b":"dynamic__correctly_specified"},p)==["identity"],
        "mutate_study":switch_study(),
        "mutate_level":switch_level(),
        "mutate_fit":switch_fit(),
        "ladder_discriminator":cold["unique"] and cold["R"]==1200 and set(cold["rungs"])==set(rows),
        "ladder_duplicate":not ladder("synthetic",r,rows|{"other":rows["500"]})["unique"],
        "ladder_incomplete":not ladder("synthetic",r,{k:v for k,v in rows.items() if k!="500"})["unique"],
        "competing":target("canonical-ltmle-competing","death_static_t2__correctly_specified")==
                    "ate_regimen[always vs never, death @ t=2]",
        "guard":design(cm,"three_arm").get("engine")=="TMLE (guard empty)" and
                design(cm,"composite_three_arm_ate_mid__both_correct").get("engine")=="DR-TMLE",
        "bootstrap_law":c1.get("law")=="clustered" and c2.get("law")=="end_of_study" and c3.get("law")=="point",
        "bootstrap_folds":c1.get("folds")==1 and c2.get("folds")==5 and c2.get("bootstrap")==200,
        "recipe":arm("linear").get("fit")=="linear" and arm("cubic").get("fit")=="cubic" and
                 arm("linear").get("group")==arm("cubic").get("group")=="kappa_law",
        "generated_design":generated(),
        "joint_members":joint_members(),
        "projection_levels":projection_levels(),
        "optimal_levels":all(target("learned-rule-optimal-compositions",f"intermediate_z{z}__declared")==
                             f"ey_optimal_rule[learned rule][Z={z}]" and
                             design("learned-rule-intermediate",f"drop_w1_z{z}__targeted").get("level")==z
                             for z in (0,1)),
        "multi_arm":all(target("canonical-multi-arm-drtmle",f"rate_{arm_name}_correct")==
                        "ate[medium vs high]" and target(dr,f"rate_{arm_name}_correct")=="ate"
                        for arm_name in ("outcome","treatment")) and
                    all(design("canonical-multi-arm-drtmle",b).get("estimand")=="ate[medium vs high]"
                        for b in ("empirical_sd","reported_se")),
        "stratified_read":all(design("stratified-drtmle-foldwise",p+"__rate_treatment_correct").get("slope_read")
                              is (p in ("marginal_ate","v1_ate")) for p in ("marginal_ate","v0_ate","v1_ate","v2_ate")),
        "budget_split":pick(dr,"treatment_correct_n1500").get("R")==800 and
                       pick(dr,"rate_treatment_correct").get("R")==5600,
        "stratum":target("fold-evaluated-strata","unweighted_ate_s1__declared")=="ate[S=1]",
        "reference":target(ct+"-extensions","three_arm__ate_0_vs_1__corrected")=="ate[0 vs 1]",
        "joint":pick("canonical-ltmle","regimens__simultaneous_band").get("kind")=="joint",
        "negative_verdicts":sum(rec["passed"]=="false" and bool(rec["rows"]) for rec in records)==10 and
                            sum(rec["passed"]=="false" and not rec["rows"] for rec in records)==1,
    }


def main():
    prior = {s["slug"]:s for s in load("D-scope/studies.jsonl")}
    rows,modules = [],[]
    for entry in load("D-supplement/issues.jsonl"):
        slug = entry["slug"]
        candidates = {k:v for k,v in entry["records"].items() if v.get("match")=="no independent map"}
        if not candidates:
            continue
        meta = prior[slug]
        data = subjects(meta)
        names = sources_for(slug,meta)
        modules.append(dict(slug=slug, implementation=meta["implementation"], directory=meta["folder"],
                            modules=list(catalog(names))))
        counter = Counter((v["a"],v["b"]) for v in data.values())
        for loc,old in candidates.items():
            c = data[loc]
            assert old["source"]=="check" and prior[slug]["records"][loc]["status"]=="check",loc
            for field in ("a","b","role","R","n","failed","passed","family_pass"):
                assert old[field]==c[field],(loc,field,old[field],c[field])
            assert counter[c["a"],c["b"]]==old["observed"]==1,loc
            try:
                plan,flags = resolve(slug,c,names,data)
            except (ValueError,KeyError,TypeError,IndexError,AttributeError) as exc:
                plan = dict(kind="exception", error=type(exc).__name__,message=str(exc)[:200])
                flags = ["adapter exception"]
            rows.append(dict(slug=slug,loc=loc,family=c["a"],cell=c["b"],role=c["role"],
                             rows=old["linked"],registered=old["registered"],description=old["description"],
                             passed=c["passed"],family_pass=c["family_pass"],n=c["n"],R=c["R"],failed=c["failed"],
                             original=old["issues"],plan=plan,flags=flags))
    assert len(rows)==len({r["loc"] for r in rows})==1144
    assert sum(bool(r["rows"]) for r in rows)==480
    assert sum(r["family"]=="root_n_rate" for r in rows)==251
    tests = controls(rows,prior)
    summary = dict(controls=tests,studies=len(modules))
    for side in ("linked","other"):
        selected = [r for r in rows if bool(r["rows"])==(side=="linked")]
        summary[side] = dict(total=len(selected), kinds=Counter(r["plan"]["kind"] for r in selected),
                             flags=Counter(f for r in selected for f in r["flags"]),
                             graded=Counter(r["passed"] for r in selected),
                             flagged={r["loc"]:r["flags"] for r in selected if r["flags"]},
                             red=[r["loc"] for r in selected if r["passed"]=="false"])
    md = ["# Residual property evidence", "", "Read [the brief](../../briefs/D-scope-residual.md). "
          "No support row is cleared. An empty links column means this location was unlinked in D-scope.",
          "", "| Prior links | Study and location | Family and cell | Reader | Declared n / R | Recorded n / R | Cell / family | Review |",
          "|---|---|---|---|---|---|---|---|"]
    for r in sorted(rows,key=lambda v:(not v["rows"],v["rows"],v["slug"],v["loc"])):
        d = r["plan"]
        values = [", ".join(r["rows"]),r["slug"]+" "+r["loc"],r["family"]+"/"+r["cell"],
                  d["kind"]+" "+str(d.get("target") or ""),f'{d.get("n")} / {d.get("R")}',
                  f'{r["n"]} / {r["R"]}',str(r["passed"])+" / "+str(r["family_pass"]),
                  ", ".join(r["flags"]) or "see scope"]
        md.append("| "+" | ".join(value.replace("|","&#124;").replace("\n"," ") for value in values)+" |")
    files = {"checks.json":json.dumps(summary,sort_keys=True,indent=2)+"\n","rows.md":"\n".join(md)+"\n",
             "sources.jsonl":"".join(jsonline(v)+"\n" for v in modules),
             "records.jsonl":"".join(jsonline(v)+"\n" for v in rows)}
    print(jsonline(summary),flush=True)
    out.mkdir()
    for name,body in files.items():
        (out/name).write_text(body,encoding="utf8",newline="\n")
    print("Bytes", {k:len(v.encode()) for k,v in files.items()})
    if not all(tests.values()) or any(summary[k]["flagged"] for k in ("linked","other")):
        print("Review all discrepancies. Preserve these tables, including inconclusive readings.")


if __name__=="__main__":
    main()
