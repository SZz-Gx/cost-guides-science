"""Forced-insertion (ejection-chain) LNS for the single-point-row ansatz.

Move: pick an empty/random cell (p,q) and symbol rho; remove ALL current cells that
conflict with inserting (p,q,rho); insert it; greedily refill until maximal.
Accept if size >= current (or with small probability). Best saved to best_r{r}.json.
Run: py -3.11 force_search.py r seconds nworkers
"""
import json
import os
import random
import sys
import time
from multiprocessing import Pool

from search_triples import State, check_triples, greedy_fill

HERE = os.path.dirname(os.path.abspath(__file__))


def conflicts(st, p, q, rho):
    """cells that must be removed before (p,q,rho) can be added."""
    r = st.r
    S = set()
    if st.cell[p][q] != -1:
        S.add((p, q))
    # symbol rho conflicts in row/col
    for q2 in range(r):
        if st.cell[p][q2] == rho:
            S.add((p, q2))
    for p2 in range(r):
        if st.cell[p2][q] == rho:
            S.add((p2, q))
    # new occurrence of rho vs existing occurrences of rho: crossed cells must be empty
    for (p2, q2) in st.occ[rho]:
        if p2 == p or q2 == q:
            continue
        if st.cell[p][q2] != -1:
            S.add((p, q2))
        if st.cell[p2][q] != -1:
            S.add((p2, q))
    # corner where new cell is the crossed cell: row p symbol rho2 also in col q
    for q2 in range(r):
        rho2 = st.cell[p][q2]
        if rho2 == -1 or rho2 == rho:
            continue
        for p2 in range(r):
            if p2 != p and st.cell[p2][q] == rho2:
                # need remove one of them; remove both heuristically (choose random in caller?)
                S.add((p, q2))
                break
    return S


def force_fill_once(rng, r, st, p, q, rho):
    S = conflicts(st, p, q, rho)
    for (p2, q2) in S:
        if st.cell[p2][q2] != -1:
            st.remove(p2, q2)
    if st.cell[p][q] == -1:
        assert st.legal(p, q, rho), (p, q, rho)
        st.add(p, q, rho)
    greedy_fill(rng, r, st=st, mode=rng.randrange(2))
    return st


def run_worker(args):
    r, seed, tl = args
    rng = random.Random(seed * 104729 + r)
    best = greedy_fill(rng, r, mode=1)
    cur = best.copy()
    t0 = time.time()
    it = 0
    while time.time() - t0 < tl:
        it += 1
        st = cur.copy()
        # pick a target cell+symbol: sometimes forced arbitrary, sometimes on an empty cell
        empties = [(p, q) for p in range(r) for q in range(r) if st.cell[p][q] == -1]
        if not empties:
            break
        p, q = empties[rng.randrange(len(empties))]
        rho = rng.randrange(r)
        force_fill_once(rng, r, st, p, q, rho)
        if st.n >= cur.n or rng.random() < 0.02:
            cur = st
        if st.n > best.n:
            best = st.copy()
        if rng.random() < 0.01:
            cur = greedy_fill(rng, r, mode=rng.randrange(2))
        if rng.random() < 0.003:
            cur = best.copy()
    return best.n, sorted(best.triples()), seed


if __name__ == "__main__":
    r = int(sys.argv[1]); tl = float(sys.argv[2]) if len(sys.argv) > 2 else 20.0
    nw = int(sys.argv[3]) if len(sys.argv) > 3 else 14
    t0 = time.time()
    with Pool(nw) as pool:
        res = pool.map(run_worker, [(r, 500 + k, tl) for k in range(nw)])
    res.sort(key=lambda z: -z[0])
    n, tr, seed = res[0]
    ok, info = check_triples(tr, r)
    print(f"r={r}: best s={n} ok={ok} worst={res[-1][0]} total={time.time()-t0:.1f}s")
    print("  triples:", tr)
    path = os.path.join(HERE, f"best_r{r}.json")
    old = json.load(open(path)) if os.path.exists(path) else None
    if old is None or old["s"] < n:
        json.dump({"r": r, "s": n, "triples": tr, "ok": ok}, open(path, "w"))
        print("  saved", path)
