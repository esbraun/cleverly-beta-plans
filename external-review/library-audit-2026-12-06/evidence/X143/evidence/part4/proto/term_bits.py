"""Can the shipped mechanism term be streamed bit for bit?

main: rows = w (e_A - g)_{-r} (x) x on the training rows, ``term[train] += n * rows @ direction``,
and ``gradient = (coef[:, :, None] * x[test][:, None, :]).sum(axis=0) / n``.
Streamed: the same products per row block; the gemv per block; the axis-0 sum carried as the
first row of each next block (so the additions run in main's order if numpy's axis-0 reduction
of a C-ordered array is sequential).
"""
import sys
import numpy as np

rng = np.random.default_rng(0)
same_term = same_grad = total = 0
for n, k1, d in [(5000, 1, 72), (20011, 1, 356), (9000, 2, 143), (70000, 1, 101)]:
    x = rng.normal(size=(n, d))
    res = rng.normal(size=(n, k1))
    w = rng.uniform(0.5, 2, n)
    direction = rng.normal(size=k1 * d)
    rows = w[:, None] * (res[:, :, None] * x[:, None, :]).reshape(n, -1)
    full = n * rows @ direction
    coef = rng.normal(size=(n, k1))
    grad_full = (coef[:, :, None] * x[:, None, :]).sum(axis=0) / n
    for block in (1000, 4096, 7777):
        out = np.empty(n)
        carry = None
        for lo in range(0, n, block):
            sl = slice(lo, min(lo + block, n))
            rb = w[sl][:, None] * (res[sl][:, :, None] * x[sl][:, None, :]).reshape(-1, k1 * d)
            out[sl] = n * rb @ direction
            prod = coef[sl][:, :, None] * x[sl][:, None, :]
            if carry is not None:
                prod = np.concatenate([carry[None], prod])
            carry = prod.sum(axis=0)
        grad = carry / n
        total += 1
        same_term += np.array_equal(out, full)
        same_grad += np.array_equal(grad, grad_full)
        print(n, k1, d, block, "term bitwise", np.array_equal(out, full),
              "max rel", float(np.max(np.abs(out - full)) / np.max(np.abs(full))),
              "| gradient bitwise", np.array_equal(grad, grad_full))
print(f"threads={sys.argv[1] if len(sys.argv) > 1 else 'default'} term {same_term}/{total} gradient {same_grad}/{total}")
