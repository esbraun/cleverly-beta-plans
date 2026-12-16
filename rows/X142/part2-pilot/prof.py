"""X156: cProfile of a point MTP fit on the density route (default bins) at 10k x 100, L0 learners.
Run from anywhere: python profile_density_10k.py > profile_density_10k.txt (plans repo; cleverly 4e57880a)."""
import sys, warnings, cProfile, pstats; warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06")
from harness import data, learners as L
import cleverly
from cleverly.interventions import Shift
f,t=data.make('point',n=int(sys.argv[1]),p=100,treatment='continuous',outcome='binary',seed=0,n_truth=2000)
s=cleverly.CausalStudy(f,design=cleverly.PointTreatment(**t.design))
e=s.identify(cleverly.ModifiedTreatmentPolicy([Shift(0.5,cap=None)]))
kw=dict(outcome_learner=L.l0("classification"),treatment_learner=L.l0("classification"),ratio="density",density_bins=int(sys.argv[2]))
cProfile.run("e.estimate(**kw)", "/tmp/x156/prof.out")
p=pstats.Stats("/tmp/x156/prof.out"); p.sort_stats("cumulative").print_stats(40)
