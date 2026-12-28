"""LNS / iterated-greedy local search for the single-point-row ansatz.

Best solution (as list of triples) is written to best_r{r}.json in this dir.
Run:  py -3.11 lns_search.py r time_per_worker n_workers
"""
import json
import os
import random
import sys
import time
from multiprocessing import Pool

from search_triples import State, check_triples, greedy_fill

HERE = os.path.dirname(os.path.abspath(__file__))


def lns(r, seed, tl, dchoices=None, restart_frac=0.02, init=None):
    if dchoices is None:
        dchoices = tuple([1, 1, 2, 2, 2, 3, 3, 4, 5, 6, 8, r, r + 2])
    rng = random.Random(seed * 7919 + r * 104729)
    if init is not None:
        st0 = State(r)
        for (p, q, rho) in init:
            if st0.legal(p, q, rho):
                st0.add(p, q, rho)
        best = st0
    else:
        best = greedy_fill(rng, r, mode=rng.randrange(2))
    best_n = best.n
    cur = best.copy()
    t0 = time.time()
    it = 0
    while time.time() - t0 < tl:
        it += 1
        st = cur.copy()
        cells = [(p, q) for p in range(r) for q in range(r) if st.cell[p][q] != -1]
        d = rng.choice(dchoices)
        d = min(d, len(cells))
        for (p, q) in rng.sample(cells, d):
            st.remove(p, q)
        greedy_fill(rng, r, st=st, mode=rng.randrange(2))
        if st.n >= cur.n or rng.random() < 0.01:
            cur = st
        if st.n > best_n:
            best_n = st.n
            best = st.copy()
        if rng.random() < restart_frac:
            if rng.random() < 0.5:
                cur = best.copy()
            else:
                cur = greedy_fill(rng, r, mode=rng.randrange(2))
    return best_n, sorted(best.triples()), seed, it


def _worker(args):
    return lns(*args)


def run(r, tl, nworkers=16, init=None):
    tasks = [(r, 1000 + k, tl, None, 0.02, init) for k in range(nworkers)]
    t0 = time.time()
    with Pool(nworkers) as pool:
        res = pool.map(_worker, tasks)
    res.sort(key=lambda z: -z[0])
    best_n, tr = res[0][0], res[0][1]
    ok, info = check_triples(tr, r)
    print(f"r={r}: best s={best_n} ok={ok} (worst worker {res[-1][0]}, total {time.time()-t0:.1f}s)")
    print("  triples:", tr)
    print("  info:", info)
    path = os.path.join(HERE, f"best_r{r}.json")
    old = None
    if os.path.exists(path):
        old = json.load(open(path))
    if old is None or old["s"] < best_n:
        json.dump({"r": r, "s": best_n, "triples": tr, "ok": ok}, open(path, "w"))
        print("  saved to", path)
    return best_n, tr


if __name__ == "__main__":
    r = int(sys.argv[1]); tl = float(sys.argv[2]) if len(sys.argv) > 2 else 20.0
    nw = int(sys.argv[3]) if len(sys.argv) > 3 else 15
    init = None
    if len(sys.argv) > 4 and os.path.exists(sys.argv[4]):
        init = json.load(open(sys.argv[4]))["triples"]
    run(r, tl, nw, init)
