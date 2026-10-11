from pathlib import Path
import re


def edit(path, pairs):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) >= 1, (path, old[:70])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


p = Path("tests/studies/evidence/properties.py")
s = p.read_text(encoding="utf-8")
anchor = "@dataclass(frozen=True)\nclass PropertyCell:"
assert s.count(anchor) == 1
s = s.replace(
    anchor,
    "#: The absolute floor a property truth is read back at, beside a relative tolerance.\n"
    "#:\n"
    "#: A relative tolerance alone cannot read a truth that is zero by construction, such as a\n"
    "#: sharp-null contrast.  Its two computations land on float noise of order ``1e-16``,\n"
    "#: and that noise differs across numpy versions, so ``atol=0`` failed CI on Python 3.11 and\n"
    "#: 3.12 for a truth of ``-7.25e-16`` read against ``-6.70e-16``.  The floor is three orders\n"
    "#: above that noise and far below any displacement a deliberate-mutation control applies.\n"
    "TRUTH_ABSOLUTE_FLOOR = 1e-13\n\n\n" + anchor,
)
p.write_text(s, encoding="utf-8", newline="\n")

edit(
    "tests/unit/test_method_evidence.py",
    [
        (
            "        if not np.allclose(observed, expected, rtol=TRUTH_BINDING_TOLERANCE, atol=0.0):",
            "        if not np.allclose(\n            observed, expected, rtol=TRUTH_BINDING_TOLERANCE, atol=TRUTH_ABSOLUTE_FLOOR\n        ):",
        ),
        (
            "        mutated.loc[target, \"truth\"] *= 1.0 + 1e-9\n",
            "        shift = (mutated.loc[target, \"truth\"] * 1e-9).abs()\n"
            "        # The control must clear the absolute floor too, or a small truth would hide it.\n"
            "        assert float(shift.min()) > 10 * TRUTH_ABSOLUTE_FLOOR\n"
            "        mutated.loc[target, \"truth\"] *= 1.0 + 1e-9\n",
        ),
    ],
)

files = [
    "tests/unit/test_clustered_crossfit_ltmle_design.py",
    "tests/unit/test_clustered_unequal_study.py",
    "tests/unit/test_crossfit_longitudinal_msm_design.py",
    "tests/unit/test_mar_attributable_design.py",
    "tests/unit/test_stochastic_categorical_ltmle_design.py",
    "tests/unit/test_stratified_alternating_design.py",
]
for f in files:
    p = Path(f)
    s = p.read_text(encoding="utf-8")
    new, n = re.subn(
        r"(cell\.dgp\.truth\(\)\[cell\.estimand\],\s*rtol=1e-12,\s*)atol=0\b",
        r"\1atol=TRUTH_ABSOLUTE_FLOOR",
        s,
    )
    assert n >= 1, f
    if "TRUTH_ABSOLUTE_FLOOR" not in s:
        new = new.replace(
            "\nimport pytest\n",
            "\nimport pytest\n",
            1,
        )
        # add the import after the last 'from tests' import line block start
        lines = new.split("\n")
        idx = max(i for i, line in enumerate(lines) if line.startswith("from tests") or line.startswith("from .."))
        # walk to end of a parenthesised import
        while lines[idx].rstrip().endswith("(") or (idx + 1 < len(lines) and lines[idx + 1].startswith("    ")):
            idx += 1
            if lines[idx].startswith(")"):
                break
        lines.insert(idx + 1, "from tests.studies.evidence.properties import TRUTH_ABSOLUTE_FLOOR")
        new = "\n".join(lines)
    p.write_text(new, encoding="utf-8", newline="\n")
    print(f, n)

p = Path("tests/unit/test_method_evidence.py")
s = p.read_text(encoding="utf-8")
if "import TRUTH_ABSOLUTE_FLOOR" not in s:
    lines = s.split("\n")
    idx = max(i for i, line in enumerate(lines[:200]) if line.startswith("from tests"))
    while idx + 1 < len(lines) and (lines[idx].rstrip().endswith("(") or lines[idx + 1].startswith("    ")):
        idx += 1
        if lines[idx].startswith(")"):
            break
    lines.insert(idx + 1, "from tests.studies.evidence.properties import TRUTH_ABSOLUTE_FLOOR")
    p.write_text("\n".join(lines), encoding="utf-8", newline="\n")
print("ok")
