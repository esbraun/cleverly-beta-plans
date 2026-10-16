from tune_a import *
import itertools
rows = []
for nd, fat, yl, nl in itertools.product((1.8, 2.2, 2.6), (0.5, 0.8), (1.2, 1.6), (0.8, 1.2)):
    c = {**base, "nd": nd, "fat": fat, "yl": yl, "nl": nl}
    tr = {k: truth(f, c, 24) for k, f in PLANS.items()}
    print(f"nd={nd} fat={fat} yl={yl} nl={nl}: " + " ".join(f"{k}={v:.3f}" for k, v in tr.items()) + f" | wb-none {tr['win_back']-tr['none']:+.3f} wb-disc {tr['win_back']-tr['discount']:+.3f}", flush=True)
