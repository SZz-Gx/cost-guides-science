"""Exact verification (pure integer arithmetic) of the certificate

    (A (x) B (x) C) G_3 = GHZ_6,     A, B, C in {0,1}^{6 x 9}.

Two independent exact checks are done:
  (I)  original definition:  T[a,b,c] = sum_{x,y,z} A[a,3x+y] B[b,3x+z] C[c,3y+z]
  (II) equivalent matrix form:  <C_c, A_a^T B_b>_F = delta_{abc},
       where A_a[x,y] = A[a,3x+y], B_b[x,y] = B[b,3x+y], C_c[x,y] = C[c,3x+y].
Everything is Python/SymPy integer arithmetic: no floating point is used.

Run:  py -3.11 verify_exact.py
"""
from itertools import product

from sympy import Integer, Matrix, eye, zeros


# ----------------------------------------------------------------- certificate
# Triples (p_a, q_a, r_a) in {0,1,2}^3,  a = 0..5 (one of 36 equivalent relabelings).
TRIPLES = {
    0: (0, 0, 0),
    1: (1, 0, 1),
    2: (0, 1, 2),
    3: (1, 2, 2),
    4: (2, 2, 0),
    5: (2, 1, 1),
}


def build():
    """A[a, 3*p_a + q_a] = 1, B[a, 3*p_a + r_a] = 1, C[a, 3*q_a + r_a] = 1."""
    A = [[0] * 9 for _ in range(6)]
    B = [[0] * 9 for _ in range(6)]
    C = [[0] * 9 for _ in range(6)]
    for a, (p, q, r) in TRIPLES.items():
        A[a][3 * p + q] = 1
        B[a][3 * p + r] = 1
        C[a][3 * q + r] = 1
    return A, B, C


def G3():
    """G_3[alpha,beta,gamma] = 1 iff alpha=3x+y, beta=3x+z, gamma=3y+z."""
    G = [[[0] * 9 for _ in range(9)] for _ in range(9)]
    for x, y, z in product(range(3), repeat=3):
        G[3 * x + y][3 * x + z][3 * y + z] += 1
    return G


def check_definition(A, B, C, G):
    """Check (I): explicit triple sum, exact integers. Returns T."""
    T = [[[0] * 6 for _ in range(6)] for _ in range(6)]
    for a, b, c in product(range(6), repeat=3):
        s = 0
        for x, y, z in product(range(3), repeat=3):
            s += A[a][3 * x + y] * B[b][3 * x + z] * C[c][3 * y + z] * G[3 * x + y][3 * x + z][3 * y + z]
        T[a][b][c] = s
    return T


def check_matrix_form(A, B, C):
    """Check (II): <C_c, A_a^T B_b>_F = delta_{abc} over Z (SymPy integers)."""
    def mats(M):
        return [Matrix(3, 3, lambda x, y, Mrow=M[a]: Mrow[3 * x + y]) for a in range(6)]
    Aa, Bb, Cc = mats(A), mats(B), mats(C)
    bad = 0
    for a, b, c in product(range(6), repeat=3):
        lhs = sum((Cc[c][i, j] * (Aa[a].T * Bb[b])[i, j] for i in range(3) for j in range(3)), Integer(0))
        rhs = Integer(1) if a == b == c else Integer(0)
        if lhs != rhs:
            bad += 1
    return bad


if __name__ == "__main__":
    A, B, C = build()
    G = G3()
    print("G_3 support size:", sum(G[i][j][k] for i in range(9) for j in range(9) for k in range(9)))
    for name, M in zip("ABC", (A, B, C)):
        nz = [(i, j, M[i][j]) for i in range(6) for j in range(9) if M[i][j] != 0]
        print(f"{name}: nonzero entries {[(i, j) for i, j, v in nz]}, values {set(v for _, _, v in nz)}, row sums {[sum(r) for r in M]}")

    T = check_definition(A, B, C, G)
    n1 = sum(T[a][b][c] for a, b, c in product(range(6), repeat=3))
    ok = all(T[a][b][c] == (1 if a == b == c else 0) for a, b, c in product(range(6), repeat=3))
    print("(I)  explicit sum over (x,y,z) in Z: T == GHZ_6 :", ok, "| number of nonzero entries of T:", n1)
    print("     T on a=b!=c, a=c!=b, b=c!=a, all-distinct:",
          max(T[a][b][c] for a, b, c in product(range(6), repeat=3) if not (a == b == c)))
    bad = check_matrix_form(A, B, C)
    print("(II) matrix form <C_c, A_a^T B_b> = delta_{abc}: violations:", bad, "of 216")
    assert ok and bad == 0
    print("EXACT CERTIFICATE VERIFIED.")
    print()
    print("A =")
    for row in A: print("   ", row)
    print("B =")
    for row in B: print("   ", row)
    print("C =")
    for row in C: print("   ", row)
