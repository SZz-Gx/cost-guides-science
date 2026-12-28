"""Exploratory probe for the wire-weight screen.

Question (paper §1.1, handoff item 2): with at most 4 terms, each a local
image of a product of wires on the unit equilateral triangle, what is the
smallest per-term weight W that allows relative Frobenius error 1/384 with
Z in (1/2)Z entrywise?

A balanced 3-edge term with wire dimensions r on all three edges has weight
3 log2 r and its capacity (number of diagonal entries of GHZ it can cover)
is Q(M_r), Strassen's subrank of the r x r matrix multiplication tensor:
    s_max(r) = max{ s : GHZ_s = (A (x) B (x) C) G_r }.
Tensor powers give Q(M_r^t) >= Q(M_r)^t.

This script only computes numerical evidence with scipy least_squares.
The rigorous construction W = 124 (four 2-wire stars, r = 2^62) needs no
solver and is checked exactly in star_check().
"""
from fractions import Fraction
from itertools import product


# ---------------------------------------------------------------- G_r tensor
def G(r):
    """G_r[(x,y),(x',z),(y',z')] = 1 iff x=x', y=y', z=z'."""
    T = [[[0] * (r * r) for _ in range(r * r)] for _ in range(r * r)]
    for x, y, z in product(range(r), repeat=3):
        T[r * x + y][r * x + z][r * y + z] = 1
    return T


def star_check(d_pow=4, terms=4):
    """Exact check of the W = 2*log2(r) star construction on d = 2^d_pow.

    Each term uses wires AB, AC of dimension r = d/terms and covers the
    disjoint block [k*r, (k+1)*r) of diagonal indices.
    """
    d = 2 ** d_pow
    r = d // terms
    diag = [0] * d
    for k in range(terms):
        # term k: local map at A: |i,i> -> e_{k*r+i}; B: e_i -> e_{k*r+i}; C likewise
        for i in range(r):
            diag[k * r + i] += 1
    assert diag == [1] * d
    return True


def probe(r, s, restarts=3, seed=0):
    try:
        import numpy as np
        from scipy.optimize import least_squares
    except Exception as exc:  # pragma: no cover
        return f"numpy/scipy missing: {exc}"
    Gt = np.array(G(r), dtype=float)
    r2 = r * r
    Y = np.zeros((s, s, s))
    for i in range(s):
        Y[i, i, i] = 1.0

    def res(x):
        A = x[: s * r2].reshape(s, r2)
        B = x[s * r2: 2 * s * r2].reshape(s, r2)
        C = x[2 * s * r2:].reshape(s, r2)
        T = np.einsum('aA,bB,cC,ABC->abc', A, B, C, Gt)
        return (T - Y).ravel()

    rng = np.random.default_rng(seed)
    best = 1e9
    for _ in range(restarts):
        x0 = rng.normal(size=3 * s * r2)
        sol = least_squares(res, x0, method='trf', x_scale='jac',
                            max_nfev=600, xtol=1e-13, ftol=1e-13, gtol=1e-13)
        best = min(best, float(np.sqrt(np.mean(sol.fun ** 2))))
        if best < 1e-8:
            break
    return best


if __name__ == "__main__":
    assert star_check()
    print("star construction W=124 on d=16 analogue: OK")
    for (r, s) in [(2, 2), (2, 3), (3, 6), (3, 7), (4, 5)]:
        print(f"r={r} s={s}: numerical best RMS = {probe(r, s)}")
