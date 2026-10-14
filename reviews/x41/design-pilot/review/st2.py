import warnings; warnings.simplefilter("ignore")
from tests.studies import sequential_baselines_properties as p
from tests.studies import canonical_sequential_baselines as s
f=p.draw("G",2000,123)
r=s.fit("hajek","G",f); print(r.inference_status)
r=s.fit("hajek","G",f,mechanism=s.FixedMechanismGLM()); print(r.inference_status)
f=p.draw("D2C",8000,123); print(s.fit("ice","D2C",f).inference_status)
