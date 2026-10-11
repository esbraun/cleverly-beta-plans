"""Second pass of the X12 rename: identifier uses of the bare word ``shifts``.

Each rule is (file, regex, replacement), applied to whole file text with re.MULTILINE.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])

RULES: list[tuple[str, str, str]] = [
    # submodel builders: keyword parameter and its uses
    ("src/cleverly/fluctuation/submodel.py", r"^(\s+)shifts: FloatArray", r"\1policies: FloatArray"),
    ("src/cleverly/fluctuation/submodel.py", r"(del [^\n#]*?)\bshifts\b", r"\1policies"),
    ("src/cleverly/fluctuation/submodel.py", r"np\.asarray\(shifts, dtype=float\)", "np.asarray(policies, dtype=float)"),
    ("src/cleverly/fluctuation/submodel.py", r"if shifts is None:", "if policies is None:"),
    ("src/cleverly/fluctuation/submodel.py", r"policies=shifts,", "policies=policies,"),
    ("src/cleverly/fluctuation/submodel.py", r'^(\s+)"shifts": \(', r'\1"policies": ('),
    ("src/cleverly/fluctuation/submodel.py", r"^(\s+)shifts,$", r"\1policies,"),
    ("src/cleverly/fluctuation/submodel.py", r"``shifts`` is the", "``policies`` is the"),
    ("src/cleverly/fluctuation/submodel.py", r"is ``shifts``' first axis", "is ``policies``' first axis"),
    # TMLE
    ("src/cleverly/estimators/tmle.py", r"shifts: Sequence\[Shift\] \| None = None", "policies: Sequence[Policy] | None = None"),
    ("src/cleverly/estimators/tmle.py", r"tuple\(shifts or \(\)\)", "tuple(policies or ())"),
    ("src/cleverly/estimators/tmle.py", r"shifts: PolicySet \| None = None,", "policies: PolicySet | None = None,"),
    ("src/cleverly/estimators/tmle.py", r"return shifts\.reference", "return policies.reference"),
    ("src/cleverly/estimators/tmle.py", r"if shifts is not None:\n(\s+)return policies\.reference", r"if policies is not None:\n\1return policies.reference"),
    ("src/cleverly/estimators/tmle.py", r"shifts: PolicySet \| None,", "policies: PolicySet | None,"),
    ("src/cleverly/estimators/tmle.py", r"return shifts\.codes, dict\(shifts\.labels\)", "return policies.codes, dict(policies.labels)"),
    ("src/cleverly/estimators/tmle.py", r"if shifts is not None:\n(\s+)return policies\.codes", r"if policies is not None:\n\1return policies.codes"),
    ("src/cleverly/estimators/tmle.py", r"shifts = nuisance\.policies", "policies = nuisance.policies"),
    ("src/cleverly/estimators/tmle.py", r"shifts = None if shifts is None else shifts\.subset\(index\)", "policies = None if policies is None else policies.subset(index)"),
    ("src/cleverly/estimators/tmle.py", r"self\._parameter_axis\(data, regimes, shifts, incremental, msm\)", "self._parameter_axis(data, regimes, policies, incremental, msm)"),
    ("src/cleverly/estimators/tmle.py", r"policies=None if shifts is None else shifts\.design", "policies=None if policies is None else policies.design"),
    ("src/cleverly/estimators/tmle.py", r"or shifts is not None", "or policies is not None"),
    # nuisance
    ("src/cleverly/estimators/_nuisance.py", r"^(\s+)shifts: PolicySet \| None = None", r"\1policies: PolicySet | None = None"),
    ("src/cleverly/estimators/_nuisance.py", r"shifts: Sequence\[Shift\] = \(\),", "policies: Sequence[Policy] = (),"),
    ("src/cleverly/estimators/_nuisance.py", r"if shifts:\n(\s+)shift_set = PolicySet\.evaluate\(tuple\(shifts\)", r"if policies:\n\1shift_set = PolicySet.evaluate(tuple(policies)"),
    ("src/cleverly/estimators/_nuisance.py", r"``shifts`` declares modified", "``policies`` declares modified"),
    ("src/cleverly/estimators/_nuisance.py", r"for the reason ``shifts`` is", "for the reason ``policies`` is"),
    ("src/cleverly/estimators/_nuisance.py", r"unlike ``shifts`` and ``incremental``", "unlike ``policies`` and ``incremental``"),
    # targets
    ("src/cleverly/targets/base.py", r"^(\s+)shifts: FloatArray \| None = None", r"\1policies: FloatArray | None = None"),
    # keyword tuples
    ("src/cleverly/estimators/composite.py", r'\("incremental", "shifts"\)', '("incremental", "policies")'),
    ("src/cleverly/estimators/drtmle.py", r'\("interventions", "shifts", "incremental", "msm"\)', '("interventions", "policies", "incremental", "msm")'),
    ("src/cleverly/interventions/learned.py", r'getattr\(estimator, "shifts", \(\)\)', 'getattr(estimator, "policies", ())'),
    ("src/cleverly/sensitivity/_simulated_confounding_common.py", r'"shift": \("shifts",\)', '"shift": ("policies",)'),
    ("src/cleverly/study.py", r'kwargs\["shifts"\]', 'kwargs["policies"]'),
    ("src/cleverly/study.py", r'return "shifts", "shift"', 'return "policies", "shift"'),
    ("src/cleverly/study.py", r"^(\s+)shifts: Sequence\[Shift\]", r"\1policies: Sequence[Policy]"),
    ("src/cleverly/study.py", r"^(\s+)shifts : sequence of Shift", r"\1policies : sequence of Shift"),
    ("src/cleverly/inference/influence.py", r"``regimes`` and ``shifts``", "``regimes`` and ``policies``"),
    # synthetic dataset
    ("src/cleverly/datasets/synthetic.py", r"\bshifts\b", "policies"),
    # policy module evaluate()
    ("src/cleverly/interventions/policy.py", r"^(\s+)shifts: tuple\[Shift, \.\.\.\],", r"\1policies: tuple[Shift, ...],"),
    ("src/cleverly/interventions/policy.py", r"^(\s+)shifts : tuple of Shift", r"\1policies : tuple of Shift"),
    ("src/cleverly/interventions/policy.py", r"if not shifts:", "if not policies:"),
    ("src/cleverly/interventions/policy.py", r"for shift in shifts\b", "for shift in policies"),
    ("src/cleverly/interventions/policy.py", r"range\(len\(shifts\)\)", "range(len(policies))"),
    ("src/cleverly/interventions/policy.py", r"enumerate\(shifts\)", "enumerate(policies)"),
    ("src/cleverly/interventions/policy.py", r"^(\s+)shifts: PolicySet,", r"\1policies: PolicySet,"),
    ("src/cleverly/interventions/policy.py", r"^(\s+)shifts : PolicySet", r"\1policies : PolicySet"),
    ("src/cleverly/interventions/policy.py", r"\bshifts\.(names|ratio|deltas|caps|capped|shifted)\b", r"policies.\1"),
    # tests
    ("tests/diagnostics/rm18_comparator_density/run.py", r"\bshifts\b", "policy_set"),
    ("tests/e2e/test_msm.py", r'\{"shifts": \[Shift', '{"policies": [Shift'),
    ("tests/e2e/test_oracle_shift.py", r'"shifts": SHIFTS', '"policies": SHIFTS'),
]

for rel, pattern, replacement in RULES:
    path = ROOT / rel
    raw = path.read_bytes().decode("utf-8")
    new, count = re.subn(pattern, replacement, raw, flags=re.MULTILINE)
    print(f"{count:3d} {rel}  {pattern[:60]}")
    if count:
        path.write_bytes(new.encode("utf-8"))
