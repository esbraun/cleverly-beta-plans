import sys
sys.path[:0]=['.']
from tests.studies import mtp_density_tails_pilot as p, mtp_density_tails_fits as fits, mtp_density_tails_properties as prop
rows=p.load(); label=sys.argv[1]
for r in range(int(sys.argv[2])):
    kind, case, n, _ = p.PILOTS[label]
    frame = fits.law.draw(fits.law_of(case), n, p.seed(label, r))
    f = fits.fit_classifier(case, frame); h=prop.CRITICAL*f.std_error; t=fits.truth(case)
    old=int(rows.loc[(rows.label==label)&(rows.replicate==r),'covered'].iloc[0])
    print(label,r,f"low {(f.estimate-f.ci[0])/h:.4f} high {(f.ci[1]-f.estimate)/h:.4f} cov {int(f.ci[0]<=t<=f.ci[1])} old {old}",flush=True)
