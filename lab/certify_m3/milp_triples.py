"""MILP formulation (scipy.optimize.milp / HiGHS) for the single-point-row ansatz.

Variables x[p,q,rho] in {0,1},  p,q,rho in [r].
Constraints:
  (cell)   sum_rho x[p,q,rho] <= 1
  (row)    sum_q   x[p,q,rho] <= 1        (symbol rho at most once per row p)
  (col)    sum_p   x[p,q,rho] <= 1        (symbol rho at most once per column q)
  (corner) sum_rho x[p,q1,rho] + x[p,q2,rho2] + x[p2,q1,rho2] <= 2
           for all p, q1!=q2, rho2, p2!=p     [cell (p,q1) must be empty whenever
           (p,q2) and (p2,q1) carry the same symbol rho2]
Objective: maximize sum x.

Run: py -3.11 milp_triples.py r time_limit [option]
"""
import sys
import time
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix, csr_matrix


def solve(r, time_limit=60.0, verbose=True, fix_first_row_full=False,
          upper_bound=None, extra_rows=None, symmetry=0):
    n = r ** 3

    def idx(p, q, rho):
        return (p * r + q) * r + rho

    rows = []   # list of (dict col->val, ub)
    ones = lambda p, q, rho: 1.0

    for p in range(r):
        for q in range(r):
            rows.append(([idx(p, q, rho) for rho in range(r)], 1.0))
    for p in range(r):
        for rho in range(r):
            rows.append(([idx(p, q, rho) for q in range(r)], 1.0))
    for q in range(r):
        for rho in range(r):
            rows.append(([idx(p, q, rho) for p in range(r)], 1.0))

    # strengthened corner constraints: only those with q1!=q2, p2!=p; rho over all
    for p in range(r):
        for q1 in range(r):
            for q2 in range(r):
                if q1 == q2:
                    continue
                for rho2 in range(r):
                    for p2 in range(r):
                        if p2 == p:
                            continue
                        rows.append(([idx(p, q1, rho) for rho in range(r)] + [idx(p, q2, rho2), idx(p2, q1, rho2)], 2.0))

    A = lil_matrix((len(rows), n))
    ub = np.empty(len(rows))
    for i, (cols, u) in enumerate(rows):
        for c in cols:
            A[i, c] = 1.0
        ub[i] = u
    A = csr_matrix(A)
    c = -np.ones(n)
    res = milp(c=c, integrality=np.ones(n), bounds=Bounds(0, 1),
               constraints=LinearConstraint(A, -np.inf * np.ones(len(rows)), ub),
               options={"time_limit": time_limit, "mip_rel_gap": 0.0, "disp": False})
    if verbose:
        print(f"r={r} nvars={n} ncons={len(rows)} status={res.status} msg={res.message}")
        print(f"  fun={res.fun} obj={None if res.fun is None else -res.fun} "
              f"bound={getattr(res, 'mip_dual_bound', None)} gap={getattr(res, 'mip_gap', None)}")
    sol = None
    if res.x is not None:
        x = np.round(res.x).astype(int)
        sol = [(p, q, rho) for p in range(r) for q in range(r) for rho in range(r) if x[idx(p, q, rho)] == 1]
    return res, sol


if __name__ == "__main__":
    r = int(sys.argv[1]); tl = float(sys.argv[2]) if len(sys.argv) > 2 else 60.0
    t0 = time.time()
    res, sol = solve(r, tl)
    print("time", time.time() - t0)
    if sol is not None:
        from search_triples import check_triples
        ok, info = check_triples(sol, r)
        print("s =", len(sol), "check:", info)
        print("triples =", sol)
