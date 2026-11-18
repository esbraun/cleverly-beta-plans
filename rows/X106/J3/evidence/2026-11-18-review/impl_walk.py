import dataclasses
import numpy as np
def walk(obj, h):
    if isinstance(obj, np.ndarray):
        h.update(str(obj.dtype).encode() + str(obj.shape).encode())
        h.update(np.ascontiguousarray(obj).tobytes())
    elif dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        h.update(type(obj).__name__.encode())
        for f in dataclasses.fields(obj):
            h.update(f.name.encode())
            walk(getattr(obj, f.name), h)
    elif isinstance(obj, dict):
        for k in obj:
            h.update(repr(k).encode())
            walk(obj[k], h)
    elif isinstance(obj, (list, tuple)):
        h.update(b"[")
        for x in obj:
            walk(x, h)
        h.update(b"]")
    elif isinstance(obj, (float, np.floating)):
        h.update(np.float64(obj).tobytes())
    else:
        h.update(repr(obj).encode())


