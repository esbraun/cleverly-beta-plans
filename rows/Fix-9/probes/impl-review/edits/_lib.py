import sys
def sub(path, old, new, count=1):
    p = "/tmp/claude-0/fix9-ir/wt/" + path
    s = open(p).read()
    n = s.count(old)
    assert n == count, f"{path}: found {n} of {old!r}"
    open(p, "w").write(s.replace(old, new))
D = "src/cleverly/learners/density.py"
