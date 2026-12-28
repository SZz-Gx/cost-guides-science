"""Cheap Levenberg-Marquardt for the Q(M_r)>=s probe: normal equations + Cholesky-like solve.

Replaces MINPACK (which costs ~m n^2 with a slow QR) by BLAS-3 J^T J plus a small solve,
column-scaled, with backtracking in lambda.  Numerical evidence only.
"""
import time

import numpy as np

from solver import make_fun


def polish_fast(r, s, state, deadline, max_iter=5000, verbose=False):
    """LM from state until deadline (time.time() value) or RMS<1e-14. Returns (rms, n_iter, x)."""
    A, B, C = state
    x = np.concatenate([A.ravel(), B.ravel(), C.ravel()])
    target = np.zeros((s, s, s))
    for i in range(s):
        target[i, i, i] = 1.0
    fun, jac = make_fun(r, s, target)
    f = fun(x)
    J = jac(x)
    cost = 0.5 * float(f @ f)
    lam = 1e-2
    n = x.size
    it = 0
    rms = float(np.sqrt(np.mean(f ** 2)))
    while it < max_iter and time.time() < deadline and rms > 1e-14:
        it += 1
        JtJ = J.T @ J
        g = J.T @ f
        d = np.sqrt(np.diag(JtJ))
        d[d < 1e-300] = 1.0
        As = JtJ / np.outer(d, d)
        gs = g / d
        accepted = False
        for _ in range(25):
            if time.time() > deadline:
                break
            try:
                delta = np.linalg.solve(As + lam * np.eye(n), -gs)
            except np.linalg.LinAlgError:
                lam *= 10
                continue
            xn = x + delta / d
            fn = fun(xn)
            cn = 0.5 * float(fn @ fn)
            if cn < cost:
                x, f = xn, fn
                rel = (cost - cn) / max(cost, 1e-300)
                cost = cn
                lam = max(lam / 4.0, 1e-14)
                accepted = True
                break
            lam = min(lam * 6.0, 1e14)
        if not accepted:
            break
        J = jac(x)
        rms = float(np.sqrt(np.mean(f ** 2)))
        if verbose:
            print(f"      lm it={it} rms={rms:.3e} lam={lam:.2e} t={time.time():.1f}", flush=True)
        if rel < 1e-14 and lam > 1e6:
            break
    return rms, it, x
