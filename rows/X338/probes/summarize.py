"""Compact evidence, drawing IDs are zero based."""
import json,statistics as st
from pathlib import Path
base=Path(__file__).parent
def table():
    yield "# Paired screens at 3447345d"
    yield ""
    yield "Truth coverage from today's plug-in limits, except B uses the empirical mean. R and H are medians. T2 counts additional hits. Kept and reference coverage use the same draws after both checks. Added means R below .95 but H below .65, before T2. These are trigger screens irrespective of other statuses. All draw IDs in the matching JSONL, including status and support. Exploratory frequencies only."
    yield ""
    yield "|law|term|n|R|H|coverage|ref|R low|T1|T2|kept|ref kept|added hits/n|CPU s/draw|"
    yield "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"
    for p in sorted(base.glob("*.jsonl")):
        a=[json.loads(line) for line in p.open()]
        if not a or "data" not in a[0]: continue
        for k in a[0]["data"]:
            v=[i["data"][k] for i in a]
            t=v[0]["t"]
            if t is None: t=st.mean(i["psi"] for i in v)
            def hit(i):return i["lo"]<=t<=i["hi"]
            def cv(items,ref=False):
                if not items or ref and not items[0]["ref"]:return "-"
                return "%.3f"%st.mean(i["ref"][0]<=t<=i["ref"][1] if ref else hit(i) for i in items)
            joint=[i for i in v if not i["hold"]]
            kept=[i for i in joint if not i["T2"]]
            add=[i for i in joint if i["R"]<.95]
            row=[p.stem,k,len(v),*["%.3f"%st.median(i[key] for i in v) for key in ("R","H")],cv(v),cv(v,True),sum(i["R"]<.95 for i in v),len(v)-len(joint),len(joint)-len(kept),cv(kept),cv(kept,True),f"{sum(map(hit,add))}/{len(add)}","%.3f"%st.mean(i["sec"] for i in a)]
            yield "|"+"|".join(map(str,row))+"|"
if __name__=="__main__":
    (base/"table.md").write_text("\n".join(table())+"\n",encoding="utf8",newline="\n")
