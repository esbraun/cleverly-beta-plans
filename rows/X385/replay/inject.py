"""Intercept imports in a fresh rule-on interpreter. No file in BASE is written."""

import re
import sys
from importlib import machinery
from pathlib import Path


def changes_by_module():
    changes = {}
    for part in (
        Path(__file__)
        .with_name("injection.diff")
        .read_text(encoding="utf8")
        .split("diff --git ")[1:]
    ):
        path = part.split()[0][2:]
        name = path.removeprefix("src/")[:-3].replace("/", ".")
        changes[name] = re.split(r"(?m)^@@ -(\d+)(?:,\d+)? \+[^\n]+\n", part)[1:]

    return changes


def apply(source, hunks):
    source = source.splitlines(True)
    for start, body in reversed(list(zip(hunks[::2], hunks[1::2], strict=True))):
        i = int(start) - 1
        before = [s[1:] for s in body.splitlines(True) if s[0] in " -"]
        after = [s[1:] for s in body.splitlines(True) if s[0] in " +"]
        assert source[i : i + len(before)] == before, (i, before[:1])
        source[i : i + len(before)] = after
    return "".join(source)


def install():
    changes = changes_by_module()
    assert not changes.keys() & sys.modules.keys()

    class Loader(machinery.SourceFileLoader):
        def get_code(self, fullname):
            source = Path(self.path).read_text(encoding="utf8")
            return compile(apply(source, changes[fullname]), self.path, "exec")

    class Finder:
        def find_spec(self, fullname, path, target=None):
            if fullname in changes:
                spec = machinery.PathFinder.find_spec(fullname, path)
                spec.loader = Loader(fullname, spec.origin)
                return spec

    sys.meta_path.insert(0, Finder())


flags = []
availability = []
reads = []


def observe(on):
    from cleverly.inference.influence import ParameterEstimate

    original = ParameterEstimate.__post_init__

    def init(self):
        original(self)
        availability.append((self.inference, bool(self.supplies_inference)))

    ParameterEstimate.__post_init__ = init
    interval = ParameterEstimate.plugin_interval.fget

    def limits(self):
        df = None if self.reference_df is None else float(self.reference_df)
        reads.append((self.name, self.inference, bool(self.supplies_inference), df))
        return interval(self)

    ParameterEstimate.plugin_interval = property(limits)
    if not on:
        return
    from importlib import import_module

    import cleverly.longitudinal.estimator as e

    t = import_module("cleverly.estimators.tmle")
    ip = import_module("cleverly.estimators.iptw")
    import cleverly._model_scope as scope

    details = e._level_details
    arms = t._arms_read_by_code
    support = scope._row_support

    def levels(*a, **kw):
        hits = details(*a, **kw)
        flags.extend(hits)
        return hits

    def codes(*a, **kw):
        value = arms(*a, **kw)
        for hits in (kw.get("hits") or {}).values():
            flags.extend(map(str, hits))
        return value

    def load(*a, **kw):
        value = support(*a, **kw)
        if value[-1].any():
            flags.append("unresolved coefficient")
        return value

    e._level_details = levels
    scope._row_support = load
    t._arms_read_by_code = ip._arms_read_by_code = codes
