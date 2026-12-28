"""Single-point-row 0/1 ansatz for Q(M_r) >= s.

Data: s triples (p_a, q_a, r_a) in [r]^3,  a = 0..s-1.
T[a,b,c] = [p_a=p_b] * [q_a=q_c] * [r_b=r_c]   (exact tensor from 0/1 rows
A[a, 3p+q]=1, B[a, 3p+r]=1, C[a, 3q+r]=1  for general r: A[a, r*p+q]=1, ...).

T == GHZ_s  <=>  all three off-diagonal cases vanish:
  (C1) projections a->(p_a,q_a), a->(p_a,r_a), a->(q_a,r_a) are injective
       (this kills a=b!=c, a=c!=b, b=c!=a), and
  (C2) no distinct a,b,c with p_a=p_b, q_a=q_c, r_b=r_c (kills a,b,c all distinct).
Equivalently (C2'): for every symbol rho, any two occurrences (p,q),(p',q') of rho
with p!=p', q!=q' force the crossed cells (p,q') and (p',q) to be EMPTY.

This module contains: legality/verification, greedy randomised search, iterated
greedy local search, and an exact DFS (for small r).
Run e.g.:  py -3.11 search_triples.py greedy 5 30
"""
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))


# ------------------------------------------------------------------ verification
def check_triples(triples, r):
    """Exact integer check. Returns (ok, info dict)."""
    s = len(triples)
    P = [t[0] for t in triples]; Q = [t[1] for t in triples]; R = [t[2] for t in triples]
    info = {}
    info["range_ok"] = all(0 <= v < r for t in triples for v in t)
    info["proj_injective"] = (len(set(zip(P, Q))) == s and len(set(zip(P, R))) == s and len(set(zip(Q, R))) == s)
    # exact T tensor via the product formula
    bad = 0
    for a in range(s):
        for b in range(s):
            if P[a] != P[b]:
                continue
            for c in range(s):
                val = 1 if (Q[a] == Q[c] and R[b] == R[c]) else 0
                want = 1 if (a == b == c) else 0
                if val != want:
                    bad += 1
    info["product_form_violations"] = bad
    # original definition with dense integer matrices (independent of the product formula)
    A = [[0] * (r * r) for _ in range(s)]
    B = [[0] * (r * r) for _ in range(s)]
    C = [[0] * (r * r) for _ in range(s)]
    for a, (p, q, rr) in enumerate(triples):
        A[a][r * p + q] = 1
        B[a][r * p + rr] = 1
        C[a][r * q + rr] = 1
    bad2 = 0
    nz = 0
    for a in range(s):
        for b in range(s):
            for c in range(s):
                tot = 0
                for x in range(r):
                    for y in range(r):
                        if not A[a][r * x + y]:
                            continue
                        for z in range(r):
                            if B[b][r * x + z] and C[c][r * y + z]:
                                tot += 1
                want = 1 if (a == b == c) else 0
                if tot != want:
                    bad2 += 1
                nz += tot
    info["definition_violations"] = bad2
    info["T_nonzeros"] = nz
    info["ok"] = bool(info["range_ok"] and info["proj_injective"] and bad == 0 and bad2 == 0)
    return info["ok"], info


# ------------------------------------------------------------------ incremental state
class State:
    """Partial Latin square x[p][q] = rho or -1, with incremental validity."""
    def __init__(self, r):
        self.r = r
        self.cell = [[-1] * r for _ in range(r)]
        self.row_has = [set() for _ in range(r)]
        self.col_has = [set() for _ in range(r)]
        self.occ = [set() for _ in range(r)]      # occ[rho] = {(p,q)}
        self.n = 0

    def copy(self):
        st = State.__new__(State)
        st.r = self.r
        st.cell = [row[:] for row in self.cell]
        st.row_has = [s.copy() for s in self.row_has]
        st.col_has = [s.copy() for s in self.col_has]
        st.occ = [s.copy() for s in self.occ]
        st.n = self.n
        return st

    def legal(self, p, q, rho):
        if self.cell[p][q] != -1:
            return False
        if rho in self.row_has[p] or rho in self.col_has[q]:
            return False
        if self.row_has[p] & self.col_has[q]:
            return False
        for (p2, q2) in self.occ[rho]:
            if self.cell[p][q2] != -1 or self.cell[p2][q] != -1:
                return False
        return True

    def all_legal(self):
        out = []
        r = self.r
        for p in range(r):
            for q in range(r):
                if self.cell[p][q] != -1:
                    continue
                for rho in range(r):
                    if self.legal(p, q, rho):
                        out.append((p, q, rho))
        return out

    def add(self, p, q, rho):
        assert self.cell[p][q] == -1
        self.cell[p][q] = rho
        self.row_has[p].add(rho)
        self.col_has[q].add(rho)
        self.occ[rho].add((p, q))
        self.n += 1

    def remove(self, p, q):
        rho = self.cell[p][q]
        assert rho != -1
        self.cell[p][q] = -1
        self.row_has[p].discard(rho)
        self.col_has[q].discard(rho)
        self.occ[rho].discard((p, q))
        self.n -= 1

    def triples(self):
        return [(p, q, self.cell[p][q]) for p in range(self.r) for q in range(self.r) if self.cell[p][q] != -1]


def greedy_fill(rng, r, st=None, mode=0):
    """Randomised greedy completion. mode 0: uniform random legal triple.
    mode 1: prefer rows/cells with few options (MRV-ish stochastic)."""
    if st is None:
        st = State(r)
    while True:
        cand = st.all_legal()
        if not cand:
            break
        if mode == 0:
            p, q, rho = cand[rng.randrange(len(cand))]
        else:
            # count options per cell, pick a cell with minimum positive count, random symbol
            bycell = {}
            for (p, q, rho) in cand:
                bycell.setdefault((p, q), []).append(rho)
            mn = min(len(v) for v in bycell.values())
            cells = [k for k, v in bycell.items() if len(v) == mn]
            p, q = cells[rng.randrange(len(cells))]
            opts = bycell[(p, q)]
            rho = opts[rng.randrange(len(opts))]
        st.add(p, q, rho)
    return st


def iterated_greedy(r, seed, time_limit=10.0, dmax=3):
    rng = random.Random(seed)
    best = greedy_fill(rng, r, mode=1)
    best_st = best.copy()
    cur = best.copy()
    t0 = time.time()
    it = 0
    while time.time() - t0 < time_limit:
        it += 1
        # perturb: remove d random cells, then greedily refill
        cand = cur.triples()
        if not cand:
            break
        d = rng.randint(1, dmax)
        st = cur.copy()
        for (p, q, rho) in rng.sample(cand, min(d, len(cand))):
            st.remove(p, q)
        greedy_fill(rng, r, st=st, mode=rng.randrange(2))
        if st.n > cur.n:
            cur = st
        elif st.n == cur.n and rng.random() < 0.5:
            cur = st
        if st.n > best_st.n:
            best_st = st.copy()
        # occasional restart
        if it % 200 == 0:
            cur = greedy_fill(rng, r, mode=rng.randrange(2))
            if cur.n > best_st.n:
                best_st = cur.copy()
    return best_st.n, sorted(best_st.triples())


def _worker(args):
    r, seed, tl, dmax = args
    n, tr = iterated_greedy(r, seed, tl, dmax)
    return n, tr, seed


def greedy_single(args):
    r, seed, mode = args
    rng = random.Random(seed)
    st = greedy_fill(rng, r, mode=mode)
    return st.n, sorted(st.triples()), seed


# ------------------------------------------------------------------ exact DFS
def exact_search(r, ub=None, time_limit=None, verbose=False, fixed=None, seed=0, maxnodes=None):
    """Complete DFS over triples in a canonical order with pruning by the counting bound.
    Returns (max_s, triples, nodes, complete_flag).
    Order: cells (p,q) row-major; at each cell either empty or one legal symbol.
    Counting bound: with current k_r occurrences and current filled n,
       for the FINAL k'_r >= k_r:  sum k'_r(k'_r-1) <= r*(r^2 - s)  and s = sum k'_r.
    => given remaining capacity we bound additional cells via the inequality
       s_final^2/r - s_final <= r*(r^2 - s_final)  (same as global bound) -- weak,
    so we use a stronger state bound: let k_r=current counts, m=remaining cells that
    could possibly be filled (<= r^2 - n). For any completion with additional t:
       sum (k_r + d_r)(k_r+d_r-1) <= r*(r^2 - n - t),  sum d_r = t, d_r>=0.
    We prune if no t >= target-n can satisfy it (checked by simple loop over t).
    """
    rng_nodes = [0]
    start = time.time()
    best = [0, None]
    if maxnodes is None:
        maxnodes = 10 ** 18
    st = State(r)

    def state_bound(st):
        """max total size achievable from this state (upper bound)."""
        n = st.n
        k = [len(st.occ[i]) for i in range(r)]
        # try t = r*r - n down to 1; check whether adding t cells is numerically possible
        # necessary condition: min over d (sum d_r = t, 0<=d_r<=r-k_r) of sum (k_r+d_r)(k_r+d_r-1) <= r*(r*r - n - t)
        # sum (k+d)(k+d-1) = sum k(k-1) + sum d(2k+d-1). minimized by putting d on smallest k.
        for t in range(r * r - n, 0, -1):
            if t > r * r - n:
                continue
            rem = t
            extra = 0
            base = sum(v * (v - 1) for v in k)
            # greedy allocate d to smallest current count (convex)
            kk = sorted(k)
            idx = 0
            dd = [0] * r
            while rem > 0:
                # choose index with min (kk[i]+dd[i]) among dd[i] < r - kk[i]
                cands = [i for i in range(r) if kk[i] + dd[i] < r]
                if not cands:
                    break
                i = min(cands, key=lambda i: kk[i] + dd[i])
                dd[i] += 1
                rem -= 1
            if rem > 0:
                continue
            for i in range(r):
                v = kk[i] + dd[i]
                extra += v * (v - 1) - kk[i] * (kk[i] - 1)
            lhs = base + extra
            rhs = r * (r * r - n - t)
            if lhs <= rhs:
                return n + t
        return n

    cells = [(p, q) for p in range(r) for q in range(r)]

    def dfs(ci):
        rng_nodes[0] += 1
        if rng_nodes[0] > maxnodes:
            return
        if time_limit is not None and rng_nodes[0] % 2000 == 0 and time.time() - start > time_limit:
            return
        if ci == len(cells):
            if st.n > best[0]:
                best[0] = st.n
                best[1] = sorted(st.triples())
                if verbose:
                    print("  new best", best[0], best[1], flush=True)
            return
        if st.n + (len(cells) - ci) <= best[0]:
            return
        if state_bound(st) <= best[0]:
            return
        p, q = cells[ci]
        # branch: try symbols that are legal, then empty
        for rho in range(r):
            if st.legal(p, q, rho):
                st.add(p, q, rho)
                dfs(ci + 1)
                st.remove(p, q)
        dfs(ci + 1)

    dfs(0)
    complete = rng_nodes[0] <= maxnodes and (time_limit is None or time.time() - start <= time_limit)
    return best[0], best[1], rng_nodes[0], complete


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "greedy"
    if cmd == "greedy":
        r = int(sys.argv[2]); tl = float(sys.argv[3]) if len(sys.argv) > 3 else 10.0
        from multiprocessing import Pool
        t0 = time.time()
        tasks = [(r, 1000 + k, tl, 3) for k in range(16)]
        with Pool(16) as pool:
            res = pool.map(_worker, tasks)
        res.sort(key=lambda z: -z[0])
        for n, tr, seed in res[:4]:
            ok, info = check_triples(tr, r)
            print(f"r={r} seed={seed} s={n} ok={ok} {info}")
        print("best triples:", res[0][1])
        print("time", time.time() - t0)
    elif cmd == "check":
        r = int(sys.argv[2])
        tr = eval(sys.argv[3])
        print(check_triples(tr, r))
