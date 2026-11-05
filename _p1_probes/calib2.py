import sys
sys.argv = ["x", "none"]
exec(open("probes.py").read().split('if __name__ == "__main__" and sys.argv[1] not in')[0])
for R, ratio in ((3600, 1.0), (3600, 0.98), (4800, 0.98)):
    print(f"calibration pass prob R={R} SE ratio={ratio}: {calib_pass(R, ratio, sims=300):.3f}")
