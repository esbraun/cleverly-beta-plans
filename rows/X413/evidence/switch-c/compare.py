import ast
import json
import re
from pathlib import Path


def inputs(s):
    root = ast.parse(s)
    return sorted(
        [
            ast.dump(n)
            for n in ast.walk(root)
            if isinstance(n, ast.Call)
            and re.search(
                r"(fit|estimate|refute|assess|plot|bootstrap|refit|contrast|ratio|regime|random|load|save|predict|retarget|check_interval|learner|tmle|weight|curve|design|study|method|seed|inference|warning)",
                ast.unparse(n.func),
                re.IGNORECASE,
            )
            and not ast.unparse(n.func).endswith((".values", ".items", ".to_frame"))
            and ast.unparse(n.func) != "result.estimate"
            or isinstance(n, ast.Call)
            and ast.unparse(n.func) == "result.estimate"
            and ast.unparse(n) != "result.estimate(h, dose)"
        ]
    )


total = 0
for p in sorted(Path("base/docs/examples").glob("*.ipynb")):
    q = Path("tmle", *p.parts[1:])
    raw = q.read_text()

    def val(c):
        return json.dumps(c["source"], indent=1, ensure_ascii=False).replace(
            "\n", "\n   "
        )

    changed = []
    for c, b in zip(
        json.loads(raw)["cells"], json.loads(p.read_bytes())["cells"], strict=True
    ):
        if c == b:
            continue
        if c["cell_type"] == "code":
            s, t = ["".join(z["source"]) for z in (c, b)]
            assert inputs(s) == inputs(t), (p, c["id"], set(inputs(s)) ^ set(inputs(t)))
            changed.append(c["id"])
        assert raw.count(val(c)) == 1, (p, c["id"])
        raw = raw.replace(val(c), val(b))
    assert raw.encode() == p.read_bytes(), p
    print(
        p.stem,
        "source only, raw outputs and untouched cells identical, model calls unchanged:",
        ",".join(changed),
    )
    total += len(changed)
print(total, "changed code cells")
