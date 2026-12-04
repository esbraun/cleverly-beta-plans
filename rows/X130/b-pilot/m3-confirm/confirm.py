"""M3 confirmation: the declared pipelines at the 0.7 rung, 120 refits, on a disjoint stream."""
import json, sys, time, warnings
from multiprocessing import Pool
warnings.simplefilter("ignore")
COUNTS = {"Q-ok": 40, "Q-ok-C": 40, "Q-ins": 20, "Q-ins-C": 20, "Q-ok-M": 20, "Q-ins-M": 20}

def one(key):
    pipeline, index = key
    import warnings; warnings.simplefilter("ignore")
    from tests.studies import _learner_assessment_dose_cells as cells
    from tests.studies import learner_assessment_dose as study
    from tests.studies.evidence.seeds import stream_seed
    cells.LADDER = (0.7,)
    seed = stream_seed(study.STUDY, "m3_confirmation", pipeline, index)
    t = time.process_time()
    sample = cells.ladder_sample(pipeline, study.N, seed)
    rung = sample["rungs"]["0.7"]
    return {"pipeline": pipeline, "index": index, "seed": seed, "rho": rung["rho"],
            "pvalue": rung["pvalue"], "se": sample["std_error"], "cpu": time.process_time() - t}

if __name__ == "__main__":
    keys = [(p, i) for i in range(40) for p, c in COUNTS.items() if i < c]
    done = set()
    try:
        for line in open("/tmp/claude-0/x130-m3/rows.jsonl"):
            r = json.loads(line); done.add((r["pipeline"], r["index"]))
    except FileNotFoundError:
        pass
    keys = [k for k in keys if k not in done]
    with Pool(int(sys.argv[1])) as pool, open("/tmp/claude-0/x130-m3/rows.jsonl", "a") as out:
        for row in pool.imap_unordered(one, keys):
            out.write(json.dumps(row) + "\n"); out.flush()
