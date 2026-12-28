"""Quick smoke test: verify round-1 triples, State consistency, greedy sizes (single process)."""
import random, time
from search_triples import check_triples, State, greedy_fill, iterated_greedy

tr3 = [(0, 0, 0), (1, 0, 1), (0, 1, 2), (1, 2, 2), (2, 2, 0), (2, 1, 1)]
print("r=3 s=6:", check_triples(tr3, 3))

rng = random.Random(1)
for r in [2, 3, 4, 5]:
    for trial in range(40):
        st = greedy_fill(rng, r, mode=trial % 2)
        tr = st.triples()
        ok, info = check_triples(tr, r)
        assert ok, (r, tr, info)
        assert not st.all_legal()
print("State/check consistency OK")

if __name__ == "__main__":
    for r in [2, 3, 4, 5, 6, 7, 8]:
        t0 = time.time()
        best = 0
        for seed in range(30):
            n, tr = iterated_greedy(r, seed, time_limit=0.5, dmax=3)
            best = max(best, n)
        print(f"r={r}: single-process IG 30x0.5s best s={best}  t={time.time()-t0:.1f}s", flush=True)
