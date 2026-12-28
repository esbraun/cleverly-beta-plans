"""The support rows that can cover a clustered point fit, and their fewest clusters: python rows.py"""
from cleverly import _support_rows as R
def fam(r): return set(map(str, r.key.family)) if not isinstance(r.key.family, str) else {r.key.family}
out = [(r.id, sorted(fam(r)), r.key.dependence, dict(r.key.options).get("cluster_count")) for r in R.POINT_ROWS if "cluster_count" in dict(r.key.options)]
print(len(R.POINT_ROWS), "point rows; clustered:"); [print("  ", o) for o in out]
print("rows of P10, P13, P14:", [(r.id, r.key.dependence) for r in R.POINT_ROWS if fam(r) & {"P10", "P13", "P14"}])
print("dependence values", {str(r.key.dependence) for r in R.POINT_ROWS})
print([(r.id, r.key) for r in R.POINT_ROWS if str(r.key.dependence) == "t"])
