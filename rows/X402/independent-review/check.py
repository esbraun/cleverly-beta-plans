for width, se in [(1.0309, .0003), (1.0312, .0001)]:
    print(f"excess {width-1.03:.4f}, MCSEs {(width-1.03)/se:.1f}")
for scale in [1.03, 1.0312, .937**-.5]:
    print(f"scale {scale:.6f}, variance ratio {.937*scale**2:.6f}")
