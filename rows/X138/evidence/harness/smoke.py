"""Single process, no files or queue, independent smoke seed namespace."""

import p02d_calibrate as h


class Connection:
    def __init__(self):
        self.pairs = iter(h.PAIRS)

    def recv(self):
        pair = next(self.pairs, None)
        if pair is None:
            return "quit", None
        t, m = pair
        spec = h.design_spec(
            t, "binary", 500, [12, 0, 0, 0], 0.5, stream_name="x138-isolated-mini"
        )
        return "fit", {"member": m, "task": t, "design": spec, "threads": [1]}

    def send(self, reply):
        status, r = reply
        assert status == "ok", r
        if r:
            v = r["fits"][0]
            print(
                "isolated",
                r["rows"],
                r["counts"],
                v["threads"],
                v["reps"],
                v["cpu_s"],
                v["wall_s"],
            )


h.worker_main(Connection(), None, 0.0)
