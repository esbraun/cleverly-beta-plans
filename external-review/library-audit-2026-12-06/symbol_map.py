"""Map every documented public symbol of cleverly-tmle to an audit row.

Usage: python symbol_map.py --tmle ../../../cleverly-tmle > symbol-map.md

Reads the autosummary lists of docs/api/*.md, the facade operations, the refutation tests and
the study/result methods, and assigns each to the first matching rule below. Exits non-zero if
any symbol is unassigned, so a roster revision cannot silently drop part of the surface.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# (row, regex over the dotted name) -- first match wins; order matters.
RULES: list[tuple[str, str]] = [
    ("X165", r"^cleverly\.learners\.torch\."),
    ("X154", r"^cleverly\.learners\.(ConditionalDensity|DensityDiagnostics)$"),
    ("X157", r"^cleverly\.bases\."),
    ("X146", r"^cleverly\.learners\.|^cleverly\.(SuperLearner|ModelSpec|CrossFitting|SplitPlan|InSampleLearnerWarning|TuningEdgeWarning)$"),
    ("X148", r"^cleverly\.inference\.|^cleverly\.(Inference|SparseInfluenceWarning|UngroupedResamplingWarning)$"),
    ("X177", r"^cleverly\.datasets\."),
    # plots
    ("X175", r"^cleverly\.plotting\.(forest|curve|sensitivity|confounding|zipper|notes|style)$|^result\.plot$"),
    ("X176", r"^cleverly\.plotting\."),
    # refutation
    ("X171", r"^refute:(dummy_outcome|simulated_outcome|plasmode|future_treatment|reassignment)$"),
    ("X170", r"^refute:"),
    ("X171", r"^cleverly\.validation\.(Gaussian(Independent|Adjustment)Outcome|BernoulliAdjustmentOutcome|BoundedAdjustmentOutcome|LogisticHazardOutcome|MultinomialHazardOutcome|BandReading|EquivalenceBands|ReassignmentLaw|FrozenReassignment|PropensitySelection)$"),
    ("X170", r"^cleverly\.validation\.(GaussianNoise|RelativeGaussianNoise|BootstrapMeasurementError|EmpiricalInclusionRule|EmpiricalRefitRecord|RefutationTest|RefutationResult|PlannedRefits|PlannedRefitTest|RefutationCheckpoint|RefutationProgress|refute|planned_refits)$|^diagnostics\.(refute|planned_refits)$"),
    # sensitivity
    ("X172", r"^cleverly\.sensitivity\.(omitted_variable_bounds|robustness_value|benchmark|SensitivityBounds|SensitivityElements|RobustnessValue|SensitivityContour|BenchmarkResult|ConfounderStrengthGrid|ObservedConfounderCalibration|SimulatedConfounding\w*|simulated_confounding)$|^sensitivity\.(omitted_confounding|robustness_value|elements|benchmark|contour|simulated_confounding)$"),
    ("X173", r"^cleverly\.sensitivity\.|^cleverly\.longitudinal\.(node_weights|NodeWeights)$|^sensitivity\.|^cleverly\.assessment\.SensitivityFacade$|^cleverly\.(TruncationCurve|PositivityWarning)$|^diagnostics\.truncation_curve$"),
    # diagnostics and nuisance validation
    ("X174", r"^cleverly\.validation\.|^cleverly\.survival\.(CensoredPIT|RiskCalibration|diagnostics\.censored_pit)$|^cleverly\.assessment\.(DiagnosticsFacade|AssessmentCache|CacheEntry)$|^cleverly\.(AssessmentCapability|AssessmentReport|AssessmentStatus|DiagnosticReport|ValidationReport|MonteCarloWarning)$|^diagnostics\.|^result\.(assess|validate|diagnostics)$"),
    # estimator families
    ("X165", r"^cleverly\.longitudinal\.DeepLTMLE"),
    ("X169", r"^cleverly\.survival\.ContinuousLongitudinal"),
    ("X168", r"^cleverly\.survival\."),
    ("X167", r"^cleverly\.longitudinal\.(SurvivalCTMLE|SurvivalSelection)$"),
    ("X166", r"^cleverly\.TimeToEvent$"),
    ("X164", r"^cleverly\.(GComputationMethod|IPWMethod|ParametricGFormulaMethod)$|^cleverly\.longitudinal\.(SequentialGComputation|SequentialIPW|ParametricGFormula)$"),
    ("X163", r"^cleverly\.longitudinal\.(LearnedRegimen\w*|Separable|BlipProjection\w*|blip_projection|StructuralNestedMean\w*|StructuralModelCheck|snmm)$"),
    ("X162", r"^cleverly\.(SDRMethod|Repeated)$|^cleverly\.longitudinal\.(SDR|LongitudinalRepeat)$"),
    ("X155", r"^cleverly\.(IncrementalMean|IncrementalEffect|IPSIMethod)$|^cleverly\.interventions\.(Incremental|IPSISet|IncrementalSupport|check_incremental_support|RiskRatioTilt|Stochastic|Randomizer)$|^cleverly\.longitudinal\.IPSI$"),
    ("X161", r"^cleverly\.(LongitudinalTreatment|LongPanel|RegimeMean|RegimeContrast)$|^cleverly\.longitudinal\."),
    ("X160", r"^cleverly\.(InterventionalMediation|NaturalMediation|IncrementalMediation|MediatedTreatment)$|^cleverly\.estimators\.Mediation"),
    ("X159", r"^cleverly\.(LearnedRuleValue|LearnedRuleContrast|OptimalRuleValue|OptimalRuleContrast)$|^cleverly\.interventions\.(LearnedRule\w*|RegimeSet|Rule|RegimeSupport)$"),
    ("X158", r"^cleverly\.targeting_curves\.|^cleverly\.(rank_exposures|rank_exposures_plan|ExposureRanking\w+)$|^cleverly\.assessment\.CandidateReports$|^study\.(assess_score|targeting_curve)$"),
    ("X157", r"^cleverly\.(EPMethod|ConditionalContrast)$|^cleverly\.effect_curves\."),
    ("X156", r"^cleverly\.(DoseResponseCurve|MSMProjection)$|^cleverly\.dose_response\.|^cleverly\.estimators\.(DoseResponse\w*|PairSupport|dose_response\.\w+)$|^cleverly\.msm\."),
    ("X154", r"^cleverly\.(ModifiedTreatmentPolicy|ModifiedTreatmentPolicyEffect)$|^cleverly\.interventions\.(Shift|Scale|DoseQuantile|SupportBoundary|LinearQuantileRegression|FittedPolicy|Piecewise|Piece|Support|ModifiedPolicy|JointPolicy|PolicySet|PolicySupport|check_policy_support)$"),
    ("X153", r"^cleverly\.riesz\.|^cleverly\.(RieszTMLEMethod|RieszTargeting)$"),
    ("X152", r"^cleverly\.(AdaptiveTMLEMethod|AdaptiveTMLEResult|TrialWithExternalData|AdaptiveIPTWMethod)$|^cleverly\.estimators\.atmle_result\."),
    ("X151", r"^cleverly\.(CollaborativeTMLEMethod|DRTMLEMethod)$"),
    ("X150", r"^cleverly\.(CaseControl|ReplicateDesign|TrialATE|NaturalCourseMean|PopulationAttributableRisk|PopulationAttributableFraction|ControlledDirectEffect|BackdoorMeanContrast|ExplicitAdjustmentProvider|WeightingWarning)$|^cleverly\.interventions\.NaturalCourse$"),
    ("X149", r"^cleverly\.(TMLEMethod|Targeting|ATE|ATT|ATC|CounterfactualMean|RiskRatio|OddsRatio)$|^cleverly\.estimators\.TMLEResult$|^cleverly\.fluctuation\.|^cleverly\.targets\.|^cleverly\.interventions\.(Static|Intervention|check_support|SupportReport)$"),
    ("X147", r"^cleverly\.(CausalStudy|StudyProtocol|PointTreatment|Estimand|IdentificationProvider|IdentifiedEffect|PlannedFits|Provenance|Replayability|load|CausalResult|ParameterEstimate|ParameterKey|EstimationMethod|MethodAvailability|MethodAvailabilities|Runtime|CleverlyError|DataError|CapabilityError|MethodConfigurationError|NotFittedError|VersionMismatchWarning|ConvergenceWarning|ParameterSpaceWarning)$|^cleverly\.exceptions\.|^(study|result)\."),
]

FACADE = {
    "diagnostics": ["support", "nuisance_models", "influence", "tuning", "score_equations",
                    "corrections", "truncation_curve", "refute", "learners", "planned_refits",
                    "run_all"],
    "sensitivity": ["omitted_confounding", "robustness_value", "elements", "benchmark", "contour",
                    "simulated_confounding", "evalue", "marginal_bounds", "missingness",
                    "tipping_gamma", "run_all"],
    "study": ["identify", "estimate", "planned_fits", "available_methods", "assess_score",
              "targeting_curve", "summary"],
    "result": ["summary", "to_frame", "save", "contrast", "ratio", "influence_curves", "covariance",
               "assess", "validate", "diagnostics", "sensitivity", "replayability", "plot"],
}


def symbols(tmle: Path) -> list[str]:
    names: set[str] = set()
    for page in sorted((tmle / "docs" / "api").glob("*.md")):
        for line in page.read_text().splitlines():
            if re.match(r"^\s+cleverly\.[\w.]+\s*$", line):
                names.add(line.strip())
    init = (tmle / "src" / "cleverly" / "__init__.py").read_text()
    block = re.search(r"__all__\s*=\s*\[(.*?)\]", init, re.S)
    if block:
        for name in re.findall(r"\"(\w+)\"", block.group(1)):
            if name != "__version__":
                names.add(f"cleverly.{name}")
    refute = (tmle / "src" / "cleverly" / "validation" / "refute.py").read_text()
    known = re.search(r"_KNOWN_TESTS = \((.*?)\)", refute, re.S)
    if known:
        names.update(f"refute:{t}" for t in re.findall(r"\"(\w+)\"", known.group(1)))
    for owner, ops in FACADE.items():
        names.update(f"{owner}.{op}" for op in ops)
    return sorted(names)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tmle", type=Path, required=True)
    args = parser.parse_args()
    rows: dict[str, list[str]] = {}
    missing: list[str] = []
    for name in symbols(args.tmle):
        for row, pattern in RULES:
            if re.search(pattern, name):
                rows.setdefault(row, []).append(name)
                break
        else:
            missing.append(name)
    total = sum(len(v) for v in rows.values())
    print("# Symbol map\n")
    print("Generated by `symbol_map.py` from cleverly-tmle `docs/api/*.md` autosummary lists,")
    print("`cleverly.__all__`, the `refute()` test names and the study, result and facade")
    print(f"operations. {total} entries, each assigned to exactly one audit row; rerun the script")
    print("after a roster change. X145 (harness) and the cross-cutting parts of X177 own no")
    print("symbol. A row audits its symbols on every result family the support rows allow.\n")
    for row in sorted(rows):
        print(f"## {row} ({len(rows[row])})\n")
        print(", ".join(f"`{n}`" for n in rows[row]) + "\n")
    if missing:
        print("## UNASSIGNED\n")
        print(", ".join(missing))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
