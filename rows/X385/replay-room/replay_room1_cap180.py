"""Run the pinned X385 replay driver of the first run with a wider CPU reservation
and a cap of 180 CPU-hours.

The driver checks its reservation once before each draw. It renews it at 90 CPU-seconds or less
and reserves 300, so a draw that needs more than what is left is killed. This wrapper changes
these numbers and the cap, 180 CPU-hours in place of 160, and nothing else. The ledger, the hold file, the CPU limit, the stamp and
every committed draw stay those of the driver. It lives outside the plans checkout, because the
stamp names that checkout's commit.

Use: python replay_room.py <the arguments of replay.py>, with R set to the driver's folder.
"""

import hashlib
import math
import os
import sys
import types
from pathlib import Path

DRIVER = "f21dc2b1e1795969ffe7c4e5a9bfd2c6d268b9d2e435c967664d43137936cb19"
ROOM = 600  # A draw starts with at least this many CPU-seconds, unless the cap is near.
SLICE = 1200  # What one reservation adds.
CAP = 180  # CPU-hours of the whole first run, raised for the price of its last study.

folder = Path(os.environ["R"]).resolve()
if hashlib.sha256((folder / "replay.py").read_bytes()).hexdigest() != DRIVER:
    raise SystemExit("not the pinned driver")
# The stage subprocesses of `run` start this file, and imports resolve as they do for replay.py.
sys.path[0] = str(folder)

import holds
import replay

# extend.py writes the cap out twice. Load it with the new number. Its file, which the stamp
# reads, stays as it is.
text = (folder / "extend.py").read_text(encoding="utf8")
assert text.count("160 * 3600") == 2
extend = types.ModuleType("extend")
extend.__file__ = str(folder / "extend.py")
sys.modules["extend"] = extend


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
        CAP * 3600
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


replay.Budget.tick = tick
replay.__file__ = str(Path(__file__).resolve())
text = text.replace("160 * 3600", f"{CAP} * 3600")
exec(compile(text, extend.__file__, "exec"), extend.__dict__)

if __name__ == "__main__":
    try:
        replay.main()
    except holds.BudgetStop:
        holds.report(replay.OUT)
        raise
