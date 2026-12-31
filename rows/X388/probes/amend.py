"""Run the review trials against the checkout, applying simpler.patch only in memory."""
from pathlib import Path
import importlib.machinery as im
import re
import runpy
import sys
import time

review = Path(__file__).resolve().parents[1] / "independent-review"
original = im.SourceFileLoader.get_code
patches = {}
for part in (review / "simpler.patch").read_text().split("diff --git ")[1:]:
    path = part.split()[0][6:]
    patches[path[:-3].replace("/", ".")] = re.split(r"^@@ .*?@@.*?\n", part, flags=re.M)[1:]


def patched(loader, name):
    if name not in patches:
        return original(loader, name)
    source = Path(loader.path).read_text(encoding="utf8")
    for hunk in patches[name]:
        lines = hunk.splitlines(keepends=True)
        old, new = ("".join(x[1:] for x in lines if x[0] != skip) for skip in "+-")
        assert source.count(old) == 1, (name, old[:60])
        source = source.replace(old, new)
    return compile(source, loader.path, "exec")


if __name__ == "__main__":
    if sys.argv[1] == "simple":
        im.SourceFileLoader.get_code = patched
    for script in sys.argv[2:]:
        start = time.process_time()
        path = review / (script + ".py")
        if not path.exists():
            path = Path(__file__).with_name(script + ".py")
        runpy.run_path(str(path), run_name="__main__")
        print(script, "CPU", round(time.process_time() - start, 3), flush=True)
