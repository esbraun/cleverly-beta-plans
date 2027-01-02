"""Read only committed tables. No study module imports or draws."""

from pathlib import Path
import pyarrow.parquet as pq
import pyarrow as pa
from collections import Counter
import csv

pa.set_cpu_count(1)
pa.set_io_thread_count(1)
folder = Path("tests/canonical")
studies = "ltmle_msm lmtp_ltmle_msm longitudinal_repeated_crossfit long_horizon_ltmle hazard_msm hazard_multinode projection_thin_cells replicate_thin_projections working_model_few_events default_bands longitudinal_sdr longitudinal_incremental_dropout stochastic_categorical_ltmle longitudinal_mtp".split()
for number, subset in enumerate([studies[:6], studies[6:]], 1):
    with open(Path(__file__).with_name(f"cells-{number}.csv"), "w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["study", "file", "family", "cell", "rows", "finite_se"])
        for name in subset:
            for stem in ["replicates", "property-replicates"]:
                counts = Counter()
                se = Counter()
                for file in sorted((folder / name).glob(stem + "*.parquet")):
                    f = pq.ParquetFile(file)
                    schema = f.schema.names
                    fields = [
                        k
                        for k in [
                            "scenario",
                            "property",
                            "estimand",
                            "cell",
                            "std_error",
                        ]
                        if k in schema
                    ]
                    for batch in f.iter_batches(columns=fields, use_threads=False):
                        table = pa.Table.from_batches([batch])
                        cols = [x for x in fields if x != "std_error"]
                        if "std_error" in fields:
                            import pyarrow.compute as pc

                            table = table.append_column(
                                "finite",
                                pc.is_finite(table["std_error"]).cast(pa.int64()),
                            )
                            stats = [("finite", "sum"), ([], "count_all")]
                        else:
                            stats = [([], "count_all")]
                        for row in (
                            table.group_by(cols, use_threads=False)
                            .aggregate(stats)
                            .to_pylist()
                        ):
                            key = tuple(str(row[k]) for k in cols)
                            counts[key] += row["count_all"]
                            se[key] += row.get("finite_sum") or 0
                assert counts, name
                print(name, stem, sum(counts.values()), len(counts), fields, flush=True)
                for key, value in sorted(counts.items()):
                    writer.writerow([name, stem, *key, value, se[key]])
