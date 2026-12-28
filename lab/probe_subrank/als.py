"""Alternating least squares (ALS) for Q(M_r) >= s.

T[a,b,c] = sum_{x,y,z} A[a,x,y] B[b,x,z] C[c,y,z] = delta_{abc}.

Given two factors, the equations are linear in the third with the SAME design
matrix for every row k; the right-hand side for row k is row (k,k) of the
design matrix.  One ALS sweep is ~ s^2 r^3 flops.  Numerical evidence only.
"""
import numpy as np


def tensor(A, B, C):
    M = np.einsum('axy,bxz->abyz', A, B)
    return np.einsum('abyz,cyz->abc', M, C)


def rms_of(A, B, C, s):
    T = tensor(A, B, C)
    R = T.copy()
    idx = np.arange(s)
    R[idx, idx, idx] -= 1.0
    return float(np.sqrt(np.mean(R * R)))


def _upd(O1, O2, r, s, ridge=1e-13):
    """P[(i,j),(u,v)] = sum_w O1[i,u,w] O2[j,v,w]; returns F[k,u,v], N F[k] = P[k,k]."""
    P = np.einsum('iuw,jvw->ijuv', O1, O2, optimize=True).reshape(s * s, r * r)
    N = P.T @ P
    N = N + ridge * (np.trace(N) / (r * r) + 1e-300) * np.eye(r * r)
    P4 = P.reshape(s, s, r, r)
    rhs = np.stack([P4[k, k].ravel() for k in range(s)], axis=1)  # (r^2, s)
    return np.linalg.solve(N, rhs).T.reshape(s, r, r)


def als_sweep(A, B, C, r, s, ridge=1e-13, order='ABC'):
    for step in order:
        if step == 'A':
            A = _upd(B, C, r, s, ridge)
        elif step == 'B':
            B = _upd(A, np.transpose(C, (0, 2, 1)), r, s, ridge)
        elif step == 'C':
            C = _upd(np.transpose(A, (0, 2, 1)), np.transpose(B, (0, 2, 1)), r, s, ridge)
    return A, B, C


def normalize(A, B, C):
    a = np.linalg.norm(A) + 1e-300
    b = np.linalg.norm(B) + 1e-300
    c = np.linalg.norm(C) + 1e-300
    p = (a * b * c) ** (1.0 / 3.0)
    return A * (p / a), B * (p / b), C * (p / c)


def als(r, s, sweeps=2000, seed=0, tol=0.0, verbose=False, check_every=50, init=None):
    rng = np.random.default_rng(seed)
    if init is None:
        A = rng.normal(size=(s, r, r))
        B = rng.normal(size=(s, r, r))
        C = rng.normal(size=(s, r, r))
    else:
        A, B, C = (x.copy() for x in init)
    A, B, C = normalize(A, B, C)
    best = rms_of(A, B, C, s)
    best_state = (A.copy(), B.copy(), C.copy())
    hist = []
    for it in range(1, sweeps + 1):
        A, B, C = als_sweep(A, B, C, r, s)
        A, B, C = normalize(A, B, C)
        if it % check_every == 0 or it == sweeps:
            cur = rms_of(A, B, C, s)
            if cur < best:
                best = cur
                best_state = (A.copy(), B.copy(), C.copy())
            hist.append((it, cur))
            if verbose:
                print(f"    als it={it} rms={cur:.3e} best={best:.3e}", flush=True)
            if tol > 0 and best < tol:
                break
    return best_state, best, hist
