"""Ensemble probe for Q(M_r) >= s within a wall-clock budget.

Loop until budget: ALS from successive seeds (cheap) -> LM polish with analytic
Jacobian -> keep best RMS.  Stop early when best < 1e-12.  Numerical evidence only.

Usage: py -3.11 -B ensemble.py --r 4 --s 9 --budget 120 --sweeps 4000 --nfev 80
"""
import argparse
import json
import time

import numpy as np

from als import als, rms_of
from solver import make_fun
from scipy.optimize import least_squares


def polish(r, s, state, nfev, method, fun_jac=None):
    A, B, C = state
    x0 = np.concatenate([A.ravel(), B.ravel(), C.ravel()])
    if fun_jac is None:
        target = np.zeros((s, s, s))
        for i in range(s):
            target[i, i, i] = 1.0
        fun_jac = make_fun(r, s, target)
    fun, jac = fun_jac
    sol = least_squares(fun, x0, jac=jac, method=method, x_scale='jac',
                        max_nfev=nfev, xtol=1e-15, ftol=1e-15, gtol=1e-15)
    rms = float(np.sqrt(np.mean(sol.fun ** 2)))
    return rms, sol.nfev, sol.status, sol.x


def run_instance(r, s, budget=120.0, sweeps=4000, nfev=80, method='lm', seed0=0, verbose=True,
                 save_path=None):
    t0 = time.time()
    target = np.zeros((s, s, s))
    for i in range(s):
        target[i, i, i] = 1.0
    fun_jac = make_fun(r, s, target)
    best = float('inf')
    recs = []
    k = 0
    while time.time() - t0 < budget:
        A, B, C = np.random.default_rng(seed0 + k).normal(size=(3, s, r, r))
        k += 1
        # ALS needs a state tuple; use als() with init
        (A2, B2, C2), b_als, _ = als(r, s, sweeps=sweeps, seed=seed0 + k, init=(A, B, C))
        rec = dict(seed=seed0 + k, als=float(b_als))
        xsol = None
        if time.time() - t0 < budget:
            if method == 'custom':
                from lmfast import polish_fast
                rms_gn, nit, xsol = polish_fast(r, s, (A2, B2, C2), deadline=t0 + budget, verbose=False)
                nf, st = nit, 0
            else:
                rms_gn, nf, st, xsol = polish(r, s, (A2, B2, C2), nfev, method, fun_jac)
            rec.update(gn=float(rms_gn), nfev=int(nf), status=int(st))
            v = min(b_als, rms_gn)
        else:
            v = b_als
        recs.append(rec)
        if v < best:
            best = v
            if save_path is not None and xsol is not None and v < 1e-12:
                n = s * r * r
                arr = np.stack([xsol[:n].reshape(s, r, r), xsol[n:2 * n].reshape(s, r, r),
                                xsol[2 * n:].reshape(s, r, r)])
                np.save(save_path, arr)
        if verbose:
            print(f"  [r={r} s={s}] k={k} als={b_als:.3e} gn={rec.get('gn', float('nan')):.3e} "
                  f"best={best:.3e} t={time.time()-t0:.1f}s", flush=True)
        if best < 1e-12:
            break
    wall = time.time() - t0
    out = dict(r=r, s=s, best=best, wall=wall, budget=budget, sweeps=sweeps, nfev=nfev,
               method=method, n_cycles=k, records=recs,
               rms_list=[min(x.get('gn', 1e9), x['als']) for x in recs])
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--r', type=int, required=True)
    ap.add_argument('--s', type=int, required=True)
    ap.add_argument('--budget', type=float, default=120.0)
    ap.add_argument('--sweeps', type=int, default=4000)
    ap.add_argument('--nfev', type=int, default=80)
    ap.add_argument('--method', type=str, default='lm')
    ap.add_argument('--seed0', type=int, default=0)
    ap.add_argument('--out', type=str, default=None)
    ap.add_argument('--save', type=str, default=None)
    args = ap.parse_args()
    res = run_instance(args.r, args.s, args.budget, args.sweeps, args.nfev, args.method, args.seed0,
                       save_path=args.save)
    print("SUMMARY " + json.dumps(res))
    if args.out:
        with open(args.out, 'a', encoding='utf-8') as fh:
            fh.write(json.dumps(res) + "\n")
