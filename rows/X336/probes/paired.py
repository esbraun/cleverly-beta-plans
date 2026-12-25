"""Does the leverage/deciding record see an empty JOINT cell? Uses the library's own empty_cells on the pooled rank-3 span of two binary scores,
and shows the paired loading there."""
import numpy as np
from cleverly.inference._projection_leverage import empty_cells
n=400; g=np.arange(n)%4; s1=(g>=2)*1.; s2=(g%2)*1.; arm=(np.arange(n)//4%2)*1.; arm[g==2]=1.
one=np.ones(n)
print("joint cell (1,0) has no untreated row; paired weight -2(s1-s2) there = -2")
print("each score alone:",len(empty_cells(np.column_stack([one,s1]),one>0,arm,(1.,0.))),len(empty_cells(np.column_stack([one,s2]),one>0,arm,(1.,0.))),"entries; joint span (rank 3, 4 patterns):",len(empty_cells(np.column_stack([one,s1,s2]),one>0,arm,(1.,0.))))
# nested scores: s1=1 only where s2=1; no untreated row at s1=1
g=np.arange(n)%3; s1=(g==2)*1.; s2=(g>=1)*1.; arm=(np.arange(n)//3%2)*1.; arm[g==2]=1.
e=empty_cells(np.column_stack([one,s1]),one>0,arm,(1.,0.)); print("nested scores: score 1 alone flags",len(e),"; paired weight on that cell:",np.unique(-2*(s1-s2)[g==2]))
