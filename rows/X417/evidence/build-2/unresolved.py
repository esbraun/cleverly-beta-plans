"""Conservative list for a Google comparison. Include paired and control rows."""

from pathlib import Path
import csv

root = Path(__file__).parent
for row in csv.DictReader((root / "cells-2.csv").open()):
    study = row["study"]
    cell = row["cell"] if row["file"] == "property-replicates" else row["family"]
    family = cell.split("__")[0]
    if (
        (
            study == "projection_thin_cells"
            and family
            in (
                "rows_ltmle",
                "packed_ltmle",
                "dense50_ltmle",
                "dense100_ltmle",
                "rows_sdr",
            )
        )
        or (study == "replicate_thin_projections" and family == "ltmle_jkn")
        or (
            study == "working_model_few_events"
            and family
            in (
                "ltmle_dose",
                "ltmle_large_dose",
                "sdr_dose",
                "ipsi_dose",
                "survival_dose",
                "survival_late",
                "hazard_dose",
                "dose_spread",
            )
        )
    ):
        print(study, row["file"], row["family"], row["cell"], row["rows"])
