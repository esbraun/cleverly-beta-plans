import time
from tests.studies import clustered_crossfit_ltmle_properties as P
t=time.time()
rows = P.generate_property_rows(n_jobs=1, budget=2)
print(time.time()-t)
print(rows.groupby(["property","cell"]).size())
print(rows[["cell","truth","estimate","std_error"]].head(12))
