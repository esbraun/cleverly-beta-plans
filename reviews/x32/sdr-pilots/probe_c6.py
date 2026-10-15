import sys, json, warnings
warnings.filterwarnings("ignore")
from tests.studies import sdr_repeated_properties as P
from tests.studies import ltmle_repeated_law as law
from tests.studies.canonical_ltmle_repeated import GATED_LABELS, label_estimand
from tests.studies.evidence.properties import reported_inference
n=int(sys.argv[1]); a=int(sys.argv[2]); b=int(sys.argv[3]); out=sys.argv[4]
with open(out,"a") as fh:
    for r in range(a,b):
        frame = law.CONTINUOUS.sample(n, 700_000 + 7919*r + n)
        res = P.fit(frame, "continuous")
        for name in GATED_LABELS:
            est = res[label_estimand(name)]; se,_,_ = reported_inference(est)
            fh.write(json.dumps(dict(n=n,r=r,kind="sdr_c6",label=name,est=float(est.psi),se=float(se)))+"\n")
        fh.flush()
