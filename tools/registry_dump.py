"""Print every value of the cleverly support registry as canonical text, to compare two trees.

    python registry_dump.py <cleverly checkout> > dump.txt

Reads either layout: one ``_support_rows.py``, or that file with ``_support_families/``. The dump
holds the rows in order with every field, every table by key, the source of every function and
class, and every comment line. Import paths, module names and the order of a table's keys are left out,
because the split moves them and nothing reads them. ``diff`` two dumps: an empty diff means that the two registries say
the same.
"""

from __future__ import annotations

import ast
import dataclasses
import sys
from collections import Counter
from collections.abc import Mapping
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "src"))
import cleverly  # noqa: E402
from cleverly import _support_rows as registry  # noqa: E402

assert Path(cleverly.__file__).resolve().is_relative_to(ROOT), cleverly.__file__

#: What the split itself cut or added: their content is compared through the rows and tables.
CUT = {
    "_measured_targets", "_end_of_study_targets", "_measured_bands", "_joined",
    "_check_families", "_with_targets", "_FAMILIES", "FAMILY_TABLES", "_POINT_TABLES", "_LONGITUDINAL_TABLES", "TARGETS", "MEASURED_BANDS",
}  # fmt: skip


def canonical(value: object) -> str:
    if isinstance(value, frozenset | set):
        return "{" + ", ".join(sorted(map(canonical, value))) + "}"
    if isinstance(value, Mapping):
        items = sorted((canonical(k), canonical(v)) for k, v in value.items())
        return "map(" + ", ".join(f"{k}: {v}" for k, v in items) + ")"
    if isinstance(value, tuple | list):
        return type(value).__name__ + "(" + ", ".join(map(canonical, value)) + ")"
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        fields = (f"{f.name}={canonical(getattr(value, f.name))}" for f in dataclasses.fields(value))
        return f"{type(value).__name__}({', '.join(fields)})"
    if isinstance(value, type):
        return f"class {value.__qualname__}"
    assert value is None or isinstance(value, str | int | float | bool), type(value)
    return repr(value)


for name in ("POINT_ROWS", "LONGITUDINAL_ROWS"):
    for index, row in enumerate(getattr(registry, name)):
        for field in dataclasses.fields(row):
            print(f"{name}[{index}] {row.id} {field.name} = {canonical(getattr(row, field.name))}")

package = ROOT / "src/cleverly"
files = [package / "_support_rows.py", *sorted((package / "_support_families").glob("*.py"))]
tables: dict[str, dict] = {}
values: dict[str, set[str]] = {}
sources: dict[str, set[str]] = {}
comments: Counter[str] = Counter()
for path in files:
    text = path.read_text(encoding="utf-8")
    dotted = path.relative_to(package.parent).with_suffix("").as_posix().replace("/", ".")
    module = __import__(dotted.removesuffix(".__init__"), fromlist=["x"])
    comments.update(s.strip() for s in text.splitlines() if s.strip().startswith("#"))
    for node in ast.parse(text).body:
        if isinstance(node, ast.FunctionDef | ast.ClassDef):
            # The builders and the cut functions are compared through the values they build.
            if node.name not in CUT and not node.name.endswith("_rows"):
                sources.setdefault(node.name, set()).add(ast.unparse(node))
            continue
        targets = node.targets if isinstance(node, ast.Assign) else [getattr(node, "target", None)]
        for target in targets:
            name = getattr(target, "id", None)
            if name is None or name in CUT | {"__all__", "POINT_ROWS", "LONGITUDINAL_ROWS"}:
                continue
            value = getattr(module, name)
            if isinstance(value, Mapping):
                # A family's part of a table, or the whole: every part must agree with the whole.
                held = tables.setdefault(name, {})
                for key, entry in value.items():
                    text_of = canonical(entry)
                    assert held.setdefault(key, text_of) == text_of, (name, key)
            else:
                values.setdefault(name, set()).add(canonical(value))
for name in sorted(tables):
    if hasattr(registry, name):
        whole = {key: canonical(entry) for key, entry in getattr(registry, name).items()}
        assert whole == tables[name], f"{name} is not the join of its parts"
    for key in sorted(tables[name], key=canonical):
        print(f"table {name}[{canonical(key)}] = {tables[name][key]}")
for name in sorted(values):
    print(f"value {name} = {' | '.join(sorted(values[name]))}")
for name in sorted(sources):
    for source in sorted(sources[name]):
        print("\n".join(f"source {name}: {line}" for line in source.splitlines()))
print(f"public {sorted(registry.__all__)}", file=sys.stderr)
for line in sorted(comments):
    print(f"comment x{comments[line]} {line}", file=sys.stderr)
