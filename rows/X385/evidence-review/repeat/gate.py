from tests.studies.evidence.simultaneous import joint_coverage_rows
exec(open("scratch/band.py").read())
try:
 joint_coverage_rows(r,{k:0. for k in r.estimates},tuple(r.estimates),label="check",replicate=1,n=n,requested=1,pointwise_critical=1.96)
except Exception as e:
 print(type(e).__name__,str(e))

