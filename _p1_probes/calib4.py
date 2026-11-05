import sys
sys.argv = ["x", "none"]
exec(open("probes.py").read().split('if __name__ == "__main__" and sys.argv[1] not in')[0])
for R, ratio in ((4800, 0.97), (7200, 0.97), (7200, 0.98)):
    print(f"calibration pass prob R={R} SE ratio={ratio}: {calib_pass(R, ratio, sims=200, B=600):.3f}")
