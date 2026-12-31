"""Check every task identity and count the actual shared keys, without fitting."""

import csv, time
import streams
from collections import Counter


def price(slug, a, b):
    rate = {
        "longitudinal-incremental": 14,
        "learned-regimen-fold-covariance": 2.7,
        "thin-node-supplement": 0.28,
    }.get(slug, 1.1)
    pairs = b if slug == "thin-node-supplement" else 0.025 * b
    return round((45 + 0.01 * b + rate * (1.05 * a + 2 * pairs)) / 3600, 3)


def build():
    seen = set()
    with (streams.HERE / "shards.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "study",
                "start",
                "end",
                "keys",
                "sampled",
                "known",
                "expected_hours",
                "command",
            ]
        )
        for slug in streams.modules:
            counts = Counter()
            seen.clear()
            for i, primary, key, seed, loop, rows in streams.binding(slug, 0, 10**8):
                names = tuple(sorted(set((r["family"], r["cell"]) for r in rows)))
                token = primary, i, names
                assert token not in seen, (slug, token)
                seen.add(token)
                known = slug == "thin-node-supplement" or any(
                    r["state"] == "closed" for r in rows
                )
                counts[i // 400, known] += 1
            assert counts
            print(slug, len(seen), round(time.process_time(), 1), flush=True)
            for j in sorted({j for j, k in counts}):
                a, b = counts[j, False], counts[j, True]
                # Planning rate per fit, plus loading and data-only masks. Reserve both sides of every thin cell.
                w.writerow(
                    [
                        slug,
                        j * 400,
                        j * 400 + 400,
                        a + b,
                        a,
                        b,
                        price(slug, a, b),
                        f'python "$R/replay.py" run {slug} {400 * j}',
                    ]
                )
            f.flush()


if __name__ == "__main__":
    build()
