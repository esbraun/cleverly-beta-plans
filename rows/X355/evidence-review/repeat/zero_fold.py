"""A fold with units and no weight: who meets it, and what it raises."""
import traceback
from fold_common import *
def tryit(label, f):
    try:
        r = f(); e = next(iter(r.estimates.values()))
        print(f"{label}: psi {e.psi:.4f} se {e.std_error:.4f} {e.inference}")
    except Exception as x:
        tb = traceback.extract_tb(x.__traceback__)
        own = [t for t in tb if "/cleverly/" in t.filename][-1]
        print(f"{label}: {type(x).__name__}: {str(x)[:150]!r} at {own.filename.split('/')[-1]}:{own.lineno}")
frame = law(); frame["id"] = np.arange(len(frame)) % 10

owner = np.arange(len(frame)) % 3
for route in (LTMLE, SDR):
    frame["weight"] = np.where(owner == 1, 0., 1.)
    tryit(f"{route.__name__} planted fold", lambda: fit(route, frame, (.1, .3, .6), owner=owner, at=at(0, 1)))
    # the shipped splitter, clusters, one or a few of ten clusters without weight
    for dead in (1, 3):
        for V in (10, 5):
            frame["weight"] = np.where(frame.id < dead, 0., 1.)
            bad = 0; kinds = set()
            for s in range(20):
                try: fit(route, frame, (.3,) * V, at=at(0, 1), id="id", random_state=s)
                except Exception as x: bad += 1; kinds.add(type(x).__name__)
            print(route.__name__, f"{dead} of 10 clusters without weight, {V} folds: {bad} of 20 stop", kinds)
    # an ordinary policy on the same data
    frame["weight"] = np.where(owner == 1, 0., 1.)
