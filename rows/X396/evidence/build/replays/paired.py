from pathlib import Path
import cleverly
assert Path(cleverly.__file__).resolve().is_relative_to(Path("tmle/src").resolve())
import sys

from replay import pair, run

for i in range(int(sys.argv[1])):
    for name in pair.STUDY.scenarios:
        if "pd_known_regimes" in name:
            n = pair.STUDY.n_of(name)
            frame, _ = pair.draw_scenario(name, n, i)
            run(
                pair.STUDY,
                name,
                i,
                lambda: pair.fit_scenario(name, frame, n, i)[0],
                True,
            )
