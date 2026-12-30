"""Replay the seeded example and expose the public inference and warnings."""
from pathlib import Path

source = Path(__file__).with_name("partial_node.py").read_text()
exec(source.split("for cls")[0])
for cls in (LTMLE, SDR):
    for x in (d, d[d.wt > 0].reset_index(drop=True)):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            exec(source[source.index("r=cls"):source.index("; print")].replace("\n        ", "\n"))
            print(cls.__name__, len(x), e.psi, e.inference, e.plugin_std_error,
                  e.node is not None, e.support)
            print([(w.category.__name__,str(w.message)[:72]) for w in caught])
            print(str(r.summary())[980:1350])
