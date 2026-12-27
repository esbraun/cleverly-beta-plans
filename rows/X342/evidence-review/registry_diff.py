"""Print every registry field as text. Run once at each commit and compare the two outputs.

Run from a repository root:  PYTHONPATH=src python registry_diff.py > rows.txt
"""
import dataclasses

from cleverly import _support, _support_rows


def text(value):
    if isinstance(value, (set, frozenset)):
        return "{" + ", ".join(sorted(map(text, value))) + "}"
    if hasattr(value, "items"):
        return "{" + ", ".join(sorted(f"{text(k)}: {text(v)}" for k, v in value.items())) + "}"
    if isinstance(value, (tuple, list)):
        return "(" + ", ".join(map(text, value)) + ")"
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return "(" + ", ".join(f"{f.name}={text(getattr(value, f.name))}" for f in dataclasses.fields(value)) + ")"
    return repr(value)


for row in sorted(_support.registered_rows(), key=lambda item: item.id):
    for field in dataclasses.fields(row):
        print(row.id, field.name, text(getattr(row, field.name)))
for name in sorted(_support_rows.__all__):
    value = getattr(_support_rows, name)
    if hasattr(value, "items") or isinstance(value, (tuple, int, float, str, frozenset)):
        print("TABLE", name, text(value))
