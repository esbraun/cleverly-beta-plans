import warnings, traceback
warnings.simplefilter("ignore")
from tests.studies import parametric_gformula_properties as p
from tests.studies import canonical_parametric_gformula as s
from tests.studies.evidence.seeds import stream_seed
for fs, r in (("shared_g1", 44), ("paired_g1", 207)):
    frame = p.draw("G1", 2000, stream_seed(p.STUDY, "design_pilot", fs, r))
    for m in ("nice", "ice", "ltmle", "ipsi"):
        try:
            s.fit(m, "G1", frame, seed=1)
            print(fs, r, m, "ok")
        except Exception as e:
            tb = traceback.extract_tb(e.__traceback__)
            print(fs, r, m, "FAIL", type(e).__name__, str(e)[:80], [f"{t.name}:{t.lineno}" for t in tb[-6:]])
