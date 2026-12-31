import re
s=open("/home/user/wt/rev/mut.py").read(); i=s.index("M=[\n")+4; j=s.index("\n]\n",i)
new='''("repeated splits mark any pair",Bs,"                if static_rr:\\n                    corrected","                if arm_ratio is not None and self.data.cluster is None:\\n                    corrected"),
("native odds ratio marked","targets/builtin.py",'        stem == "rr"\\n        and','        stem in ("rr", "or")\\n        and'),'''
exec(compile(s[:i]+new+s[j:],"mut","exec"))
