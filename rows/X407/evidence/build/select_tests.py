"""Search symbols and routes, then apply the large-list rule."""
from pathlib import Path
import re
import sys
import cleverly
from tests.tiers import tier_of

assert Path(cleverly.__file__).resolve().parents[2] == Path.cwd()
here = Path(__file__).resolve().parent
symbols = r"\b(?:_resolve_tilts|_preflight_policies|_preflight|_tilt_methods|_tuned_tilt_refusal|_with_fold_tilts|_SequentialEstimator|Plan|LTMLE|IdentifiedEffect|node_factors|point_mass_nodes|fold_plans|with_tilts|tilt_nodes)\b"
routes = r"\b(?:RegimeMean|RegimeContrast|LongitudinalTreatment|DynamicRegimen|SurvivalCTMLE|SurvivalDRTMLE|RieszLTMLE|SequentialIPW|SequentialGComputation|SDR|IPSI|Incremental|FittedPolicy|DoseQuantile|SupportBoundary|CausalStudy|LongitudinalData|ltmle|resolve_tuned_plans|longitudinal_truncation_curve)\b"
direct = r"\b(?:_resolve_tilts|_preflight_policies|_tilt_methods|_tuned_tilt_refusal|_with_fold_tilts|node_factors|point_mass_nodes|fold_plans|with_tilts|tilt_nodes|_check_tuned_declarations|resolve_tuned_plans|LTMLE_TILT_REFUSAL)\b"
nearest = r"bootstrap_fast_path|fitted_policy|jackknife_fitted|mtp_tuned|tuned_caps|ipsi_e2e|replicate_weights_longitudinal|ltmle_bootstrap|longitudinal_(?:truncation|masks|policy|tilt|regimen|known|incremental|fold|mixed_node)|planned_fits_(?:parity|longitudinal)|refusal_codes|influence_gateaux_longitudinal_policy|known_mechanism|cluster_jackknife|longitudinal_mtp|ltmle_e2e"
selected, found = [], []
for path in sorted(Path("tests").rglob("test_*.py")):
    if path.name=="test_method_evidence.py":
        continue
    text = path.read_text(encoding="utf8")
    hits = set(re.findall(symbols+"|"+routes,text))
    reasons = []
    if "memory" in path.stem and not re.search("point_memory|ctmle_search_memory",path.stem):
        reasons.append("memory")
    if re.search(r"reviewed function|function.*reviewed|reviewed.*(?:call|read)",text,re.I):
        reasons.append("review")
    if hits:
        if re.search(direct,text):
            reasons.append("direct")
        if re.search(nearest,path.stem):
            reasons.append("area")
        if re.search("Incremental|DoseQuantile|SupportBoundary|FittedPolicy",text) and re.search("LTMLE|RegimeMean|LongitudinalTreatment|DynamicRegimen",text):
            reasons.append("combination")
    if not (hits or reasons):
        continue
    tier = tier_of(path)
    found.append(" ".join([path.as_posix(),tier,",".join(reasons) or "-",",".join(sorted(hits))]))
    if reasons and tier!="static":
        selected.append(path.as_posix())
for name, rows in (("search",found),("selected",selected)):
    (here/(name+".txt")).write_text("\n".join(rows)+"\n",encoding="utf8",newline="\n")
    print(name,len(rows))
assert len(found)>150

