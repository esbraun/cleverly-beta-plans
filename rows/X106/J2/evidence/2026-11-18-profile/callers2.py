import sys, pstats
st = pstats.Stats(sys.argv[1]); st.calc_callees()
for pat in sys.argv[2:]:
    for func,(cc,nc,tt,ct,callers) in st.stats.items():
        if pat in f"{func[0]}:{func[2]}":
            print("==", func[0].split('/')[-1], func[1], func[2], f"tt={tt:.3f} ct={ct:.3f}")
            for c,v in sorted(callers.items(), key=lambda x:-x[1][3]):
                print(f"   {c[0].split('cleverly/')[-1]}:{c[1]}({c[2]}) n={v[0]} tt={v[2]:.3f} ct={v[3]:.3f}")
