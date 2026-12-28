"""Hybrid probe for Q(M_r) >= s : ALS warm start + Gauss-Newton (analytic Jacobian).

Numerical evidence only.  Output: JSON line with best RMS, timings, restarts.
"""
import argparse
import json
import time

import numpy as np
from scipy.optimize import least_squares

from als import als, rms_of, normalize
from solver import make_fun


def gn_polish(r, s, state, nfev=200, method='lm'):
    A, B, C = state
    x0 = np.concatenate([A.ravel(), B.ravel(), C.ravel()])
    target = np.zeros((s, s, s))
    for i in range(s):
        target[i, i, i] = 1.0
    fun, jac = make_fun(r, s, target)
    sol = least_squares(fun, x0, jac=jac, method=method, x_scale='jac',
                        max_nfev=nfev, xtol=1e-15, ftol=1e-15, gtol=1e-15)
    rms = float(np.sqrt(np.mean(sol.fun ** 2)))
    return rms, sol.nfev


def run(r, s, seed=0, sweeps=4000, nfev=150, method='lm', timelimit=90.0, verbose=True):
    t0 = time.time()
    (A, B, C), best_als, hist = als(r, s, sweeps=sweeps, seed=seed, check_every=max(1, sweeps // 20))
    t_als = time.time() - t0
    rms_gn = float('nan')
    nf = 0
    if time.time() - t0 < timelimit:
        rms_gn, nf = gn_polish(r, s, (A, B, C), nfev=nfev, method=method)
    wall = time.time() - t0
    best = min(best_als, rms_gn) if rms_gn == rms_gn else best_als
    if verbose:
        print(f"  r={r} s={s} seed={seed}: als={best_als:.3e} ({t_als:.1f}s) -> "
              f"gn={rms_gn:.3e} (nfev={nf}) total={wall:.1f}s", flush=True)
    return dict(r=r, s=s, seed=seed, best_als=best_als, rms_gn=rms_gn, best=best,
                t_als=t_als, wall=wall, sweeps=sweeps, nfev=nf, method=method)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--r', type=int, required=True)
    ap.add_argument('--s', type=int, required=True)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--sweeps', type=int, default=4000)
    ap.add_argument('--nfev', type=int, default=150)
    ap.add_argument('--method', type=str, default='lm')
    ap.add_argument('--timelimit', type=float, default=90.0)
    ap.add_argument('--out', type=str, default=None)
    args = ap.parse_args()
    res = run(args.r, args.s, args.seed, args.sweeps, args.nfev, args.method, args.timelimit)
    if args.out:
        with open(args.out, 'a', encoding='utf-8') as fh:
            fh.write(json.dumps(res) + "\n")
