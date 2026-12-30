from sample import fit, run, Path
# Read the recorded category and support reason directly.
e,w,r,(_,A,Y)=fit(2)
with Path(__file__).with_suffix('.txt').open('w',newline='') as f:
    print(e.psi,e.ci,e.support,e.pvalue,set(w),A.sum(),A@(1-Y),file=f)
    print(e.acceleration,e.small_sample_df,e.effective_df,e.std_error,e.leverage is not None,
          e.reference_df,e.curve_t_reference,file=f)
run("rare",3000)
