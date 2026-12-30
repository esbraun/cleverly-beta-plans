"""Load the changed Python modules streamed by replay.ps1 before any library import."""
import importlib.abc
import importlib.util
import json
import sys
from pathlib import Path

rev = sys.argv[1] if len(sys.argv) > 1 else "head"


class Source(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def find_spec(self, name, *args):
        if name in changed:
            return importlib.util.spec_from_loader(name, self)

    def exec_module(self, module):
        path, source = changed[module.__name__]
        module.__file__ = str(Path("tmle") / path)
        exec(compile(source, path, "exec"), vars(module))


if rev != "head":
    changed = {f[4:-3].replace("/", "."): (f, s) for f, s in json.load(sys.stdin).items()}
    sys.meta_path.insert(0, Source())
