"""Fingerprint the two verdict paths on the three unchanged writers."""
from hashlib import sha256
from tests.studies import refuter_calibration_band_properties as b,refuter_calibration_longitudinal_properties as l,refuter_sampled_properties as s
from tests.studies.evidence import property_failures as pf
from tests.studies.evidence.claims import load
for mod in (b,l,s):
    rec=mod.STUDY
    data=load(rec)
    rows=data["property_replicates"]
    for table in (data["properties"],mod.summarize_properties(rows)):
        check=pf.differential(table,pf.Context(rec,rows,table),module=mod)
        bits=table[["property","cell","passed","property_passed"]].to_csv(index=False)
        print(rec.slug,len(table),len(check),sha256(bits.encode()).hexdigest())
        assert check.empty
