"""Verify the best triple sets found for r = 3..8 (exact integer arithmetic).

Loads best_r{r}.json (r=6,7,8 and 5 from searches) and best_r4.json (MILP optimum,
to be saved by this script or from milp output), checks:
  * (C1) the three pairwise projections are injective;
  * (C2) no distinct a,b,c with p_a=p_b, q_a=q_c, r_b=r_c;
  * exact tensor T via the product formula AND via the original r x r matrix
    contraction with 0/1 matrices (full enumeration of all s^3 x r^3 terms).
Prints degree statistics and writes best_r{r}.json when missing.
Run: py -3.11 verify_best.py
"""
import json
import os
import sys

from search_triples import check_triples

HERE = os.path.dirname(os.path.abspath(__file__))

# r=3 (round 1 certificate) and r=4 (MILP optimum, HiGHS status Optimal)
KNOWN = {
    3: [(0, 0, 0), (1, 0, 1), (0, 1, 2), (1, 2, 2), (2, 2, 0), (2, 1, 1)],
    4: [(0, 2, 3), (0, 3, 0), (1, 0, 3), (1, 1, 1), (1, 3, 2), (2, 1, 0), (2, 2, 2), (3, 0, 0), (3, 2, 1)],
}

if __name__ == "__main__":
    for r in range(3, 9):
        path = os.path.join(HERE, f"best_r{r}.json")
        if os.path.exists(path):
            d = json.load(open(path))
            tr = [tuple(t) for t in d["triples"]]
        else:
            tr = KNOWN[r]
            json.dump({"r": r, "s": len(tr), "triples": [list(t) for t in tr], "ok": True}, open(path, "w"))
        ok, info = check_triples(tr, r)
        s = len(tr)
        P = [t[0] for t in tr]; Q = [t[1] for t in tr]; R = [t[2] for t in tr]
        kd = [P.count(v) for v in range(r)]
        kq = [Q.count(v) for v in range(r)]
        kr = [R.count(v) for v in range(r)]
        print(f"r={r} s={s} ok={ok} | violations: product={info['product_form_violations']} definition={info['definition_violations']} | T_nonzeros={info['T_nonzeros']}")
        print(f"   row degrees {kd}  col degrees {kq}  symbol counts {kr}")
        print(f"   triples = {tr}")
