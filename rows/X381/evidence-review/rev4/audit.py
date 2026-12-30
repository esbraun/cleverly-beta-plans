from statistics import NormalDist
from pathlib import Path
N=NormalDist().cdf
print('pass with PV=.021 and SE(V)=.005',N((.01-.021)/.005)-N((-.01-.021)/.005))
print('Gaussian loss length',2*(N(1.96)-N(.99*1.96)),'shift',2*N(1.96)-N(1.96-.02)-N(1.96+.02))
p=Path('plans/rows/X381/probes/fifth')
for run in ['first','second','third']:
 lines=(p/(run+'_run.txt')).read_text().splitlines()
 for n,line in enumerate(lines,1):
  if 'beyond' in line or ('rare events, log ratio' in line and '40' in line) or ('cross term' in line and '40' in line):print(run,n,line)
print('matched rank',1952-130-6)
