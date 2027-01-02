from pathlib import Path
a,b=Path("base/src"),Path("tmle/src")
def paths(root):
    return {p.relative_to(root) for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
assert paths(a)==paths(b)
for p in paths(a):
    assert (a/p).read_bytes()==(b/p).read_bytes(),p
print(len(paths(a)), "source files byte-identical")
