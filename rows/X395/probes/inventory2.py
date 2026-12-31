from tests.studies.evidence.registry import registered
from pathlib import Path
import re, pyarrow.parquet as pq

home = Path(__file__).parent
studies = {
    s.slug: s
    for s in registered()
    if s.slug in [x.split()[0] for x in (home / "classify.txt").read_text().splitlines()[5:]]
}


def rows(s, prop):
    q = pq.ParquetFile(
        s.artifacts / ("property-replicates.parquet" if prop else "replicates.parquet")
    )
    for batch in q.iter_batches(batch_size=2048, use_threads=False):
        for r in batch.to_pylist():
            if not prop and r["implementation"] != s.implementation:
                continue
            k = "/".join(
                str(r.get(c, "")) for c in (["property", "cell", "role"] if prop else ["estimand"])
            )
            if re.search(r"(?<![a-z])rr(?![a-z])|risk[_ -]ratio", k, re.I):
                yield r


if __name__ == "__main__":
    with (home / "inventory2.csv").open("w", newline="") as f:
        print("id,study,primary,properties", file=f)
        for i, s in enumerate(studies.values()):
            print(
                i,
                s.slug,
                *[sum(1 for _ in rows(s, prop)) for prop in (False, True)],
                sep=",",
                file=f,
                flush=True,
            )
