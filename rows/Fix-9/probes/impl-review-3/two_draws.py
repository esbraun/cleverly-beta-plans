import importlib.util, sys
from cleverly.learners import density as new
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_pilot as pilot, mtp_density_tails_fits as fits
S = "/tmp/claude-0/-home-user/57f9befc-800a-5908-bb6c-e39c6dfb5d8b/scratchpad"
spec = importlib.util.spec_from_file_location("cleverly.learners._old", f"{S}/old/src/cleverly/learners/density.py")
old = importlib.util.module_from_spec(spec); old.__package__ = "cleverly.learners"; sys.modules[spec.name] = old; spec.loader.exec_module(old)
sh = new._refine
for label, r in (("classifier_C_n20000", 4), ("ic_gap_C_n20000", 25)):
    a = law.draw("C", 20_000, pilot.seed(label, r))["A"].to_numpy()
    out = []
    for ref in (old._refine, sh):
        new._refine = ref
        out.append((fits.warns(a), fits.warns_gap_disabled(a), fits.warns_eager(a), [ (c.lower, c.rows) for c in new.isolated_dose_clusters(a, min_rows=1)]))
        new._refine = sh
    print(label, r, out)
