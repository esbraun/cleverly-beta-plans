"""The digest of child.py, importable by replay.py."""
import dataclasses, hashlib
import numpy as np

NEW_FIELDS = {"target_solves", "candidate_pairs"}


def feed(h, v, seen=None):
    """Hash ``v`` with no depth cutoff; an object with no data form is refused."""
    seen = set() if seen is None else seen
    if isinstance(v, np.ndarray):
        h.update(f"{v.dtype}{v.shape}".encode())
        h.update(np.ascontiguousarray(v).tobytes() if v.dtype != object else repr(v.tolist()).encode())
        return
    if isinstance(v, (int, float, str, bool, bytes, type(None), np.generic)):
        h.update(repr(v).encode()); return
    if id(v) in seen:
        h.update(b"<cycle>"); return
    seen = seen | {id(v)}
    if dataclasses.is_dataclass(v) and not isinstance(v, type):
        h.update(type(v).__name__.encode())
        for f in dataclasses.fields(v):
            if f.name in NEW_FIELDS:
                continue
            h.update(f.name.encode()); feed(h, getattr(v, f.name), seen)
    elif isinstance(v, dict):
        for k in sorted(v, key=repr):
            h.update(repr(k).encode()); feed(h, v[k], seen)
    elif isinstance(v, (list, tuple, frozenset, set)):
        items = sorted(v, key=repr) if isinstance(v, (set, frozenset)) else v
        h.update(f"{type(v).__name__}{len(v)}".encode())
        for x in items:
            feed(h, x, seen)
    elif hasattr(v, "__dict__") and not callable(v):
        h.update(type(v).__name__.encode()); feed(h, vars(v), seen)
    elif hasattr(v, "__slots__"):
        h.update(type(v).__name__.encode())
        feed(h, {s: getattr(v, s, None) for s in v.__slots__}, seen)
    elif "0x" not in repr(v):
        h.update(repr(v).encode())
    else:
        raise TypeError(f"no data form to hash for {type(v).__name__}")


def sha(v):
    h = hashlib.sha256(); feed(h, v); return h.hexdigest()
