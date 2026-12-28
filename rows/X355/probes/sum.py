import pandas as pd,sys
R=pd.read_csv(sys.argv[1]);R["fl"]=R.B>=.5;S=R[R.shown==1]
print(S.groupby(["G","T","fl"])["cov"].agg(["mean","count"]).round(3).to_string());print(S.groupby("fl")["cov"].agg(["mean","count"]).round(3).to_string());print(S.groupby(["q","fl"])["cov"].agg(["mean","count"]).round(3).to_string());print(R[["shown","fl"]].mean(),R.groupby("fl").z.agg(["mean","std","count"]))
