from pathlib import Path
folder=Path(__file__).parent
for name in ("compare","options"):
    exec((folder/(name+".py")).read_text().split("with warnings.catch_warnings")[0])

def check(tag, stage, result, estimates):
    items=list(map(record,estimates.values()))
    weights=[1,-1,.5,-.5,.7,1/365,1/3,1e-6]
    if tag=="plain" or (tag in ("cluster","repeat") and stage in ("fit","reload")):
        weights += [1e-90,1e-150]
    for w in weights:
        p=linear_functional(estimates,dict(zip(names,[w,-w])),n=result.n,
             cluster=result.data.cluster,name="gain",scale="difference")
        items.append(record(p))
    report((tag,stage),items,messages)

with warnings.catch_warnings(record=True) as messages:
    warnings.simplefilter("always")
    for tag in ["plain","level","zero","reverse","cluster","folds","repeat","strata","missing","boot"]:
        run(tag)
