"""Necessary-condition upper bounds for the single-point-row ansatz (see RESULT2.md).

For a valid S with s triples let k_rho = #occurrences of symbol rho,
d_p = #filled cells in row p, e_q = #filled cells in column q.
(1) Counting pairs of equal-symbol occurrences:  sum_rho k_rho(k_rho-1) <= r*(r^2-s)
    (each ordered pair maps to a distinct-per-(symbol,cell) empty crossed cell).
(2) Refined: at an empty cell (p,q), h_{pq} = #symbols occurring both in row p and
    column q <= min(d_p, e_q), hence
       sum_rho k_rho(k_rho-1) = sum_{empty (p,q)} h_{pq} <= sum_p d_p(r-d_p).
Since sum k = s and sum d_p = s, this gives:  K_r(s) <= D_r(s)  where
    K_r(s) = min { sum k_i(k_i-1) : 0<=k_i<=r, sum k_i = s }   (balanced)
    D_r(s) = max { sum d_i(r-d_i) : 0<=d_i<=r, sum d_i = s }   (balanced)
Also plain bound s <= r(r+1)/2 follows by relaxing integrality in (2).
"""
from itertools import product

def balanced_min_K(r, s):
    # convex -> as equal as possible
    q, rem = divmod(s, r)
    ks = [q + 1] * rem + [q] * (r - rem)
    return sum(k * (k - 1) for k in ks)

def balanced_max_D(r, s):
    # concave -> as equal as possible
    q, rem = divmod(s, r)
    ds = [q + 1] * rem + [q] * (r - rem)
    return sum(d * (r - d) for d in ds)

if __name__ == "__main__":
    for r in range(2, 10):
        root = r * (-(r - 1) + ((r - 1) ** 2 + 4 * r * r) ** 0.5) / 2
        tri = r * (r + 1) // 2
        best = 0
        for s in range(r * r, 0, -1):
            if balanced_min_K(r, s) <= balanced_max_D(r, s):
                best = s
                break
        print(f"r={r}: root bound <= {root:.2f} (floor {int(root)}); r(r+1)/2 = {tri}; "
              f"integrality-refined K<=D bound <= {best}; K({best})={balanced_min_K(r,best)} D({best})={balanced_max_D(r,best)}"
              f"; K({best+1})={balanced_min_K(r,best+1)} D({best+1})={balanced_max_D(r,best+1)}")
