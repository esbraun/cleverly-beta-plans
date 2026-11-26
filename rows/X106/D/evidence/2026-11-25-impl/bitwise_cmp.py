import pickle, sys
a = pickle.load(open(sys.argv[1], "rb")); b = pickle.load(open(sys.argv[2], "rb"))
for i, (x, y) in enumerate(zip(a, b)):
    diffs = [k for k in x["est"] if x["est"][k] != y["est"][k]]
    print(i, "est diffs", len(diffs), "/", len(x["est"]), "shift eq", x["shift"] == y["shift"], "support eq", x["support"] == y["support"], "scores eq", x["scores"] == y["scores"])
