"""Enumerate all 0/1 combinatorial solutions of the same shape as the certified one.

Shape: choose 6 triples S = {(p_a, q_a, r_a)}_a in {0,1,2}^3 such that
  A[a, 3*p_a + q_a] = 1,  B[a, 3*p_a + r_a] = 1,  C[a, 3*q_a + r_a] = 1
(all other entries 0). Then T[a,b,c] = [p_a=p_b][q_a=q_c][r_b=r_c].
We brute force all 6-subsets of the 27 triples and keep those with T = GHZ_6.
Also classify orbits under (S_3)^3 (relabel p,q,r symbols).
"""
from itertools import combinations, permutations, product

ALL = list(product(range(3), repeat=3))

def ok(sub):
    sub = list(sub)
    # T[a,b,c] = [p_a=p_b][q_a=q_c][r_b=r_c] must equal [a=b=c]
    n = len(sub)
    for a in range(n):
        pa, qa, ra = sub[a]
        for b in range(n):
            pb, qb, rb = sub[b]
            if pa != pb:
                continue
            for c in range(n):
                pc, qc, rc = sub[c]
                if qa == qc and rb == rc:
                    want = 1 if (a == b == c) else 0
                    if not want:
                        return False
    return True

def canon(sub):
    # canonical form under independent relabeling of p, q, r symbols
    best = None
    sub = list(sub)
    for sp in permutations(range(3)):
        for sq in permutations(range(3)):
            for sr in permutations(range(3)):
                t = tuple(sorted((sp[p], sq[q], sr[r]) for (p, q, r) in sub))
                if best is None or t < best:
                    best = t
    return best

if __name__ == "__main__":
    sols = [s for s in combinations(ALL, 6) if ok(s)]
    print("total 6-subsets:", len(list(combinations(ALL, 6))), "(theoretical C(27,6)=296010)")
    print("0/1 solutions of this shape:", len(sols))
    orbits = {}
    for s in sols:
        c = canon(s)
        orbits.setdefault(c, []).append(s)
    print("orbits under (S3)^3:", len(orbits))
    for c, members in sorted(orbits.items(), key=lambda kv: -len(kv[1])):
        print(f"orbit size {len(members):4d}  representative triples: {c}")
    ours = tuple(sorted({0:(0,0,0), 1:(1,0,1), 2:(0,1,2), 3:(1,2,2), 4:(2,2,0), 5:(2,1,1)}.values()))
    print("our solution is valid:", ok(ours), " canonical:", canon(ours))
