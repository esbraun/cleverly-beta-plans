"""Map the public surface and every source module of cleverly-tmle to an audit row.

Usage: python symbol_map.py --tmle <cleverly-tmle checkout> > symbol-map.md

Symbols: the autosummary lists of docs/api/*.md, the ``__all__`` of the package and of every
public subpackage, the ``refute()`` test names, and (by ``ast``) the public methods of every
result, facade and study class. Modules: every ``src/cleverly/**/*.py``. Each entry goes to the
first matching rule; a method falls back to the row of the module that defines its class. The
script exits non-zero when any symbol or module is unassigned, so a roster revision cannot
silently drop part of the library.
"""

from __future__ import annotations

import argparse
import ast
import re
import subprocess
import sys
from pathlib import Path

# (row, regex over a dotted symbol name) -- first match wins; order matters.
SYMBOL_RULES: list[tuple[str, str]] = [
    # facade and class methods with an owner other than their module's row
    ("X172", r"^DiagnosticsFacade\.(refute|planned_refits)$"),
    ("X177", r"^DiagnosticsFacade\.truncation_curve$"),
    ("X179", r"^DiagnosticsFacade\.learners$"),
    ("X175", r"^SensitivityFacade\.(omitted_confounding|robustness_value|elements|benchmark|contour|simulated_confounding)$"),
    ("X176", r"^SensitivityFacade\.(evalue|marginal_bounds|missingness|tipping_gamma)$"),
    ("X177", r"^SensitivityFacade\."),
    ("X160", r"^CausalStudy\.(assess_score|targeting_curve)$|^IdentifiedEffect\.(assess_score|targeting_curve)$"),
    ("X159", r"^\w*Result\.(heterogeneity_test|effect_curve)$"),
    ("X178", r"^\w*Result\.(assess|validate|diagnostics|score_verdict)$"),
    ("X181", r"^\w*Result\.plot$"),
    ("X168", r"^LongitudinalResult\.(curve|rmst|rmtl|incidence_total|initial_hazards|isotonic_moves)$|^cleverly\.longitudinal\.DriftRecord$"),
    ("X165", r"^LongitudinalResult\.learned_regimen$"),
    ("X164", r"^cleverly\.longitudinal\.(Repeated|LongitudinalRepeat)$"),
    ("X153", r"^TMLEResult\.ctmle_selection$"),
    ("X178", r"^StudyResult\.|^cleverly\.validation\.(CoverageStudy|StudyResult)$"),
    ("X148", r"^(CausalResult|TMLEResult)\."),
    # packages
    ("X167", r"^cleverly\.learners\.torch\."),
    ("X156", r"^cleverly\.learners\.(ConditionalDensity|DensityDiagnostics)$"),
    ("X159", r"^cleverly\.bases\."),
    ("X146", r"^cleverly\.learners\.|^cleverly\.(SuperLearner|ModelSpec|CrossFitting|SplitPlan|InSampleLearnerWarning|TuningEdgeWarning)$|^cleverly\.utils\.(parallel|memory|threads|map_parallel)"),
    ("X149", r"^cleverly\.inference\.|^cleverly\.(Inference|SparseInfluenceWarning|UngroupedResamplingWarning)$"),
    ("X183", r"^cleverly\.datasets\."),
    ("X180", r"^cleverly\.plotting\.(forest|curve|sensitivity|confounding|zipper|notes|style)$"),
    ("X181", r"^cleverly\.plotting\."),
    ("X173", r"^refute:(dummy_outcome|simulated_outcome|plasmode|reassignment)$"),
    ("X174", r"^refute:future_treatment$"),
    ("X172", r"^refute:"),
    ("X173", r"^cleverly\.validation\.(Gaussian(Independent|Adjustment)Outcome|BernoulliAdjustmentOutcome|BoundedAdjustmentOutcome|LogisticHazardOutcome|MultinomialHazardOutcome|BandReading|EquivalenceBands|ReassignmentLaw|FrozenReassignment|PropensitySelection)$"),
    ("X172", r"^cleverly\.validation\.(GaussianNoise|RelativeGaussianNoise|BootstrapMeasurementError|EmpiricalInclusionRule|EmpiricalRefitRecord|RefutationTest|RefutationResult|PlannedRefits|PlannedRefitTest|RefutationCheckpoint|RefutationProgress|refute|planned_refits)$"),
    ("X179", r"^cleverly\.validation\.(LearnerAssessment|LearnerCheck|inverse_weight_calibration|InverseWeight\w*|WeightGroup|learner\w*|\w*[Dd]ensity\w*)$|^cleverly\.survival\.(CensoredPIT|RiskCalibration|censored_pit|diagnostics\.censored_pit)$"),
    ("X175", r"^cleverly\.sensitivity\.(omitted_variable_bounds|robustness_value|benchmark|SensitivityBounds|SensitivityElements|sensitivity_elements|RobustnessValue|SensitivityContour|contour_data|BenchmarkResult|ConfounderStrengthGrid|ObservedConfounderCalibration|SimulatedConfounding\w*|simulated_confounding)$"),
    ("X176", r"^cleverly\.sensitivity\.(\w*[Ee][Vv]alue\w*|evalue\.\w+|Marginal\w*|marginal\w*|tipping\w*|Missingness\w*|missingness\w*)$"),
    ("X177", r"^cleverly\.sensitivity\.|^cleverly\.longitudinal\.(node_weights|NodeWeights)$|^cleverly\.assessment\.SensitivityFacade$|^cleverly\.(TruncationCurve|PositivityWarning)$"),
    ("X178", r"^cleverly\.validation\.|^cleverly\.assessment\.|^cleverly\.(AssessmentCapability|AssessmentReport|AssessmentStatus|DiagnosticReport|ValidationReport|MonteCarloWarning)$"),
    ("X171", r"^cleverly\.survival\.ContinuousLongitudinal"),
    ("X170", r"^cleverly\.survival\."),
    ("X169", r"^cleverly\.longitudinal\.(SurvivalCTMLE|SurvivalSelection|SurvivalDRTMLE)$"),
    ("X168", r"^cleverly\.TimeToEvent$"),
    ("X166", r"^cleverly\.(GComputationMethod|IPWMethod|ParametricGFormulaMethod)$|^cleverly\.longitudinal\.(SequentialGComputation|SequentialIPW|ParametricGFormula|gcomp|ipw|gformula)$"),
    ("X165", r"^cleverly\.longitudinal\.(LearnedRegimen\w*|Separable\w*|BlipProjection\w*|blip_projection|StructuralNestedMean\w*|StructuralModelCheck|snmm)$"),
    ("X164", r"^cleverly\.(SDRMethod|Repeated)$|^cleverly\.longitudinal\.(SDR|sdr|LongitudinalRepeat)$"),
    ("X157", r"^cleverly\.(IncrementalMean|IncrementalEffect|IPSIMethod)$|^cleverly\.interventions\.(Incremental\w*|IPSISet|check_incremental_support|RiskRatioTilt|Stochastic|Randomizer)$|^cleverly\.longitudinal\.(IPSI|ipsi)$"),
    ("X163", r"^cleverly\.(LongitudinalTreatment|LongPanel|RegimeMean|RegimeContrast)$|^cleverly\.longitudinal\."),
    ("X162", r"^cleverly\.(InterventionalMediation|NaturalMediation|IncrementalMediation|MediatedTreatment)$|^cleverly\.estimators\.Mediation"),
    ("X161", r"^cleverly\.(LearnedRuleValue|LearnedRuleContrast|OptimalRuleValue|OptimalRuleContrast)$|^cleverly\.interventions\.(LearnedRule\w*|RegimeSet|Rule|RegimeSupport)$"),
    ("X160", r"^cleverly\.targeting_curves\.|^cleverly\.(rank_exposures|rank_exposures_plan|ExposureRanking\w+)$|^cleverly\.assessment\.CandidateReports$"),
    ("X159", r"^cleverly\.(EPMethod|ConditionalContrast)$|^cleverly\.effect_curves\.|^cleverly\.estimators\.(EP\w*|ep)$"),
    ("X158", r"^cleverly\.(DoseResponseCurve|MSMProjection)$|^cleverly\.dose_response\.|^cleverly\.estimators\.(DoseResponse\w*|PairSupport|dose_response\.\w+)$|^cleverly\.msm\."),
    ("X156", r"^cleverly\.(ModifiedTreatmentPolicy|ModifiedTreatmentPolicyEffect)$|^cleverly\.interventions\."),
    ("X155", r"^cleverly\.riesz\.|^cleverly\.(RieszTMLEMethod|RieszTargeting)$"),
    ("X154", r"^cleverly\.(AdaptiveTMLEMethod|AdaptiveTMLEResult|TrialWithExternalData|AdaptiveIPTWMethod)$|^cleverly\.estimators\.(atmle_result\.\w+|ATMLE\w*|AdaptiveIPTW\w*|AdaptiveTMLE\w*)$"),
    ("X153", r"^cleverly\.(CollaborativeTMLEMethod|DRTMLEMethod)$|^cleverly\.estimators\.(CTMLE\w*|DRTMLE\w*|ctmle|drtmle)$"),
    ("X151", r"^cleverly\.(CaseControl|ReplicateDesign|WeightingWarning)$|^cleverly\.data\.(WeightSpec|Replicate\w*|weight\w*)"),
    ("X152", r"^cleverly\.(TrialATE|NaturalCourseMean|PopulationAttributableRisk|PopulationAttributableFraction|ControlledDirectEffect|BackdoorMeanContrast|ExplicitAdjustmentProvider)$|^cleverly\.data\.(KnownMechanism\w*|known\w*)"),
    ("X150", r"^cleverly\.(TMLEMethod|Targeting|ATE|ATT|ATC|CounterfactualMean|RiskRatio|OddsRatio)$|^cleverly\.estimators\.|^cleverly\.fluctuation\.|^cleverly\.targets\."),
    ("X148", r"^cleverly\.(CausalResult|ParameterEstimate|ParameterKey|Provenance|Replayability|load|VersionMismatchWarning)$|^cleverly\.(provenance|_summary)\."),
    ("X147", r"^cleverly\.(CausalStudy|StudyProtocol|PointTreatment|Estimand|IdentificationProvider|IdentifiedEffect|PlannedFits|EstimationMethod|MethodAvailability|MethodAvailabilities|Runtime|CleverlyError|DataError|CapabilityError|MethodConfigurationError|NotFittedError|ConvergenceWarning|ParameterSpaceWarning)$|^cleverly\.exceptions\.|^cleverly\.data\.|^cleverly\.utils\."),
]

# (row, regex over a path relative to src/cleverly) -- first match wins.
MODULE_RULES: list[tuple[str, str]] = [
    ("X167", r"^learners/torch/|^longitudinal/joint\.py$"),
    ("X156", r"^learners/(density|density_ratio)\.py$|^interventions/(policy|fitted|joint_density|support|tuning|_support_summary)\.py$|^estimators/_tuned_policies\.py$|^_ratio_route\.py$"),
    ("X146", r"^learners/|^utils/(parallel|memory|_?threads)\.py$"),
    ("X149", r"^inference/"),
    ("X183", r"^datasets/"),
    ("X180", r"^plotting/(_forest|_curves|_continuous_curve|_sensitivity|_confounding|_evalue|_zipper|_core|_strips|_truth)\.py$|^plotting/__init__\.py$|^plotting/palette"),
    ("X181", r"^plotting/"),
    ("X173", r"^validation/(_reassignment\w*|_point_generated|_readings|_interpretation|outcome_processes)\.py$"),
    ("X174", r"^validation/(_band_placebo|_level_placebo|_markov_placebo|_structural_refute|_continuous_survival_refute|_longitudinal_plasmode|longitudinal)\.py$"),
    ("X172", r"^validation/(refute|_sampled_refute|_refute_checkpoint|_refute_summary|_subsample_ladder|_seeds|_planned_refits|_failures)\.py$"),
    ("X179", r"^validation/(_learner\w*|_density_checks|_weight\w*|nuisance)\.py$|^survival/(_pit|diagnostics|longitudinal_diagnostics)\.py$|^_curve_assessment\.py$|^_assessment_summary\.py$"),
    ("X175", r"^sensitivity/(omitted_variable|simulated_confounding|_simulated_confounding_\w+|_second_order|_mechanism_stack|_derived|_parameters|_limits|_outcome_moments|_tilt_targeting)\.py$"),
    ("X176", r"^sensitivity/(evalue|marginal|missingness|_rule_bound)\.py$"),
    ("X177", r"^sensitivity/|^_truncation_summary\.py$|^longitudinal/(weights|ratio_trim)\.py$"),
    ("X148", r"^estimators/serialize\.py$"),
    ("X178", r"^validation/|^assessment\.py$|^_assessment_cache\.py$|^_adaptive_evidence\.py$"),
    ("X171", r"^survival/(longitudinal|longitudinal_result|_longitudinal_\w+)\.py$|^_continuous_longitudinal_family\.py$"),
    ("X170", r"^survival/|^_continuous_survival_family\.py$"),
    ("X169", r"^longitudinal/collaborative\.py$"),
    ("X168", r"^longitudinal/(hazard|hazard_backward|pooled_hazards|drift)\.py$"),
    ("X166", r"^longitudinal/(sequential|gformula|baselines|_gformula_summary)\.py$|^estimators/iptw\.py$"),
    ("X165", r"^longitudinal/(learned|separable|blip|_blip_\w+|structural|_structural_summary)\.py$"),
    ("X164", r"^longitudinal/(sdr|frequency)\.py$"),
    ("X157", r"^longitudinal/ipsi\.py$|^interventions/incremental\.py$"),
    ("X163", r"^longitudinal/"),
    ("X162", r"^estimators/(mediation|_mediation_\w+)\.py$|^data/mediation_data\.py$"),
    ("X161", r"^interventions/(learned|_rule_learners)\.py$"),
    ("X160", r"^targeting_curves\.py$|^_pooled_targeting\.py$|^exposure_ranking\.py$|^_exposure_ranking_assessment\.py$"),
    ("X159", r"^estimators/ep\.py$|^effect_curves\.py$|^effect_modification\.py$|^bases\.py$|^estimators/_working_basis\.py$"),
    ("X158", r"^dose_response\.py$|^estimators/(dose_response|_dose_response_summary)\.py$|^msm\.py$"),
    ("X156", r"^interventions/"),
    ("X155", r"^riesz/"),
    ("X154", r"^estimators/(atmle|atmle_result|_atmle_summary)\.py$|^_trial_family\.py$"),
    ("X153", r"^estimators/(ctmle|_ctmle_derivative|drtmle)\.py$"),
    ("X151", r"^estimators/two_phase\.py$|^data/(replicates|weighting|_weight_summary)\.py$"),
    ("X152", r"^estimators/direct_effect\.py$|^data/known_mechanism\.py$|^targets/population_intervention\.py$|^utils/bounds\.py$"),
    ("X150", r"^estimators/|^fluctuation/|^targets/"),
    ("X182", r"^_support\.py$|^_support_rows\.py$|^_inference_status\.py$|^_declarations\.py$"),
    ("X148", r"^_summary/|^provenance\.py$|^_saved_version\.py$|^_refusal\.py$|^_warnings\.py$"),
    ("X147", r"^study\.py$|^protocol\.py$|^methods\.py$|^_planned_fits\.py$|^data/|^utils/|^_typing\.py$|^_version\.py$|^exceptions\.py$|^__init__\.py$|^py\.typed$"),
]

METHOD_CLASS = re.compile(r"(Result|Facade)$|^(CausalStudy|IdentifiedEffect|StudyProtocol)$")


def module_row(rel: str) -> str | None:
    for row, pattern in MODULE_RULES:
        if re.search(pattern, rel):
            return row
    return None


def symbols(tmle: Path) -> dict[str, str | None]:
    """Each symbol and, for a class method, the module that defines its class."""
    names: dict[str, str | None] = {}
    for page in sorted((tmle / "docs" / "api").glob("*.md")):
        for line in page.read_text().splitlines():
            if re.match(r"^\s+cleverly\.[\w.]+\s*$", line):
                names[line.strip()] = None
    src = tmle / "src" / "cleverly"
    for init in sorted(src.rglob("__init__.py")):
        package = ".".join(init.parent.relative_to(src.parent).parts)
        if any(part.startswith("_") for part in package.split(".")):
            continue
        for node in ast.parse(init.read_text()).body:
            if isinstance(node, ast.Assign) and any(
                getattr(target, "id", "") == "__all__" for target in node.targets
            ):
                for name in ast.literal_eval(node.value):
                    if name != "__version__":
                        names.setdefault(f"{package}.{name}", None)
    refute = (src / "validation" / "refute.py").read_text()
    known = re.search(r"_KNOWN_TESTS = \((.*?)\)", refute, re.S)
    if known:
        for test in re.findall(r"\"(\w+)\"", known.group(1)):
            names[f"refute:{test}"] = None
    for path in sorted(src.rglob("*.py")):
        rel = path.relative_to(src).as_posix()
        for node in ast.parse(path.read_text()).body:
            if isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
                if METHOD_CLASS.search(node.name):
                    for item in node.body:
                        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and not (
                            item.name.startswith("_")
                        ):
                            names[f"{node.name}.{item.name}"] = rel
    return names


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tmle", type=Path, required=True)
    args = parser.parse_args()
    commit = subprocess.run(
        ["git", "-C", str(args.tmle), "rev-parse", "--short", "HEAD"],
        capture_output=True, text=True, check=False,
    ).stdout.strip()
    rows: dict[str, list[str]] = {}
    modules: dict[str, list[str]] = {}
    missing: list[str] = []
    for name, home in sorted(symbols(args.tmle).items()):
        row = next((r for r, p in SYMBOL_RULES if re.search(p, name)), None)
        if row is None and home is not None:
            row = module_row(home)
        if row is None:
            missing.append(name)
        else:
            rows.setdefault(row, []).append(name)
    src = args.tmle / "src" / "cleverly"
    for path in sorted(src.rglob("*.py")):
        rel = path.relative_to(src).as_posix()
        row = module_row(rel)
        if row is None:
            missing.append(f"module {rel}")
        else:
            modules.setdefault(row, []).append(rel)
    total = sum(len(v) for v in rows.values())
    mods = sum(len(v) for v in modules.values())
    print("# Symbol and module map\n")
    print(f"Generated by `symbol_map.py` from cleverly-tmle `{commit}`: the `docs/api/*.md`")
    print("autosummary lists, the `__all__` of every public package, the `refute()` tests and")
    print("the public methods of every result, facade and study class. "
          f"{total} symbols and {mods} modules,")
    print("each assigned to exactly one audit row. Rerun after a roster change; the script fails")
    print("on anything unassigned. A row audits its symbols on every result family its support")
    print("rows allow; a module's row owns fixes there (README section 6, hot files).\n")
    for row in sorted(set(rows) | set(modules)):
        print(f"## {row}\n")
        if row in rows:
            print(f"Symbols ({len(rows[row])}): " + ", ".join(f"`{n}`" for n in rows[row]) + "\n")
        if row in modules:
            print(f"Modules ({len(modules[row])}): "
                  + ", ".join(f"`{m}`" for m in modules[row]) + "\n")
    if missing:
        print("## UNASSIGNED\n")
        print(", ".join(missing))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
