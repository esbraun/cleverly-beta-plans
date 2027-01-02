"""Exercise the edited fitted fixtures against the checkout on the import path."""

import runpy, inspect, warnings, hashlib
import numpy as np
import json

ns = runpy.run_path("../tmle/tests/unit/test_constant_level.py")


def read(name, *args):
    func = ns["test_" + name]
    source = inspect.getsource(func)
    src = source[source.index("def test_") :].split("    assert ")[0]
    exec(src + "    return result\n", ns)
    with warnings.catch_warnings(record=True) as alerts:
        warnings.simplefilter("always")
        r = ns["test_" + name](*args)
    ns["test_" + name] = func

    def digest(value):
        return hashlib.sha256(value).hexdigest()

    records = {}
    for k, e in r.estimates.items():
        numbers = np.asarray([e.psi, e.variance]).tobytes()
        ci = np.asarray(e.ci).tobytes() if e.supplies_inference else b""
        records[k] = [
            e.inference,
            e.supplies_inference,
            digest(numbers),
            ci.hex(),
            str(e.support),
        ]
    print(
        json.dumps(
            [
                name,
                args,
                records,
                digest(
                    str(
                        [(x.category.__name__, str(x.message)) for x in alerts]
                    ).encode()
                ),
            ]
        )
    )


for i in range(13):
    for s in [0.0, 1e-15, 1e-12]:
        read("part_scale", i, s)
read("part_scale", 0, 0.01)
for i in range(3):
    read("rare_claims", i)
read("single_precision_lines")
