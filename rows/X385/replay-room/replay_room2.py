"""Run the pinned X385 replay driver with a wider CPU reservation and a cap of 150 CPU-hours.

The driver checks its reservation once before each draw. It renews it at 90 CPU-seconds or less
and reserves 300, so a draw that needs more than what is left is killed. This wrapper changes
these numbers and the cap, 150 CPU-hours in place of 110, and nothing else. The ledger, the hold
file, the CPU limit, the stamp and every committed draw stay those of the driver. It lives outside the plans checkout, because the
stamp names that checkout's commit.

Use: python replay_room.py <the arguments of replay.py>, with R set to the driver's folder.
"""

import hashlib
import math
import os
import sys
from pathlib import Path

DRIVER = "1eed7a153dfb6574a7d01500119cad9b242d88f0024031544885539336a330e2"
ROOM = 600  # A draw starts with at least this many CPU-seconds, unless the cap is near.
SLICE = 1200  # What one reservation adds.
CAP = 150  # CPU-hours of the whole second run, raised for the measured price of a draw.

folder = Path(os.environ["R"]).resolve()
if hashlib.sha256((folder / "replay.py").read_bytes()).hexdigest() != DRIVER:
    raise SystemExit("not the pinned driver")
# The stage subprocesses of `run` start this file, and imports resolve as they do for replay.py.
sys.path[0] = str(folder)

import holds
import replay


def tick(self, finish=False):
    """``replay.Budget.tick`` that renews at ``ROOM``, not 90, and adds ``SLICE``, not 300.

    The refusal at the cap keeps the driver's 90, which ``extend`` also counts on.
    """
    import resource

    now = replay.time.process_time()
    if not finish and (replay.OUT / "STOP").exists():
        raise holds.BudgetStop("review hold")
    if not finish and self.limit - now > ROOM:
        return
    self.db.execute("begin immediate")
    left = (
        replay.cap()
        - (self.db.execute("select sum(n) from cpu").fetchone()[0] or 0)
        + self.limit
    )
    n = now if finish else min(math.floor(left), math.ceil(now) + SLICE)
    if not finish and (n - now < 90 or (replay.OUT / "STOP").exists()):
        self.db.rollback()
        (replay.OUT / "STOP").write_text("CPU budget or review hold\n")
        raise holds.BudgetStop("STOP budget or review hold")
    self.db.execute("insert into cpu values(?)", (n - self.limit,))
    self.db.commit()
    self.limit = n
    if not finish:
        resource.setrlimit(resource.RLIMIT_CPU, (n - 1, resource.RLIM_INFINITY))


def cap():
    return CAP * 3600


replay.cap = cap
replay.Budget.tick = tick
replay.__file__ = str(Path(__file__).resolve())

if __name__ == "__main__":
    try:
        replay.main()
    except holds.BudgetStop:
        holds.report(replay.OUT)
        raise
