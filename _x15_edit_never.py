from pathlib import Path
root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/tests/studies")
for name, cls, msg in [
    ("canonical_known_mechanism.py", "DeclaredOnly", "a fit on a declared mechanism fitted a treatment learner"),
    ("known_node_mechanisms_properties.py", "NoMechanismFit", "a declared treatment node fitted a treatment learner"),
]:
    p = root / name
    s = p.read_text(encoding="utf-8")
    old = f'raise AssertionError("{msg}")\n'
    assert s.count(old) == 1
    new = old + f'\n    def predict_proba(self, design: Any) -> Any:\n        raise AssertionError("{msg}")\n'
    s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
