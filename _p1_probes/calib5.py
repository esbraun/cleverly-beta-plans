import sys
sys.argv = ["x", "none"]
exec(open("probes.py").read().split('if __name__ == "__main__" and sys.argv[1] not in')[0])
print(f"calibration pass prob R=2400 SE ratio=1.0 bias/SD=0.14: {calib_pass(2400, 1.0, bias_sd=0.14, sims=300):.3f}")
