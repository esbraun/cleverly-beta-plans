"""Compare clean synthetic observations without random draws in separate interpreters."""
import gzip
import pickle
import tempfile
import warnings
from pathlib import Path
from tests.studies.evidence import replication as core, properties

with warnings.catch_warnings(record=True) as caught, tempfile.TemporaryDirectory() as d:
    core.Parallel=lambda **kw:lambda source:(f(*a,**k) for f,a,k in source)
    def fit(key,draw):
        if key==2:
            raise FloatingPointError("singular")
        return key, "experimental", "influence_curve"
    def loop():
        return core.fit_replicates(range(5),fit,n_jobs=1,label="fit",implementation="fixture",cell_of=lambda t:"a",replicate_of=int,checkpoint=Path(d))
    for result in [loop(),loop()]:
        print(result.fitted,result.failures.to_dict("records"),result.reused)
    for p in sorted(Path(d).rglob("*.gz")):
        print(p.name,gzip.decompress(p.read_bytes()).hex())
    for flags in ([True,False],[1,0],[1.,0.]):
        summary=properties.cell_summary([1.,2.],[1.,1.],[.1,.2],flags,flags,n=10,alpha=.05)
        print(pickle.dumps(summary).hex())
    print([(w.category.__name__,str(w.message)) for w in caught])
