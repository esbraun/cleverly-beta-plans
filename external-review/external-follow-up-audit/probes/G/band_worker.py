"""Single released packet, using the R supervisor's isolated groups and live backups."""
import os
from pathlib import Path
import re
import sys
import time

from band_pilot_watch import KIB_GIB, tree, available
from band_windows import packet, folder, phase_counts

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "briefs"))
import R_worker as supervisor


class Guard(supervisor.Worker):
    def check(self):
        super().check()
        now = time.monotonic()
        if now >= self.deadline - 45:
            raise supervisor.Hold(124, "worker deadline")
        if now >= self.next_sample:
            free, rss = available(), tree()
            self.next_sample = now + .4
            self.max_rss = max(self.max_rss, rss)
            self.min_free = min(self.min_free, free)
            if free <= 3*KIB_GIB or rss >= self.ceiling:
                raise supervisor.Hold(77, "memory guard")
            if now >= self.next_log:
                print("tree_peak_KiB", self.max_rss, "available_min_KiB", self.min_free, flush=True)
                self.next_log = now + 30


def main(root, elapsed, job, sha, cell, start, stop, endpoints, lock="-", origin=None):
    match = re.fullmatch(r"rmain-gband-(primary|confirmation)-[a-z0-9][a-z0-9-]*", job)
    if not match or "R_RESTORE" in os.environ or "R_RESTORE_SHA256" in os.environ:
        raise ValueError("use a released job and committed inputs")
    phase = match[1]
    begin, end = int(start), int(stop)
    packet(phase, cell, begin, end, endpoints, lock)
    if origin is None:
        origin = sha
    if not re.fullmatch("[0-9a-f]{40}", origin):
        raise ValueError("invalid original freeze")
    supervisor.DRIVER = "probes/G/band_main.py"
    supervisor.OUT = folder(phase, cell) / job
    supervisor.SIZES = {cell.lower(): phase_counts(phase)[0]}
    supervisor.CAP = dict(fit=2670, verify=180, restore=180, summary=180)
    os.environ.update(G_BAND_JOB=job, G_BAND_PHASE=phase, G_BAND_ENDPOINTS=endpoints,
                      G_BAND_LOCK=lock, G_BAND_ORIGIN=origin, G_BAND_ROOT=root)
    worker = Guard(root, elapsed, job, sha, 3600, 1, f"{cell.lower()}:{begin}:{end}")
    # Consolidate the validated assignment into a single fit and one fresh verification.
    worker.plan = [("fit", cell.lower(), begin, end)]
    worker.deadline -= 300
    worker.next_sample = worker.next_log = worker.max_rss = 0
    worker.min_free = available()
    if worker.min_free < 26*KIB_GIB:
        raise ValueError("insufficient starting memory")
    worker.ceiling = min(24*KIB_GIB, worker.min_free - 2*KIB_GIB)
    print("setup_s", elapsed, "initial_KiB", worker.min_free, "ceiling_KiB", worker.ceiling, flush=True)
    status = worker.run()
    print("tree_peak_KiB", worker.max_rss, "available_min_KiB", worker.min_free, flush=True)
    return status


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
