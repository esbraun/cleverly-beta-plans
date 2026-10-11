from pathlib import Path

p = Path("C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x15_mutate.py")
s = p.read_text(encoding="utf-8")
start = s.index('    "M14 point MTP ignores the declaration": (')
end = s.index('    "M15 simulated confounding drops the declaration": (')
new = r'''    "M14 MTP ratio at another mechanism": (
        "src/cleverly/estimators/targeting.py",
        "        policies=None if nuisance.policies is None else nuisance.policies.design_at(propensity),",
        "        policies=None if nuisance.policies is None else nuisance.policies.design_at(None if propensity is None else np.full_like(propensity, 1.0 / propensity.shape[1])),",
        [f"{P}::test_a_discrete_modified_policy_on_a_known_mechanism_recovers_the_truth"],
    ),
    "M14b point MTP evaluated off the declaration (equivalent)": (
        "src/cleverly/estimators/_nuisance.py",
        "            # learns the ratio, and the preflight refuses it beside a declaration.\n            policy_set = PolicySet.evaluate(\n                tuple(policies), data, propensity=propensity.values,",
        "            # learns the ratio, and the preflight refuses it beside a declaration.\n            policy_set = PolicySet.evaluate(\n                tuple(policies), data, propensity=np.full_like(propensity.values, 1.0 / propensity.values.shape[1]),",
        [
            f"{P}::test_a_discrete_modified_policy_divides_by_the_known_mechanism",
            f"{P}::test_a_discrete_modified_policy_on_a_known_mechanism_recovers_the_truth",
        ],
    ),
'''
s = s[:start] + new + s[end:]
p.write_text(s, encoding="utf-8")
import ast

ast.parse(s)
print("ok")
