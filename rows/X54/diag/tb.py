import warnings, traceback
warnings.simplefilter("ignore")
from tests.studies import clustered_few_cluster_properties as P
for r in range(0, 60):
    frame = P.draw("equal10", 4, 9_100_000 + 4000 + r)
    try:
        P.fit_estimate("drtmle_crossfit", frame, 4)
    except ValueError as e:
        if "2 classes" in str(e):
            tb = traceback.extract_tb(e.__traceback__)
            for f in tb[-14:]:
                print(f.filename.split("cleverly-tmle/")[-1], f.lineno, f.name)
            break
