"""Compare every library function in the two worktrees, with the in-memory rule on BASE."""

import ast
import sys
from pathlib import Path

import inject


def functions(tree):
    result = {}

    def visit(node, prefix):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                key = prefix + child.name
                if not isinstance(child, ast.ClassDef):
                    result.setdefault(key, []).append(ast.dump(child))
                visit(child, key + ".")
            else:
                visit(child, prefix)

    visit(tree, "")
    return result


def compare(base, finished, patch):
    changes = inject.changes_by_module()
    for rel in sorted(
        {
            p.relative_to(root)
            for root in (base, finished)
            for p in (root / "src/cleverly").rglob("*.py")
        }
    ):
        name = ".".join(rel.with_suffix("").parts[1:])
        original = (base / rel).read_text(encoding="utf8")
        target = (finished / rel).read_text(encoding="utf8")
        new = inject.apply(original, changes.get(name, []))
        if name == "cleverly.longitudinal.estimator":
            # Apply just the library hunk from the merge repair to the comparison tree.
            hunk = (
                patch.read_text(encoding="utf8")
                .split("diff --git ")[1]
                .split("@@ ")[2]
                .splitlines(True)[1:]
            )
            before, after = [
                "".join(line[1:] for line in hunk if line[0] in " " + sign)
                for sign in "-+"
            ]
            assert target.count(before) == 1
            target = target.replace(before, after)
        if original == new == target:
            continue
        old, actual, expected = [
            functions(ast.parse(s)) for s in (original, new, target)
        ]
        altered = sorted(
            k for k in old.keys() | actual.keys() if old.get(k) != actual.get(k)
        )
        different = sorted(
            k
            for k in expected.keys() | actual.keys()
            if expected.get(k) != actual.get(k)
        )
        if name == "cleverly._inference_status":
            assert different == [
                "_direct_floors",
                "_model_floor",
                "estimand_interval_floor",
            ]
        elif name in (
            "cleverly._longitudinal_floors",
            "cleverly.inference.node_variance",
        ):
            assert not different
        else:
            assert new == target, (name, different)
        print(
            name,
            len(actual),
            "changed",
            altered,
            "different",
            different,
            "same module",
            new == target,
        )


if __name__ == "__main__":
    compare(*map(Path, sys.argv[1:]))
