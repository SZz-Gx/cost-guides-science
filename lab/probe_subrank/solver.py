"""Numerical probe for Q(M_r) >= s  (Strassen exact subrank of matrix mult).

Only numerical evidence (RMS residual of  || T(A,B,C) - GHZ_s ||_F / sqrt(s^3) ).
No rigorous certification is implied.

T[a,b,c] = sum_{x,y,z in [r]} A[a,x,y] B[b,x,z] C[c,y,z],   A,B,C in R^{s x r x r}.
We solve T = delta_{abc} (identity on the diagonal, zero off-diagonal) in the
least-squares sense with an analytic Jacobian (Gauss-Newton / TRF).

Usage:
  py -3.11 -B solver.py --r 4 --s 8 --restarts 3 --maxnfev 400 --timelimit 60
"""
import argparse
import json
import os
import time

import numpy as np
from scipy.optimize import least_squares


def unpack(x, r, s):
    n = s * r * r
    return (x[:n].reshape(s, r, r),
            x[n:2 * n].reshape(s, r, r),
            x[2 * n:].reshape(s, r, r))


def eval_all(x, r, s, target):
    A, B, C = unpack(x, r, s)
    # T[a,b,c] = sum_x,y,z A[a,x,y] B[b,x,z] C[c,y,z]
    M = np.einsum('axy,bxz->abyz', A, B)          # o s^2 r^3
    T = np.einsum('abyz,cyz->abc', M, C)          # o s^3 r^2
    f = (T - target).ravel()
    PA = np.einsum('bxz,cyz->bcxy', B, C)         # dT/dA[a,x,y] = PA[b,c,x,y]
    PB = np.einsum('axy,cyz->acxz', A, C)         # dT/dB[b,x,z] = PB[a,c,x,z]
    PC = np.einsum('axy,bxz->abyz', A, B)         # dT/dC[c,y,z] = PC[a,b,y,z]
    JA = np.zeros((s, s, s, s, r, r))
    for a in range(s):
        JA[a, :, :, a, :, :] = PA
    JB = np.zeros((s, s, s, s, r, r))
    for b in range(s):
        JB[:, b, :, b, :, :] = PB
    JC = np.zeros((s, s, s, s, r, r))
    for c in range(s):
        JC[:, :, c, c, :, :] = PC
    s3 = s ** 3
    n = s * r * r
    J = np.concatenate([JA.reshape(s3, n), JB.reshape(s3, n), JC.reshape(s3, n)], axis=1)
    return f, J


def make_fun(r, s, target):
    cache = {}

    def get(x):
        key = x.tobytes()
        if cache.get('key') != key:
            f, J = eval_all(x, r, s, target)
            cache['key'] = key
            cache['f'] = f
            cache['J'] = J
        return cache

    def fun(x):
        return get(x)['f']

    def jac(x):
        return get(x)['J']

    return fun, jac


def probe(r, s, restarts=3, maxnfev=600, timelimit=60.0, seed=0, verbose=True):
    """Returns dict with best RMS, per-restart RMS list, wall time, stop reason."""
    t0 = time.time()
    target = np.zeros((s, s, s))
    for i in range(s):
        target[i, i, i] = 1.0
    fun, jac = make_fun(r, s, target)
    rng = np.random.default_rng(seed)
    nvar = 3 * s * r * r
    rms_list = []
    best = float('inf')
    n_done = 0
    for k in range(restarts):
        if time.time() - t0 > timelimit:
            break
        x0 = rng.normal(size=nvar)
        sol = least_squares(fun, x0, jac=jac, method='trf', x_scale='jac',
                            max_nfev=maxnfev, xtol=1e-15, ftol=1e-15, gtol=1e-15)
        rms = float(np.sqrt(np.mean(sol.fun ** 2)))
        rms_list.append(rms)
        n_done += 1
        if rms < best:
            best = rms
        if verbose:
            print(f"  r={r} s={s} restart {k+1}/{restarts}: rms={rms:.3e} "
                  f"nfev={sol.nfev} status={sol.status} t={time.time()-t0:.1f}s", flush=True)
        if best < 1e-13:
            break
    wall = time.time() - t0
    return dict(r=r, s=s, s3=s ** 3, nvar=nvar, best_rms=best, rms_list=rms_list,
                restarts_done=n_done, restarts_planned=restarts, wall_s=wall,
                maxnfev=maxnfev, timelimit=timelimit)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--r', type=int, required=True)
    ap.add_argument('--s', type=int, required=True)
    ap.add_argument('--restarts', type=int, default=3)
    ap.add_argument('--maxnfev', type=int, default=600)
    ap.add_argument('--timelimit', type=float, default=60.0)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--out', type=str, default=None)
    args = ap.parse_args()
    res = probe(args.r, args.s, args.restarts, args.maxnfev, args.timelimit, args.seed)
    print(json.dumps(res))
    if args.out:
        with open(args.out, 'a', encoding='utf-8') as fh:
            fh.write(json.dumps(res) + "\n")
