"""Run one requested pytest selection per invocation, from the library root."""

import os
import subprocess
import sys
from pathlib import Path
import cleverly

root = Path.cwd()
assert Path(cleverly.__file__).resolve().is_relative_to(root / "src")
print(cleverly.__file__, flush=True)
tag = sys.argv[1]
tmp = root.parent / "tmp"
worker = os.environ.get("D3_WORKERS", "3")
if tag not in ("design","rules","notebooks") and (root.parent / "scratch/hold-tests").exists():
    assert worker == "1" and os.environ.get("D3_HOLD_ELAPSED") == "yes"
args = [sys.executable, "-m", "pytest", "-q", "--basetemp", str(tmp / ("d3-" + tag))]
if tag == "design":
    args.extend(["-s", "tests/unit/test_x334_design.py"])
else:
    if tag not in ("rules","notebooks"):
        args.extend(["-n", worker, "--dist", "loadgroup"])
    if tag == "static":
        os.environ["CLEVERLY_TEST_TIER"] = "static"
        args.append("tests/unit")
    elif tag == "rules":
        args.extend(["tests/unit/test_method_evidence.py", "-k", "TestDeclaredRules"])
    elif tag == "evidence":
        args.extend(
            [
                "tests/unit/test_method_evidence.py",
                "-k",
                "hazard-time-varying-multinode or mtp-policy-variance or correlated-contrast-interval",
            ]
        )
    elif tag == "provenance":
        args.append("tests/unit/test_study_provenance.py")
    elif tag == "notebooks":
        args.extend(
            [
                "tests/unit/test_documentation_runtime.py",
                "-k",
                "separable-effects or sequential-pricing",
                "-m",
                "slow or not slow",
            ]
        )
    elif tag == "merge":
        modules = """
        adaptive_iptw_support hazard_time_varying_multinode_study_design
        learned_rule_fold_covariance_readers measured_targets
        longitudinal_parameter_names few_folds two_fold_package
        hidden_flag hidden_variance_refits asymmetric_audit
        correlated_contrast_interval_design correlated_contrast_interval
        mtp_policy_variance_design mtp_policy_variance_registration
        summary_and_message_accuracy summary_contract longitudinal_summary
        support_fold_axis support_label support_key adaptive_iptw_api adaptive_iptw_repeats
        shared_nuisances estimator_contract two_phase learned_rule_arms
        drift_retention longitudinal_fit_configuration causal_study study_protocol
        test_tiers
        """
        args.extend("tests/unit/test_" + name + ".py" for name in modules.split())
    else:
        raise ValueError(tag)
print(" ".join(args[1:]), flush=True)
sys.exit(subprocess.call(args))
