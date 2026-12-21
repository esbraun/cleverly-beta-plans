"""Design review 2, n-1 and n-2: the figures for Eric's go/no-go card. Fits nothing.

- n-1: ``scale_rigidQ``'s EY1 and ATE readings on held alone (600 draws, ``out/held_inputs.json``),
  on the fresh pilot alone (1,200 draws, the filed reading) and on held + fresh pooled, each with
  the study's predictive and plug-in at its registered R. The pooled reading is approximate:
  ``pilot-read`` reports no draws, so the SE ratio is the draw-weighted mean of the two blocks and
  its SD combines theirs as independent, ignoring the between-block move.
- n-2: ``L0.01_noid``'s ``[F_att, 2F_att)`` band on held alone, fresh alone and held + fresh, each
  point with its 99% Clopper-Pearson interval (``att-read/att-read.json``).

Usage, from the cleverly-tmle checkout at the refiled library commit::

    PYTHONPATH=src:. python <this file> <step6 dir> <out.txt>
"""

import json
import math
import sys
from pathlib import Path

from tests.studies import sparse_arm_support as s


def with_reading(key: str, reading: dict, R: int) -> tuple[float, float]:
    base = s.inputs()
    patched = json.loads(json.dumps(base))
    patched["readings"][key] = reading
    saved = s.inputs
    s.inputs = lambda: patched  # type: ignore[assignment]
    try:
        c, e = key.split("/")
        return s.reading_pass(c, e, R), s.reading_plugin(c, e, R)
    finally:
        s.inputs = saved


def main() -> None:
    root, out = Path(sys.argv[1]), Path(sys.argv[2])
    held = json.loads((root / "out/held_inputs.json").read_text())["readings"]
    lines = ["n-1: scale_rigidQ, R = %d" % s.BY_NAME["scale_rigidQ"].R]
    lines.append(f"  {'reading':22s} {'block':12s} {'n':>5s} {'cover':>6s} {'ratio':>6s} {'sd':>6s} pred   plug-in")
    R = s.BY_NAME["scale_rigidQ"].R
    for est in ("ey1", "ate"):
        key = f"scale_rigidQ/{est}"
        h = held[key]
        f = s.forecast_reading("scale_rigidQ", est)
        n1, n2 = h["nsup"], f["nsup"]
        pooled = {
            "N": h["N"] + f["N"],
            "nsup": n1 + n2,
            "x": h["x"] + f["x"],
            "share": (n1 + n2) / (h["N"] + f["N"]),
            "r": (n1 * h["r"] + n2 * f["r"]) / (n1 + n2),
            "sb": math.hypot(n1 * h["sb"], n2 * f["sb"]) / (n1 + n2),
        }
        for name, d in (("held", h), ("fresh", f), ("held + fresh", pooled)):
            p, q = with_reading(key, d, R)
            lines.append(
                f"  {key:22s} {name:12s} {d['nsup']:5d} {d['x'] / d['nsup']:.4f} {d['r']:.4f} "
                f"{d['sb']:.4f} {p:.4f} {q:.4f}"
            )
        move = (f["r"] - h["r"]) / math.hypot(h["sb"], f["sb"])
        lines.append(f"  {key:22s} fresh - held ratio {f['r'] - h['r']:+.4f} = {move:+.2f} combined SDs")
    read = json.loads((root / "att-read/att-read.json").read_text())
    band = "[F,2F)"
    fr = read["fresh"]["att_rule1"]["L0.01_noid"]["bands"][band]
    hf = read["held_plus_fresh"]["L0.01_noid [F,2F)"]
    hd = {"n": hf["n"] - fr["n"], "x": hf["x"] - fr["x"]}
    lines.append("n-2: L0.01_noid [F_att, 2F_att), ATT")
    for name, d in (("held", hd), ("fresh", fr), ("held + fresh", hf)):
        lo, hi = s.cp(d["x"], d["n"])
        lines.append(
            f"  {name:12s} {d['x']:4d}/{d['n']:4d} = {d['x'] / d['n']:.4f}, 99% CP [{lo:.4f}, {hi:.4f}]"
        )
    text = "\n".join(lines) + "\n"
    out.write_text(text)
    print(text)


if __name__ == "__main__":
    main()
