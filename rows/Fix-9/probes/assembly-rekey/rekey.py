"""Copy the declared parts' checkpoints into the declared run's scratch under the driver's names.

A part runs outside the regeneration driver, so ``fit_properties`` files its keys under the
implementation ``"properties"`` (``<part>/properties/properties/<ident>.pkl.gz``).  The driver's
collector names the implementation ``"cleverly"``, and the file name is
``_digest((implementation, label, cell, replicate))``, so the driver looks for
``<scratch>/checkpoints/cleverly/properties/<ident'>.pkl.gz``.  Only the name differs: a part ran
with no collector, where every failure is fatal, so each part checkpoint is ``(value, None)``,
which this script checks, and that is what the driver would have written.

Run from the cleverly-tmle checkout at 58538bfa, with this file outside the tree:

    .venv/bin/python -I -c "import sys; sys.path.insert(0, '.'); sys.argv = ['rekey', '$WORK/parts/fix9-declared', '$SCRATCH']; exec(open('$WORK/rekey.py').read())"

It refuses unless all 20,200 part checkpoints are found and well formed.  A file already at a
target name (an earlier assembly attempt's own fit of the same key) is replaced by the part's.
"""
import gzip
import pickle
import shutil
import sys
from pathlib import Path

import tests.studies.mtp_density_tails_properties as m
from tests.studies.evidence.replication import PROPERTY_IMPLEMENTATION, _digest

parts, scratch = Path(sys.argv[1]), Path(sys.argv[2])
LABEL = "properties"
target = scratch / "checkpoints" / "cleverly" / LABEL
pairs: list[tuple[Path, Path]] = []
for part, (streams, replicates) in m.RUNNER_PARTS.items():
    keys = [
        k
        for k in m._payloads(m.FIT_SETS, None)
        if k[0][1] in streams and (replicates is None or k[0][3] in replicates)
    ]
    for k in keys:
        cell, rep = m.cell_of(k), m.replicate_of(k)
        old = parts / part / PROPERTY_IMPLEMENTATION / LABEL / f"{_digest((PROPERTY_IMPLEMENTATION, LABEL, cell, rep))}.pkl.gz"
        new = target / f"{_digest(('cleverly', LABEL, cell, rep))}.pkl.gz"
        pairs.append((old, new))
missing = [old for old, _ in pairs if not old.exists()]
assert len(pairs) == 20200, len(pairs)
assert not missing, f"{len(missing)} part checkpoints missing, first {missing[0]}"
for old, _ in pairs:
    with gzip.open(old, "rb") as handle:
        value = pickle.load(handle)
    assert isinstance(value, tuple) and len(value) == 2 and value[1] is None, old
target.mkdir(parents=True, exist_ok=True)
replaced = sum(new.exists() for _, new in pairs)
for old, new in pairs:
    shutil.copy2(old, new)
assert all(new.exists() for _, new in pairs)
print(f"copied {len(pairs)} part checkpoints to {target}; {replaced} replaced an earlier fit")
