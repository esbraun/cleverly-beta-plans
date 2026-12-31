from pathlib import Path
import sys, cleverly, runpy, subprocess

assert Path(cleverly.__file__).resolve() == Path.cwd() / "src/cleverly/__init__.py"
print("tmle/src/cleverly/__init__.py")
paths = subprocess.check_output(
    ["git", "diff", "--name-only", "--", "docs"], text=True
).splitlines()
for page in paths:
    print(page)
    sys.argv = ["tests.prose", "--path", page]
    try:
        runpy.run_module("tests.prose", run_name="__main__")
    except SystemExit as e:
        assert not e.code
