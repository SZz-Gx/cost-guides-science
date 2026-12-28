"""Tiny timing benchmark: trf vs lm on a couple of instances."""
import sys
import time

import numpy as np
from scipy.optimize import least_squares

from solver import eval_all, make_fun

if __name__ == '__main__':
    pairs = [(4, 6), (4, 8)]
    if len(sys.argv) > 1:
        pairs = [(int(sys.argv[1]), int(sys.argv[2]))]
    method = sys.argv[3] if len(sys.argv) > 3 else 'trf'
    for (r, s) in pairs:
        target = np.zeros((s, s, s))
        for i in range(s):
            target[i, i, i] = 1.0
        fun, jac = make_fun(r, s, target)
        rng = np.random.default_rng(0)
        x0 = rng.normal(size=3 * s * r * r)
        t0 = time.time()
        f, J = eval_all(x0, r, s, target)
        t1 = time.time()
        sol = least_squares(fun, x0, jac=jac, method=method, x_scale='jac',
                            max_nfev=400, xtol=1e-15, ftol=1e-15, gtol=1e-15)
        rms = float(np.sqrt(np.mean(sol.fun ** 2)))
        print(f"{method} r={r} s={s}: rms={rms:.3e} nfev={sol.nfev} "
              f"eval1={t1-t0:.3f}s total={time.time()-t0:.2f}s")
