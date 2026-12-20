"""Resolution rules for shared anchors. No estimator is constructed here."""
import re

from tests.studies.learned_rule_contrast_comparators import ROW_TAGS
from tests.studies._learned_rule_contrast_comparators_law import TAGS
from tests.studies.canonical_full_refit_bootstrap import CELLS

FEW = {"T11.in_sample":"tmle_in_sample", "T11.stacked":"tmle_crossfit",
       "T11.fold_evaluated":"tmle_cv_evaluation", "D05":"drtmle_crossfit",
       "G06":"ltmle_in_sample"}
ARMS = {"P1":"ey0 ey1 ate", "P2":"rr or", "P3":"att atc", "P4":"ey_obs par paf"}
FAMILIES = {item:f for f,terms in ARMS.items() for item in terms.split()} | {"ey":"P1"}
PRIMARY = {"T53.in_sample.binary":"LB", "T54.in_sample":"LDA",
           "T59.linearized_in_sample_brr":"a31_linearized_brr",
           "G67.linearized_in_sample_brr":"l31_linearized_brr",
           "T12":"unequal_informative_j40", "G38.in_sample":"repeated_folds_1",
           "G38.cross_fitted":"repeated_folds_5"}
BOOT = {x["label"]:x for x in CELLS}


def special(row, slug, a, b, summary):
    """Explicit fit overrides. None leaves the general case and citation rules in charge."""
    rid = row["id"]
    key = row["key"]
    op = dict(key["options"])
    if rid == "T03.binary" and slug == "fold-targeted-cvtmle":
        return "other:targeting"
    if rid == "G30.survival" and slug == "point-survival-curve":
        return "other:targeting"
    if slug in ("point-treatment-survival","point-treatment-survival-crossfit") and not summary:
        if b.split("__")[0] in row["cells"] and a != "simultaneous_coverage":
            return "fit"
    if rid.startswith(("T59.", "G67.")):
        if summary:
            return "fit" if a == PRIMARY.get(rid) else "other:design"
        tag = op["replicate_variance"]+"_"+op["replicate_type"].lower()
        return ("fit" if b.endswith("__"+tag) and a+"/"+b in row["cells"]
                else "other:design")
    if slug == "clustered-few-cluster-tmle" and rid in FEW:
        if summary:
            return "fit" if rid == "G06" else "other:engine"
        return "fit" if b.startswith(FEW[rid]+"__") else "other:engine/split"
    if slug == "clustered-unequal-cvtmle":
        if rid == "D04":
            return "fit" if not summary and b.endswith("_drtmle") else "other:engine"
        if not summary:
            routes = {"T10.unweighted":["cluster_robust","individual_average"],
                      "T10.cluster_average":["cluster_average_weights"],
                      "T10.fold_evaluated":["cluster_robust_fold_evaluated_cluster_covariate"]}
            if rid in routes:
                return "fit" if b in routes[rid] else "other:engine/target"
    if slug == "canonical-stratified-tmle" and rid in ("T13","T14"):
        if summary:
            return "fit" if rid == "T13" else "other:split"
        if a in ("interval_calibration","simultaneous_coverage","double_robustness"):
            return "fit" if ("crossfit" in b) == (rid == "T14") else "other:split"
    if rid.startswith("G38."):
        if summary:
            return "fit" if a == PRIMARY.get(rid) else "other:split/outcome"
        if a == "interval_calibration":
            mode = rid.split(".")[1].replace("cross_fitted","crossfit")
            return "fit" if b.split("__")[-1] in (mode,mode+"_boosted") else "other:split/outcome"
        if a == "simultaneous_coverage" and rid != "G38.in_sample":
            return "other:split/outcome"
    if rid.startswith("G45.") and not summary and a == "interval_calibration":
        return "fit" if b.startswith(rid[4:]+"_") else "other:survival_model"
    if rid.startswith("D10."):
        tmle = key["engine"][0] == "tmle"
        three = key["treatment"] == ["arms3"]
        if summary and tmle:
            return "other:engine"
        if not summary and a == "ordinary_targeting":
            return "fit" if tmle and b == ("three_arm" if three else "binary") else "other:engine/target"
        if not summary and a == "corrected_mar_inference":
            group = "observational" if rid == "D10.outcome" else "three_arm" if three else "binary"
            return "fit" if not tmle and b.startswith("composite_"+group+"_") else "other:engine/target"
    if rid.startswith(("T53.","T54.")):
        if summary:
            return "fit" if a == PRIMARY.get(rid) else "other:split/outcome"
        if a == "interval_calibration":
            return "fit" if b.split("__")[0] == rid[4:].replace(".","_") else "other:split/outcome"
        if a == "double_robustness":
            return "fit" if rid in PRIMARY else "other:split/outcome"
    if rid.startswith("C05.") and not summary and a in ("interval_calibration","simultaneous_coverage"):
        tag = {"binary_stacked":"binary_active","three_arm_stacked":"three_arm_active",
               "weighted_stacked":"binary_weighted","repeated":"binary_repeats"}.get(rid[4:])
        return "fit" if tag and b.startswith(tag+"__") else "other:split/design"
    if rid.startswith(("T44.","T58.")):
        split = key["splitting"][0]
        if summary:
            if split != "fold_evaluated":
                return "other:split"
            if rid.startswith("T44."):
                return "fit"
            group = rid.split(".")[1]
            if b.startswith("natural course alone: "):
                return "fit" if group == "natural_course" else "other:comparator"
            if b not in [TAGS[t][1] for t in ROW_TAGS[group] if not t.startswith("alone_")]:
                return "other:comparator"
            return "fit" if group == "combined" else "transfer"
        if a in ("interval_calibration","conservative_coverage"):
            marker = "_"+split+"_"
            if marker not in b:
                return "other:split"
            if rid.startswith("T44."):
                return "fit"
            tag = b.split(marker,1)[1].split("__")[0]
            group = rid.split(".")[1]
            if tag not in ROW_TAGS[group]:
                return "other:comparator"
            return "fit" if TAGS[tag][0] == group else "transfer"
    if summary and rid in PRIMARY and PRIMARY[rid] == a:
        return "fit"
    if slug == "full-refit-bootstrap-and-derived-contrasts" and not summary:
        label = b.split("__")[0]
        if label in BOOT and (label in row["cells"] or BOOT[label]["group"] in row["cells"]):
            return "fit"
    return None


def relation(row, slug, a, b, summary, anchors, citations):
    """Separate citation-only records from actual anchors and cross-fit transfers."""
    decision = special(row,slug,a,b,summary)
    if decision is not None:
        return decision
    if row["id"].startswith("AI.") and not anchors:
        return "citation" if citations else None
    if summary and row["key"]["kind"] == "point":
        family = FAMILIES.get(b.partition("[")[0])
        if family and family not in row["key"]["family"]:
            return "other:family"
    if any(mode != "stem" for mode in anchors):
        return "case"
    if anchors:
        return "stem"
    if "exact" in citations:
        return "citation"
    if citations:
        return "citation-stem"
    return None


def reading(cell, row):
    a,b = cell["a"],cell["b"]
    if a == "simultaneous_coverage":
        return "bootstrap-band" if row["id"] == "G46.tmle.categorical_k5" else "joint"
    if cell["role"] == "point_only" or not set(row["kinds"]) & {
            "wald","wald_t","wald_policy","bootstrap","bootstrap_bca"}:
        return "point"
    if cell["role"] == "primary":
        return "BCa" if b.endswith("__bca") else "primary"
    if cell["slug"] == "full-refit-bootstrap-and-derived-contrasts":
        info = BOOT.get(b.split("__")[0])
        if info and info["bootstrap"]:
            return "bootstrap"
    if "bca" in b or "percentile" in b:
        return "bootstrap"
    if a == "interval_calibration":
        return "calibration"
    if a in ("few_cluster_reference","replicate_variance","clustered_inference",
             "conservative_coverage","policy_calibration","policy_variance","coverage_floor"):
        return a
    return "other-property"


def target_name(target):
    name = target.partition("[")[0]
    return re.sub(r"^log_(rr|or)$",r"\1",name)
