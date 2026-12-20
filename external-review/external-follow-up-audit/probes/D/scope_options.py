"""Crosswalk the audited constructor defaults to the actual key and secondary gates."""
from collections import defaultdict
from dataclasses import replace
from cleverly._support import option_covered
from cleverly._support_rows import STUDIED_POLICY_MAPS, STUDIED_G_BOUNDS

POINT = dict(tmle="TMLE",collaborative_tmle="CTMLE",drtmle="DRTMLE",
             adaptive_iptw="AdaptiveIPTW",riesz_tmle="RieszTMLE")
LONG = dict(tmle="LTMLE",collaborative_tmle="SurvivalCTMLE",drtmle="SurvivalDRTMLE",
            ipsi="IPSI",sdr="SDR",blip_tmle="BlipProjection",snmm="StructuralNestedMean",
            ipw="_Baseline",gcomp="_Baseline",parametric_gformula="ParametricGFormula",
            riesz_tmle="RieszTMLE")
LIMITS = dict(cluster_count="min", units="min", repeats="odd-min", tilt_ratio="max",
              rr_delta="within", cluster_size="max-pair")
COMMON = set("""survival_model targeting competing_learner density_bins ratio q_bounds
                simultaneous isotonic node_bounds ratio_trim msm stopping step_bound iterate
                repeats n_bootstrap bootstrap_resampling bootstrap_interval""".split())
RESTRICTED = {
    "CTMLE":set("learned_rule cv_evaluation conditional_form keep_learners".split()),
    "DRTMLE":{"conditional_form"},
    "AdaptiveIPTW":set("""learned_rule policies incremental msm intermediate_learner
        max_memory_bytes fluctuation q_bounds alpha target_weights step_size targeting
        outcome_by_arm conditional_form iterate stopping step_bound step_search ratio density_bins
        reduced_outcome_learner outcome_learner targeting_scheme cv_evaluation n_bootstrap
        bootstrap_resampling""".split()),
    "SurvivalCTMLE": COMMON | set("""strategy patience candidates ordering preorder lambdas
        treatment_candidates oat_design selection_inner_folds selection_estimand loss n_multiplier
        multiplier_kind band_scale band_reference treatment_learner censoring_learner pseudo_learner""".split()),
    "SurvivalDRTMLE": COMMON | set("step_search step_size tol guard randomized".split())}


def outside(name, value):
    if name == "cluster_size":
        return tuple(float(v)+1 for v in value)
    if name == "rr_delta":
        return value[0],float(value[1])+1
    if name == "tilt_ratio":
        return float(value)+1
    if name in ("cluster_count","units","repeats"):
        return int(value)-1
    return "__absent_setting__"


def mutate(row):
    """Check the key comparator separately from reachability of a public request."""
    key = row.key
    stayed = []
    if not key.is_covered_by(key):
        stayed.append("baseline")
    for name,value in key.options:
        new = outside(name,value)
        pairs = tuple((k,new if k == name else v) for k,v in key.options)
        if option_covered(name,new,value) or replace(key,options=pairs).is_covered_by(key):
            stayed.append(name)
    for axis in ("engine","outcome","treatment","missing","splitting"):
        if replace(key, **{axis:("__absent_axis__",)}).is_covered_by(key):
            stayed.append(axis)
    if replace(key,family=key.family | {"__absent_family__"}).is_covered_by(key):
        stayed.append("family")
    return stayed


def classify(name, ctor, key, op, row):
    if name in RESTRICTED.get(ctor,set()):
        return "constructor restrictions"
    if name in ("run_id","n_jobs","threads_per_fit","max_memory_bytes","keep_learners"):
        return "execution"
    if name in ("patience","evaluation","ratio_trim","node_bounds","step_bound","step_search",
                "markov_order","step_size","max_iter","tol","iterate") and name not in LIMITS:
        if name in ("patience","evaluation","ratio_trim","node_bounds") and name in op:
            return "presence"
        if name in ("step_bound","step_search","iterate") and "stopping" in op:
            return "relative score" if op["stopping"]=="relative" else "stop mode"
        if name in ("max_iter","tol","step_size"):
            return "numeric convergence"
    if name in op:
        return LIMITS.get(name,"key")
    if name in ("cross_fit","cv_evaluation","targeting_scheme","split_plan","repeats"):
        return "split class"
    if name == "n_folds":
        return ("key" if "outer_folds" in op else
                "split class" if "in_sample" in key["splitting"] else "no count key")
    if name in ("family","q_bounds"):
        return "outcome class"
    if name in ("estimands","regimens","interventions","msm","policies","learned_rule",
                "incremental","effect_modification","strategy","oat_design"):
        return "family or engine"
    if name.endswith("_learner") or name == "learner_folds":
        return "learner review"
    if name in ("g_bounds","nuisance_bound","cluster_variance","replicate_variance","variance"):
        return "secondary gate review"
    if name in ("n_bootstrap","bootstrap_resampling","bootstrap_interval"):
        return "bootstrap kind" if any(t.startswith("bootstrap") for t in row["kinds"]) else "no bootstrap kind"
    if name in ("simultaneous","n_multiplier","multiplier_kind","band_scale","band_reference"):
        return "band profile" if "band" in row["kinds"] else "no multiplier kind"
    return "unresolved"


def profile(row, actual, defaults):
    key = row["key"]
    op = dict(key["options"])
    ctor = (POINT if key["kind"]=="point" else LONG).get(key["engine"][0],"unknown")
    classes = [ctor]
    # These three estimator constructors forward extra keyword options to TMLE.
    if ctor in ("CTMLE","DRTMLE","AdaptiveIPTW"):
        classes.append("TMLE")
    if ctor == "ParametricGFormula":
        classes.append("_Baseline")
    if ctor == "RieszTMLE":
        classes += ["RieszTMLEMethod","ModelSpec","Targeting","CrossFitting","Inference","Runtime"]
    by_gate = defaultdict(list)
    for name in sorted(set().union(*(defaults[c] for c in classes))):
        by_gate[classify(name,ctor,key,op,row)].append(name)
    extra = {}
    if row["id"] in STUDIED_POLICY_MAPS:
        extra["maps"] = sorted(STUDIED_POLICY_MAPS[row["id"]])
    if row["id"] in STUDIED_G_BOUNDS:
        extra["studied_g_bounds"] = STUDIED_G_BOUNDS[row["id"]]
    if "band" in row["kinds"]:
        extra["band"] = row["band_options"]
        extra["draws"] = row["band_option_draws"]
    return dict(id=row["id"],constructors=classes,gate=by_gate,options=op,**extra,
                mutation_misses=mutate(actual))
