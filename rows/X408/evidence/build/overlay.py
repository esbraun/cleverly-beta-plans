import importlib.machinery
import re
from pathlib import Path

original = importlib.machinery.SourceFileLoader.get_code


def overlay(self, name):
    if name != "cleverly.longitudinal.estimator":
        return original(self, name)
    src = self.get_source(name).splitlines(True)
    diff = Path(__file__).with_name("table.patch").read_text().split("diff --git ")[1]
    hunks = re.split(r"^@@ -([0-9]+),[0-9]+ .*?\n", diff, flags=re.M)
    assert len(hunks) > 1
    for pos, body in reversed(list(zip(hunks[1::2], hunks[2::2]))):
        i = int(pos) - 1
        a = [s[1:] for s in body.splitlines(True) if s[0] in " -"]
        b = [s[1:] for s in body.splitlines(True) if s[0] in " +"]
        assert src[i : i + len(a)] == a
        src[i : i + len(a)] = b
    return compile("".join(src), self.path, "exec")
