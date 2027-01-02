"""Re-use the reader probes with combined options on both visit orders."""

import readers

for name in ("tilt", "early", "late", "many", "survival", "known"):
    for mode in ("cluster", "weight", "boot", "censor", "repeats", "strata"):
        if name == "survival" and mode == "censor":
            continue
        print(name, mode)
        try:
            readers.run(name, mode=mode)
        except Exception as e:
            print(type(e).__name__, str(e)[:140])
for mode in ("sample", "target"):
    print("known", mode)
    readers.run("known", mode=mode)
