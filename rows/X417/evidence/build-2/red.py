import runpy

t = runpy.run_path("../tmle/tests/unit/test_constant_level.py")
for name, args in (
    [("single_precision_lines", ())]
    + [
        ("bridge", (extra, scale, 0.99))
        for extra in (True, False)
        for scale in (1, 1e6)
    ]
    + [("small_loading", ())]
):
    try:
        t["test_" + name](*args)
    except AssertionError:
        print(name, args, "red")
    else:
        raise AssertionError(name)
