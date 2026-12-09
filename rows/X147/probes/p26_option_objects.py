"""C7: field names and defaults across the methods.py option objects and the method classes."""
import dataclasses, collections
import cleverly as cv, cleverly.methods as M
classes = [getattr(cv, n) for n in dir(cv) if n.endswith("Method") and isinstance(getattr(cv, n), type)]
groups = [getattr(cv, n) for n in ("CrossFitting", "Inference", "ModelSpec", "Runtime", "Repeated", "Targeting", "RieszTargeting") if hasattr(cv, n)]
fields = collections.defaultdict(dict)
for c in classes + groups:
    if dataclasses.is_dataclass(c):
        for f in dataclasses.fields(c):
            if f.init:
                d = f.default if f.default is not dataclasses.MISSING else (f"factory:{f.default_factory.__name__}" if f.default_factory is not dataclasses.MISSING else "REQUIRED")
                fields[f.name][c.__name__] = repr(d)[:40]
for name, by in sorted(fields.items()):
    vals = set(by.values())
    if len(by) > 1 and len(vals) > 1:
        print(f"{name}: {by}")
print("shortcuts:", sorted(getattr(M, "SHORTCUTS", {}))[:80])
