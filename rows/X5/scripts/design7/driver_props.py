"""Run the driver's property phase (post-fit) on the smoke's 2-draw property rows.

The run driver skips the property phase on a smoke; this probe lets it run by setting the
primary count to the smoke's, and substitutes the committed smoke rows for the property fits.
"""
import sys, warnings
from pathlib import Path
import pandas as pd
warnings.simplefilter("ignore")
from tests.canonical import regenerate
from tests.canonical.mediation_static import regenerate as entry
from tests.studies import mediation_static as study, mediation_static_properties as props

smoke_rows = pd.read_parquet(sys.argv[1])
study.PRIMARY_REPLICATES = 2
props.generate_property_rows = lambda **_: smoke_rows.copy()
out, cache = Path(sys.argv[2]), Path(sys.argv[3])
sys.argv = ["regenerate", "--replicates", "2", "--output", str(out), "--cache", str(cache),
            "--jobs", "2", "--allow-failures"]
regenerate.main(study, props, here=Path(entry.__file__).resolve().parent, reference=entry.REFERENCE)
print("files", sorted(p.name for p in out.iterdir()))
