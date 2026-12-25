from cleverly.inference.node_variance import hazard_bound
for m in (1,2,3,4,5,6,10,30):
    h=hazard_bound(m,.05); print(m,round(h,3),"h(1-h)",round(h*(1-h),3),"max over h<=h_U",round(.25 if h>=.5 else h*(1-h),3))
