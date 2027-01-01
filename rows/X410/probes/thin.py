"""Fresh diagnostic draws only. Compare cuts on the same fitted inputs."""
from cuts import nv, original, apart, gaps, np
from tests.studies import thin_node_supplement as study
from time import process_time

base = nv.cell_reach
def compare(*args, **kw):
    try:
        values = []
        for method in (original,gaps,apart):
            nv._significant = method
            values.append(base(*args, **kw))
        calls.append(values)
        return values[0]
    finally:
        nv._significant = original

nv.cell_reach = compare
for j,cell in enumerate(study.CELLS.values()):
    start = process_time()
    calls = []
    for k in range(3):
        rng = np.random.default_rng([10410029,8157,j+1,k+1])
        study.fit(cell,study.draw(cell,rng))
    d = np.array(calls).reshape(-1,3)
    print(cell.name,len(d),*(np.count_nonzero(abs(d[:,i]-d[:,0])>1e-12)
          for i in (1,2)),round(process_time()-start,3),flush=True)
