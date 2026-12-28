"""From the numerical least-squares solution to the exact integer certificate.

Input : sol_float64.npy (produced by repro.py; residual norm ~6e-15, rms ~4e-16)
Output: the observed rank-1 row structure of A, B, C, the pairwise matrices
        P[a,b], Q[a,c], R[b,c] with  T[a,b,c] = P[a,b] Q[a,c] R[b,c],
        and the 0/1 triples they define.

Run:  py -3.11 structure_from_numeric.py
"""
import numpy as np

from repro import s, r2
from verify_exact import TRIPLES

np.set_printoptions(precision=4, suppress=True, linewidth=200)
x = np.load("sol_float64.npy")
A = x[: s * r2].reshape(s, r2)
B = x[s * r2: 2 * s * r2].reshape(s, r2)
C = x[2 * s * r2:].reshape(s, r2)


def row_factors(M, name):
    """Each row a of M (length 9) is reshaped to 3x3 and factored as p_a (x) q_a."""
    P = np.zeros((6, 3)); Q = np.zeros((6, 3)); worst = 0.0
    for a in range(6):
        Ma = M[a].reshape(3, 3)
        u, sv, vt = np.linalg.svd(Ma)
        worst = max(worst, sv[1] / sv[0], sv[2] / sv[0])
        P[a] = u[:, 0] * np.sqrt(sv[0])
        Q[a] = vt[0] * np.sqrt(sv[0])
    print(f"{name}: rows rank-1 with max(sigma_2/sigma_1, sigma_3/sigma_1) = {worst:.2e}")
    return P, Q


p, q = row_factors(A, "A")
r, sb = row_factors(B, "B")
t, u = row_factors(C, "C")
P = p @ r.T          # P[a,b] : x-slot
Q = q @ t.T          # Q[a,c] : y-slot
R = sb @ u.T         # R[b,c] : z-slot
GHZ = np.zeros((6, 6, 6))
for i in range(6):
    GHZ[i, i, i] = 1.0
print("T[a,b,c] = P[a,b] Q[a,c] R[b,c] check:  max |T - GHZ_6| =",
      np.abs(np.einsum('ab,ac,bc->abc', P, Q, R) - GHZ).max())

for nm, M in (("P[a,b] (x-slot)", P), ("Q[a,c] (y-slot)", Q), ("R[b,c] (z-slot)", R)):
    print(f"\n{nm} =\n", M)
    off = np.abs(M) < 1e-8 * np.abs(M).max()
    print("  entries with |M| < 1e-8*max:", off.sum(), "of 36;  smallest nonzero |M|:",
          np.abs(M)[~off].min(), " largest 'zero' |M|:", np.abs(M)[off].max() if off.any() else None)

# Boolean supports vs the exact 0/1 triples
Ms = {"P": P, "Q": Q, "R": R}
sup = {k: np.abs(v) > 1e-8 * np.abs(v).max() for k, v in Ms.items()}
ok = True
for a, b in [(a, b) for a in range(6) for b in range(6)]:
    ok &= bool(sup["P"][a, b]) == (TRIPLES[a][0] == TRIPLES[b][0])
for a, c in [(a, c) for a in range(6) for c in range(6)]:
    ok &= bool(sup["Q"][a, c]) == (TRIPLES[a][1] == TRIPLES[c][1])
for b, c in [(b, c) for b in range(6) for c in range(6)]:
    ok &= bool(sup["R"][b, c]) == (TRIPLES[b][2] == TRIPLES[c][2])
print("\nSupports of P,Q,R match the exact triples (p_a,q_a,r_a) in verify_exact.py:", ok)
print("triples (p_a,q_a,r_a):", TRIPLES)

# Also verify the exact integer point reproduces the same 162-dim scaling family:
print("Check exact point residual: ", end="")
from repro import res as _res  # noqa: E402
from verify_exact import build   # noqa: E402
Aa, Bb, Cc = build()
xe = np.array(Aa + Bb + Cc, dtype=float).ravel()
print(np.abs(_res(xe)).max())
