"""From workspace root. Read the committed catalog, properties and replicate partitions in batches."""
from pathlib import Path
import json,re,csv,subprocess,collections
import pyarrow.parquet as pq
import pyarrow.compute as pc
from tests.studies.evidence.registry import registered
here=Path(__file__).parent
patterns={
 "projection_thin_cells":"ltmle|hazard|blip|competing|rows_sdr|regimen_gap",
 "longitudinal_repeated_crossfit":"^m_|msm",
 "blip_projection":".","blip_projection_ladder":".","hazard_msm":".",
 "ltmle_msm":".","lmtp_ltmle_msm":".","few_cluster_longitudinal_msm":".",
 "replicate_thin_projections":"ltmle","working_model_few_events":"ltmle|regimen|blip|survival|sdr|hazard"}
files=subprocess.check_output(["git","-C","tmle","ls-files","-t","tests/canonical"],text=True).splitlines()
missing={line[2:] for line in files if line.startswith("S ")}
studies=registered()
out={}
for r in studies:
    path=r.artifacts
    name=path.name
    hit=[]
    for file in r.modules:
        p=Path("tmle")/file
        if p.is_file() and p.suffix==".py" and re.search(r"\b(MSM\(|msm\s*=|BlipProjection\()",p.read_text(encoding="utf8")):
            hit.append(p.name)
    if not hit and name not in patterns and not re.search("msm|blip|longitudinal|ltmle|hazard|projection|working.model",name): continue
    pat=patterns.get(name,"msm|blip_projection")
    counts=collections.Counter()
    cells=set()
    if (path/"properties.csv").exists():
        with (path/"properties.csv").open(encoding="utf8") as h:
            for row in csv.DictReader(h):
                if re.search(pat,row.get("cell",""),re.I):
                    counts["properties"]+=1
                    cells.add(row["cell"])
    info=dict(hit=hit,cells=len(cells),examples=sorted(cells)[:3],counts=counts,
              missing=[Path(x).name for x in sorted(missing) if x.startswith("tests/canonical/"+name+"/")])
    if name in ("ltmle","projection_thin_cells","blip_projection","longitudinal_sdr","longitudinal_mtp","hazard_multinode","longitudinal_repeated_crossfit","in_sample_design_width_longitudinal","stochastic_categorical_ltmle","replicate_weight_ltmle","few_cluster_longitudinal_designs"):
        info["schema"]={}
        for p in sorted(path.glob("*replicates*.parquet")):
            f=pq.ParquetFile(p)
            kind="property" if "property" in p.name else "primary"
            info["schema"][kind]=f.schema_arrow.names
            keys=[k for k in ("cell","scenario","estimand","parameter","fit","design") if k in f.schema_arrow.names]
            counts[kind]+=f.metadata.num_rows
            if keys:
                for batch in f.iter_batches(batch_size=8192,columns=keys,use_threads=False):
                    mask=None
                    for col in batch.columns:
                        found=pc.match_substring_regex(pc.cast(col,"string"),pat,ignore_case=True)
                        mask=found if mask is None else pc.or_(mask,found)
                    counts[kind+"_match"]+=pc.sum(mask).as_py() or 0
    out[r.slug]=info
    print(r.slug,name,dict(counts),hit[:3],flush=True)
with (here/"census.json").open("w",newline="\n") as h:
    json.dump(dict(total=len(studies),studies=out),h,indent=1)
    print(file=h)
for file in (Path("tmle/tests/canonical/few_cluster_longitudinal_msm/property-timing.csv"),here.parents[1]/"X54/diag/l3-rerun2/timing.csv"):
    with file.open() as h:
        rows=list(csv.DictReader(h))
    keys={(r["design"],r["fit"],r["sizes"],r["clusters"]) for r in rows}
    print(file.name,len(keys),collections.Counter(("estimated" if "estimated" in k[1] else "known",k[0][:2]) for k in keys))
