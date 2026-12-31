"""Read the two-sided gate twice, keeping controls fixed. Run in the edited checkout."""
from pathlib import Path
from unittest.mock import patch
import cleverly
import pandas as pd
from tests.studies import sdr_repeated_properties as sdr
from tests.studies.evidence import simultaneous as joint
from tests.studies.evidence.inference import clopper_pearson

assert Path(cleverly.__file__).is_relative_to(Path.cwd()/"src")


def gate(hits, n, margins):
    if not n:
        raise ValueError("no complete bands")
    interval = clopper_pearson(hits, n, confidence_level=margins.confidence_level)
    return interval.within(*margins.calibration_coverage)


def compare(rows, flags, margins, controls_before):
    controls = rows.loc[rows.role != "positive"]
    pd.testing.assert_frame_equal(controls, controls_before, check_exact=True)
    bands = rows.loc[rows.role == "positive"]
    mask = bands.replicate.isin(flags)
    assert set(flags) == set(bands[mask].replicate)
    assert bands.loc[mask,"covered"].eq(0).all()
    hits = int(bands.covered.sum())
    left, right = len(bands), len(bands) - len(flags)
    decisions = gate(hits,left,margins),gate(hits,right,margins)
    subset = [hit for hit in flags.values() if hit is not None]
    print("bands",left,"incomplete",len(flags),"hits",hits,"complete coverage",hits/right,
          "available subset hits",sum(subset),"of",len(subset),"miss/omit",*decisions)
    if decisions[0] != decisions[1]:
        raise RuntimeError("stop replay on disagreement")
    return decisions[0]


def witness(hits):
    rows = pd.DataFrame({"role":"positive","replicate":range(2400),
                         "covered":[int(i<hits) for i in range(2400)]})
    return compare(rows,{2399:True},sdr.MARGINS,rows.iloc[:0])


if __name__ == "__main__":
    assert witness(2262)
    for hits in (2241,2332):
        try:
            witness(hits)
        except RuntimeError as e:
            print(e)
        else:
            raise AssertionError("a one-reading pass got through")
    rows = pd.read_parquet(sdr.STUDY.artifact("property-replicates.parquet"))
    joint_rows = rows[rows.property == joint.FAMILY]
    band = joint_rows[joint_rows.role=="positive"]
    print("committed SDR, no historical membership flags",int(band.covered.sum()),"of",len(band))
    print("SDR pilot at test size 1000, no verdict")
    joint.BAND_OBSERVER = []
    original_reader = sdr.joint_coverage_rows
    def checked(result, truth, names, **kwargs):
        band, pointwise = original_reader(result,truth,names,**kwargs)
        estimates = {name:result[name] for name in names}
        z = kwargs["pointwise_critical"]
        statistic, hit = joint._pointwise_reading(estimates,truth,z)
        reference = joint._judged_row(cell=joint.joint_cells(kwargs["label"])[1],role="control",
            replicate=kwargs["replicate"],n=kwargs["n"],requested=kwargs["requested"],
            statistic=statistic,critical=z,covered=hit)
        assert pointwise == reference
        print("members",len(result.simultaneous.bands),"of",len(names),"pointwise unchanged")
        return [band,pointwise]

    for i in range(2):
        with patch.object(sdr,"joint_coverage_rows",checked):
            rows = sdr.calibration_pilot_task(("in_sample",i,1000))
        obs = joint.BAND_OBSERVER[-1]
        print(i, "incomplete",obs["incomplete"],"subset",obs["subset_covered"])
        for row in rows:
            if row["property"] == joint.FAMILY:
                print(row["role"], row["estimate"],row["std_error"],row["covered"])
    assert any(r["incomplete"] for r in joint.BAND_OBSERVER)
