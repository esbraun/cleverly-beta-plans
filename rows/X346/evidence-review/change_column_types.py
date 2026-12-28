"""What the review did not try: unused columns of awkward types, read-only learner input, user callables."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd, polars as pl, pyarrow as pa, datetime as dt, decimal, uuid
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly import ATE, CausalStudy, PointTreatment
N=200; r=np.random.default_rng(1); W1,W2=r.normal(size=(2,N)); A=(r.random(N)<.5).astype(float)
c=dict(Y=A+W1+r.normal(size=N),A=A,W1=W1,W2=W2)
D=PointTreatment(outcome="Y",treatment="A",adjustment=("W1","W2"))
def t(name,f):
    try: print("%-34s"%name,f())
    except Exception as e: print("%-34s"%name,"RAISES",type(e).__name__,str(e)[:100])
S=lambda f: type(CausalStudy(f,design=D)._source).__name__
p=pl.DataFrame(c); days=[dt.date(2020,1,1)]*N
for n,s in dict(cat=pl.Series("x",["a"]*N,dtype=pl.Categorical),enum=pl.Series("x",["a"]*N,dtype=pl.Enum(["a"])),date=pl.Series("x",days),dec=pl.Series("x",[decimal.Decimal("1.1")]*N),struct=pl.Series("x",[{"a":1}]*N),lst=pl.Series("x",[[1,2]]*N),arr=pl.Series("x",[[1,2]]*N,dtype=pl.Array(pl.Int64,2)),null=pl.Series("x",[None]*N),binary=pl.Series("x",[b"a"]*N)).items():
    t("polars "+n,lambda: S(p.with_columns(s)))
class Loc(pa.ExtensionType):
    def __init__(self): super().__init__(pa.float64(),"x.loc")
    def __arrow_ext_serialize__(self): return b""
    @classmethod
    def __arrow_ext_deserialize__(cls,s,b): return cls()
def local_type():
    class L(Loc): pass
    return L()
q=pa.table(c)
for n,s in dict(dictionary=pa.array(["a"]*N).dictionary_encode(),view=pa.array(["a"]*N,pa.string_view()),ext=pa.ExtensionArray.from_storage(Loc(),pa.array(W1)),local_ext=pa.ExtensionArray.from_storage(local_type(),pa.array(W1)),uuid=pa.array([uuid.uuid4().bytes]*N,pa.uuid()),chunks=pa.chunked_array([W1[:50],W1[50:]]),ree=pa.array([1.]*N,pa.run_end_encoded(pa.int32(),pa.float64()))).items():
    t("arrow "+n,lambda: S(q.append_column("x",s)))
    t("pandas[arrow] "+n,lambda: S(pd.DataFrame(c).assign(x=pd.Series(s,dtype=pd.ArrowDtype(s.type)))))
h=pd.DataFrame(c); h["x"]=[lambda:1]*N; t("pandas object lambdas",lambda:S(h))
h=pd.DataFrame(c,index=pd.Index(["r"]*N)); h["x"]=pd.array(W1,dtype="float64[pyarrow]"); t("duplicate index",lambda:S(h))
