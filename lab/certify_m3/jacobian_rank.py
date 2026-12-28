"""Exact rank over Q of the Jacobian of  x -> Phi(x) = (A (x) B (x) C) G_3  at the
certified 0/1 solution, and floating-point singular values for context.

Run:  py -3.11 jacobian_rank.py
"""
import numpy as np
import sympy as sp

from repro import res, s, r2
from verify_exact import build

A, B, C = build()
x = np.array(A + B + C, dtype=float).ravel()
print("residual at exact integer point (float):", np.abs(res(x)).max())

# analytic Jacobian (same routine as repro.py)
from repro import jac

J = jac(x)
assert np.allclose(J, np.round(J))
Jint = np.round(J).astype(np.int64)
sv = np.linalg.svd(Jint.astype(float), compute_uv=False)
print("shape:", Jint.shape, "| integer entries:", bool(np.all(Jint == np.round(J))))
print("singular values: >1e-6:", int((sv > 1e-6).sum()), " <=1e-6:", int((sv <= 1e-6).sum()))
print("smallest nonzero singular values:", sv[sv > 1e-6][-5:])
print("largest 'zero' singular values:", sv[sv <= 1e-6][:5])
M = sp.Matrix(Jint.tolist())
r = M.rank()
print("exact rank over Q:", r, "| nullity:", 162 - r)
