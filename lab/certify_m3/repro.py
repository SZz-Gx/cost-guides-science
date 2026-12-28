"""Step 1: reproduce numerical solution for (A (x) B (x) C) G_3 = GHZ_6,
save it, and inspect the Jacobian (singular values, rank, gauge freedoms).

Run:  py -3.11 repro.py
"""
import numpy as np
from scipy.optimize import least_squares

HERE = __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0]

def G_tensor(r=3):
    T = np.zeros((r * r, r * r, r * r))
    for x in range(r):
        for y in range(r):
            for z in range(r):
                T[r * x + y, r * x + z, r * y + z] = 1.0
    return T

r, s = 3, 6
r2 = r * r
Gt = G_tensor(r)
Y = np.zeros((s, s, s))
for i in range(s):
    Y[i, i, i] = 1.0

def unpack(x):
    A = x[: s * r2].reshape(s, r2)
    B = x[s * r2: 2 * s * r2].reshape(s, r2)
    C = x[2 * s * r2:].reshape(s, r2)
    return A, B, C

def res(x):
    A, B, C = unpack(x)
    T = np.einsum('aA,bB,cC,ABC->abc', A, B, C, Gt)
    return (T - Y).ravel()

def jac(x):
    # analytic Jacobian of res wrt x, shape (216, 162)
    A, B, C = unpack(x)
    # T[a,b,c] = sum_{ABC} A[a,A] B[b,B] C[c,C] G[A,B,C]
    # d T / d A[a0,A0] = sum_{b,c,B,C} B[b,B] C[c,C] G[A0,B,C] delta_{a,a0}
    # build via contractions
    J = np.zeros((s ** 3, 3 * s * r2))
    # dT/dA: (a,b,c ; a0,A0) = delta_{a,a0} * M_A[A0,b,c] where M_A = einsum('bB,cC,ABC->Abc', B, C, G)
    MA = np.einsum('bB,cC,ABC->Abc', B, C, Gt)
    MB = np.einsum('aA,cC,ABC->Bac', A, C, Gt)
    MC = np.einsum('aA,bB,ABC->Cab', A, B, Gt)
    # indices: ravel of (a,b,c) is a*s^2 + b*s + c
    for a0 in range(s):
        for A0 in range(r2):
            col = a0 * r2 + A0
            blk = np.zeros((s, s, s))
            blk[a0, :, :] = MA[A0, :, :]
            J[:, col] = blk.ravel()
    off = s * r2
    for b0 in range(s):
        for B0 in range(r2):
            col = off + b0 * r2 + B0
            blk = np.zeros((s, s, s))
            blk[:, b0, :] = MB[B0, :, :]
            J[:, col] = blk.ravel()
    off = 2 * s * r2
    for c0 in range(s):
        for C0 in range(r2):
            col = off + c0 * r2 + C0
            blk = np.zeros((s, s, s))
            blk[:, :, c0] = MC[C0, :, :]
            J[:, col] = blk.ravel()
    return J

if __name__ == "__main__":
    import os, time
    best = None
    t0 = time.time()
    for seed in range(10):
        rng = np.random.default_rng(seed)
        x0 = rng.normal(size=3 * s * r2)
        sol = least_squares(res, x0, jac=jac, method='trf', x_scale='jac',
                            max_nfev=3000, xtol=1e-15, ftol=1e-15, gtol=1e-15)
        rms = float(np.sqrt(np.mean(sol.fun ** 2)))
        print(f"seed {seed}: rms={rms:.3e} nfev={sol.nfev} status={sol.status} t={time.time()-t0:.1f}s", flush=True)
        if best is None or rms < best[0]:
            best = (rms, sol.x.copy())
        if rms < 1e-14:
            break
    rms, x = best
    np.save(os.path.join(HERE, "sol_float64.npy"), x)
    # pure float check of analytic jac vs finite differences
    J = jac(x)
    eps = 1e-7
    Jnum = np.zeros_like(J)
    f0 = res(x)
    for i in range(len(x)):
        dx = np.zeros_like(x); dx[i] = eps
        Jnum[:, i] = (res(x + dx) - f0) / eps
    print("jac analytic vs fd max abs diff:", np.abs(J - Jnum).max(), " scale:", np.abs(J).max())
    print("residual norm:", np.linalg.norm(f0), "rms:", rms)
    sv = np.linalg.svd(J, compute_uv=False)
    print("singular values (all):")
    np.set_printoptions(precision=3, suppress=False, linewidth=150)
    print(sv)
    print("rank (tol 1e-10*max):", int((sv > sv[0] * 1e-10).sum()))
    print("smallest 8 sv:", sv[-8:])
