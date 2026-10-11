"""F1: time one draw of every fit set and the band; declared == published at budget 2."""
import sys, time, warnings
from pathlib import Path
WT = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-f1")
sys.path.insert(0, str(WT)); sys.path.insert(0, str(WT / "src"))
import cleverly
assert "beta-f1" in cleverly.__file__
warnings.simplefilter("ignore")
from tests.studies import stochastic_categorical_ltmle_properties as props
from tests.studies import canonical_stochastic_categorical_ltmle as study
for family, label, configuration, n, replicates, law_name in props.FIT_SETS:
    start = time.perf_counter()
    rows = props._fit_set_rows((family, label, configuration, 0, n, replicates, law_name))
    seconds = time.perf_counter() - start
    print(f"{family}/{label}: {seconds:.2f}s x {replicates} = {seconds*replicates:.0f} cpu-s", [ (r['cell'], round(r['estimate'],4)) for r in rows])
start = time.perf_counter()
rows = props._band_rows((0, props.BAND_REPLICATES))
print(f"band: {time.perf_counter()-start:.2f}s", rows[0]["estimate"], rows[0]["covered"], rows[1]["covered"])
rows = props.generate_property_rows(n_jobs=1, budget=2)
declared = {(c.property, c.cell) for c in props.declared_cells()}
published = {tuple(k) for k in rows.groupby(["property", "cell"]).groups}
print("declared == published", declared == published, sorted(declared ^ published))
summary = props.summarize_properties(rows)
cells = {(r.property, r.cell) for r in summary.itertuples()}
want = {(f, c) for f, cs in study.STUDY.property_cells.items() for c in cs}
print("summary == property_cells", cells == want, sorted(cells ^ want))
