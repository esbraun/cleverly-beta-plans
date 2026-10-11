import pandas as pd
import cleverly; print(cleverly.__file__)
from tests.studies import multi_arm_mar_drtmle_properties as P
from tests.studies.evidence.seeds import stream_seed
from tests.studies.evidence.schema import reported_inference
from tests.studies import mar_arm_indexed_laws as laws
rows = pd.read_csv('tests/canonical/drtmle_mar_multi_arm/property-replicates.csv.gz', float_precision='round_trip')
cal = rows[rows.cell == 'ate__correctly_specified'].set_index('replicate')
for rep in range(8):
    seed = stream_seed(P.STUDY, "property_sample", "interval_calibration", "ate__correctly_specified", rep)
    frame = laws.sample(P.LAW, 2000, seed)
    a = P._fit(frame, "both_correct", simultaneous=True)[P.TARGET]
    b = P._fit(frame, "both_correct", simultaneous=False)[P.TARGET]
    sa = reported_inference(a)[0]; sb = reported_inference(b)[0]
    print(rep, float(a.psi) == cal.loc[rep, 'estimate'], sa == cal.loc[rep, 'std_error'], float(a.psi) == float(b.psi), sa == sb)
