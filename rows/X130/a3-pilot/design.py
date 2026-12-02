"""The declared design of the X130 A3 pilot (plan-A3.md rev A3-6, section 6).

Everything that decides a result is here: streams, seed blocks, arms, draw counts, bands, gates and
the stage 0 stop rule. The runner never edits this file.
"""

from __future__ import annotations

import zlib

#: cleverly-tmle commit the pilot runs against (no library change is needed).
CLEVERLY_COMMIT = "d816db67"

#: L2's slope c1, as phase 0 chose.
SLOPE = 0.5

#: The existing EquivalenceBands defaults.
BIAS_BAND = 0.20
SE_BAND = (0.85, 1.15)
COVERAGE_BAND = (0.88, 0.99)
CRITICAL = 1.959963984540054

#: Draws per reassignment sample, and per entry direct simulation (split into chunks).
R = 400
ENTRY_R = 2000
ENTRY_CHUNK = 100

#: Library folds for the generated propensity and the reference AIPW.
FOLDS = 10

#: Cells: (law, n).
CELLS = {"C": ("L1", 1000), "B": ("L2", 4000), "L2s": ("L2", 1000)}

#: Stream bases. Each stream's seeds lie in [base, base + 100000). No recorded X130 run used
#: seeds at or above 9,000,000 (rows/X130: review 2 used 8,100,000 to 8,100,600). Rev A3-5's probes
#: (a3-sketch/rev5) used stage 0's entry seeds, read only, and 9,600,000 to 9,700,599, outside
#: every stream here.
STREAMS = {
    "a3-entry": 9_100_000,
    "a3-stage0": 9_200_000,
    "a3-pilot": 9_300_000,
    "a3-stage0b": 9_400_000,  # rev A3-5: cell B's restart (entry and samples of the new witness)
    "a3-smoke": 9_900_000,
}

#: Seed blocks inside a stream: offset of index 0. Blocks are disjoint, so gated pipelines never
#: share a real sample, and L1 and L2 never share (W, A).
BLOCKS = {
    # stage 0 (stream a3-stage0)
    "s0-C-ok2": 0,
    "s0-B-ok2": 1_000,
    # pilot (stream a3-pilot)
    "C-mis": 0,
    "C-ok2": 1_000,
    "C-qg": 2_000,
    "B-mis": 3_000,
    "B-ok2": 4_000,
    "B-qg": 5_000,
    "L2s-qg": 6_000,
    "L2s-mis": 7_000,
    "B-ok3": 8_000,  # rev A3-5: B2's witness, replacing B-ok2 (never run)
    "B-ok4": 9_000,  # rev A3-6: B2's second witness
    # stage 0b (stream a3-stage0b): entry draw j uses seed base + offset + j
    "e0b-B-ok3": 0,
    "s0b-B-ok3": 10_000,
    "e0b-B-ok4": 20_000,  # rev A3-6
    "s0b-B-ok4": 30_000,  # rev A3-6
    # entry direct simulations (stream a3-entry): draw j uses seed base + offset + j
    "e-C-ok2": 0,
    "e-C-qg": 10_000,
    "e-B-ok2": 20_000,
    "e-B-qg": 30_000,
    "e-L2s-qg": 40_000,
}


def arm(name, cell, pipeline, block, count, *, mode="sel", effect="constant", target="ate", role="printed"):
    return dict(name=name, cell=cell, pipeline=pipeline, block=block, count=count, mode=mode,
                effect=effect, target=target, role=role)


#: Stage 0, part 1: entry direct simulations on the real laws (R = ENTRY_R draws each).
ENTRY = [
    dict(name="entry-C-P-ok2", cell="C", pipeline="P-ok2", block="e-C-ok2"),
    dict(name="entry-C-P-qg", cell="C", pipeline="P-qg", block="e-C-qg"),
    dict(name="entry-B-P-ok2", cell="B", pipeline="P-ok2", block="e-B-ok2"),
    dict(name="entry-B-P-qg", cell="B", pipeline="P-qg", block="e-B-qg"),
    dict(name="entry-L2s-P-qg", cell="L2s", pipeline="P-qg", block="e-L2s-qg"),
]

#: Stage 0, part 2: ten P-ok2 reassignment samples per gated cell, printed, never reused.
STAGE0 = [
    arm("s0-C-P-ok2", "C", "P-ok2", "s0-C-ok2", 10, role="stage0"),
    arm("s0-B-P-ok2", "B", "P-ok2", "s0-B-ok2", 10, role="stage0"),
]

#: The pilot's arms (plan section 6). "first 10" arms reuse the first 10 samples of a block.
PILOT = [
    # cell C: L1, n = 1000
    arm("C-P-mis", "C", "P-mis", "C-mis", 30, role="G1,G4"),
    arm("C-P-ok2", "C", "P-ok2", "C-ok2", 30, role="G2"),
    arm("C-P-qg", "C", "P-qg", "C-qg", 60, role="G3,c2"),
    arm("C-P-ins", "C", "P-ins", "C-mis", 10, role="S6"),
    arm("C-P-ok", "C", "P-ok", "C-ok2", 10),
    arm("C-P-mis-nopair", "C", "P-mis", "C-mis", 10, mode="nopair"),
    arm("C-P-qg-nopair", "C", "P-qg", "C-qg", 10, mode="nopair"),
    arm("C-P-qg-leak", "C", "P-qg", "C-qg", 10, mode="leak"),
    arm("C-P-ok-leak", "C", "P-ok", "C-ok2", 10, mode="leak"),
    arm("C-P-mis-cate", "C", "P-mis", "C-mis", 10, effect="cate"),
    arm("C-P-qg-cate", "C", "P-qg", "C-qg", 10, effect="cate"),
    arm("C-P-ok2-cate", "C", "P-ok2", "C-ok2", 10, effect="cate"),
    arm("C-P-mis-att", "C", "P-mis", "C-mis", 10, target="att"),
    arm("C-P-mis-ey1", "C", "P-mis", "C-mis", 10, target="ey1"),
    arm("C-P-qg-att", "C", "P-qg", "C-qg", 10, target="att"),
    arm("C-P-qg-ey1", "C", "P-qg", "C-qg", 10, target="ey1"),
    arm("C-P-mis-main", "C", "P-mis", "C-mis", 30, mode="main", role="c1"),
    # cell B: L2, n = 4000
    arm("B-P-mis", "B", "P-mis", "B-mis", 30, role="B1,B4"),
    arm("B-P-ok3", "B", "P-ok3", "B-ok3", 30, role="B2"),  # rev A3-5: P-ok2 failed entry on L2
    arm("B-P-ok4", "B", "P-ok4", "B-ok4", 30, role="B2"),  # rev A3-6: the flexible-outcome witness
    arm("B-P-qg", "B", "P-qg", "B-qg", 60, role="B3"),
    arm("B-P-mis-nopair", "B", "P-mis", "B-mis", 10, mode="nopair"),
    arm("B-P-qg-nopair", "B", "P-qg", "B-qg", 10, mode="nopair"),
    arm("B-P-mis-main", "B", "P-mis", "B-mis", 30, mode="main", role="c1"),
    # L2 at n = 1000: B5 and the printed detection arm (part of the binary type)
    arm("L2s-P-qg", "L2s", "P-qg", "L2s-qg", 30, role="B5"),
    arm("L2s-P-mis", "L2s", "P-mis", "L2s-mis", 30),
]

#: Stage 0b (rev A3-5, A3-6): cell B's restart after P-ok2 failed entry on L2 at n = 4000 in stage 0.
#: Two B2 witnesses, P-ok3 (the outcome library holds L2's class) and P-ok4 (flexible outcome and
#: propensity), each enter by direct simulation and run 10 reassignment samples on their own blocks,
#: under their own stop rule. Stage 0's P-qg entries on L2 (both sizes) stand. Cell C is not rerun.
ENTRY0B = [dict(name="entry0b-B-P-ok3", cell="B", pipeline="P-ok3", block="e0b-B-ok3"),
           dict(name="entry0b-B-P-ok4", cell="B", pipeline="P-ok4", block="e0b-B-ok4")]
STAGE0B = [arm("s0b-B-P-ok3", "B", "P-ok3", "s0b-B-ok3", 10, role="stage0b"),
           arm("s0b-B-P-ok4", "B", "P-ok4", "s0b-B-ok4", 10, role="stage0b")]
#: The stage 0 entries that stand for the binary type in stage 0b's decision.
STAGE0_ENTRIES_KEPT = {"B": ["entry-B-P-qg", "entry-L2s-P-qg"]}
#: The gated false-alarm witnesses of each cell. B2 holds only if every witness that ran holds.
WITNESSES = {"C": ["P-ok2"], "B": ["P-ok3", "P-ok4"]}
#: Each B2 witness's stage 0b entry, stage 0b sample arm and pilot arm.
WITNESS_ARMS = {
    "P-ok3": dict(entry="entry0b-B-P-ok3", stage0b="s0b-B-P-ok3", pilot="B-P-ok3"),
    "P-ok4": dict(entry="entry0b-B-P-ok4", stage0b="s0b-B-P-ok4", pilot="B-P-ok4"),
}
#: S6 (rev A3-6, review 3 M2): each SE-ratio count's pilot arm and the entry whose SE-ratio interval
#: decides whether it counts. A count enters S6 only if that interval lies inside SE_BAND;
#: otherwise it is printed.
S6_COUNTS = {"C-P-ok2": "entry-C-P-ok2", "C-P-qg": "entry-C-P-qg", "B-P-ok3": "entry0b-B-P-ok3",
             "B-P-ok4": "entry0b-B-P-ok4", "B-P-qg": "entry-B-P-qg"}

#: Which outcome type each cell's arms belong to, for the stage 0 decision.
TYPE_OF_CELL = {"C": "C", "B": "B", "L2s": "B"}

#: Gates (plan section 6). Thresholds in SD units of the draws.
G_DETECT_MIN = 21  # of 30
G_OK2_MAX = 2  # of 30
G_QG_MAX = 4  # of 60
B5_MAX = 2  # of 30
G4_MIN = 0.54  # one third of P-mis's true bias on L1, 1.62 SD (phase 0)
B4_MIN = 0.40  # one third of P-mis's true bias on L2 at n = 4000, 1.19 SD (phase 0)
S6_MIN = 7  # of 10 P-ins samples wholly below the SE band
#: P-mis's true bias (SD) by cell, for the printed mean-bias fractions.
PMIS_TRUTH = {"C": 1.62, "B": 1.19, "L2s": 0.68}

#: Stage 0 stop rule: a gated type stops if any of its witnesses fails entry, or P-ok2 has at
#: least this many confident fails in its 10 stage-0 samples.
STAGE0_STOP_FAILS = 2


def code(*parts) -> int:
    """A stable 32-bit integer for a tuple of labels (used in seed sequences)."""
    return zlib.crc32("|".join(str(p) for p in parts).encode())


def sample_seed(stream: str, block: str, index: int) -> int:
    return STREAMS[stream] + BLOCKS[block] + index


def scaled(arms, count=None, R_=None):
    """Smoke scaling: the same arms with fewer samples."""
    out = []
    for a in arms:
        b = dict(a)
        if count is not None:
            b["count"] = min(b["count"], count)
        out.append(b)
    return out
