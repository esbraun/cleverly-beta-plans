from pathlib import Path
import cleverly
print(Path(cleverly.__file__).resolve().relative_to(Path.cwd() / "src").as_posix())
import subprocess
from unittest.mock import patch
from cleverly.longitudinal import estimator
from cleverly.learners.crossfit import Folds
from cleverly.longitudinal.sequential import scored_rows
source = subprocess.check_output([
    "git", "show", "f502a4526fe10417bea70ea606877b373c987405:src/cleverly/longitudinal/estimator.py"
], encoding="utf8")
scope = dict(vars(estimator))
exec("from __future__ import annotations\n" + source[source.index("def _observed_course("):source.index("def _level_details(")], scope)
fixture = (Path(__file__).parents[1] / "repair/mixed.py").read_text().split('if __name__')[0]
fixture = fixture.replace("    node =", '    d.loc[owner == 0, "A"] = 1\n    node =')
fixture = fixture.replace("Shift(0.0, cap=None)", "0")
exec(fixture)
owner = np.arange(400) % 5
from cleverly.longitudinal import SDR
rows = []
for version in (scope["_observed_course"], estimator._observed_course):
    with patch.object(estimator, "_observed_course", version), patch.object(
        LTMLE, "_folds", return_value=Folds(owner, 5)
    ):
        with patch.object(SDR, "_folds", return_value=Folds(owner, 5)):
            try:
                r = run(True, False)
            except ValueError as error:
                print("LTMLE", error)
                assert "no observed outcomes" in str(error)
            r = type(run)(run.__code__, dict(globals(), LTMLE=SDR))(True, False)
        fit = next(iter(r.fits.values()))
        scored = scored_rows(r.data, fit)
        counts = np.bincount(owner[scored], minlength=5)
        e = r.estimate
        print(counts, e.psi, e.plugin_std_error, e.inference)
        assert counts[0] == 0 and min(counts[1:]) > 0
        rows.append((counts.tolist(), e.psi, e.plugin_std_error, e.inference))
assert rows[0] == rows[1]
print("PASS")
