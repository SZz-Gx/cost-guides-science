"""Combinatorial part: lower-bound table for Q(M_r); minimal wire weight W.

Inputs (numerical evidence unless noted):
  Q(M_2) >= 2   (hand proof, per team notes)
  Q(M_3) >= 6   (numeric)
  Q(M_4) >= q4  (numeric, parameter)
  Q(M_5) >= q5  (numeric, parameter)
Rules (given):
  Q(M_1) = 1;  Q(M_r) >= r (trivial star)
  Q(M_ab) >= Q(M_a) Q(M_b)         (tensor power)
  Q(M_{a+b}) >= Q(M_a) + Q(M_b)    (block diagonal)
  upper bound: Q(M_r) <= ceil(3 r^2 / 4)

Wire-weight model: <= 4 terms; each term is a balanced 3-edge line of integer
dimension R and weight 3 log2 R; it covers a block of Q(M_R) diagonal
coordinates (tensor powers / products of the block constructions).  Total
coverage must be >= 2^64 = D.
"""
import math
from collections import Counter
from math import log2

D = 2 ** 64


def dp_table(N, q4, q5, q3=6, q2=2):
    q = {1: 1}
    why = {1: 'Q(M_1)=1'}
    base = {2: q2, 3: q3, 4: q4, 5: q5}
    for r in range(2, N + 1):
        best, w = r, 'trivial r'
        if r in base and base[r] > best:
            best, w = base[r], f'numeric Q(M_{r})>={base[r]}'
        for a in range(1, r // 2 + 1):
            b = r - a
            if q[a] + q[b] > best:
                best, w = q[a] + q[b], f'sum {a}+{b}'
        for d in range(2, int(math.isqrt(r)) + 1):
            if r % d == 0:
                e = r // d
                if q[d] * q[e] > best:
                    best, w = q[d] * q[e], f'prod {d}*{e}'
        q[r], why[r] = best, w
    return q, why


def prune(states, eps=1e-12):
    """states: list of (w, cap, choice). Keep nondominated (min weight, max cap)."""
    states = sorted(states, key=lambda t: (t[0], -t[1]))
    out = []
    bestc = -1
    for t in states:
        if t[1] > bestc:
            out.append(t)
            bestc = t[1]
    return out


def term_frontier(N, q, WMAX):
    """All Pareto-optimal single-term types (w, cap, tuple_of_atom_r) with w <= WMAX."""
    atoms = [(3.0 * log2(r), q[r], r) for r in range(2, N + 1)]
    states = [(0.0, 1, ())]
    for (aw, ac, ar) in atoms:
        if aw > WMAX:
            continue
        new = list(states)
        for (w, cap, ch) in states:
            k = 1
            while w + k * aw <= WMAX + 1e-9:
                new.append((w + k * aw, cap * (ac ** k), ch + (ar,) * k))
                k += 1
        states = prune(new)
    return states


def desc_term(ch):
    if not ch:
        return '1'
    cnt = Counter(ch)
    parts = []
    for r in sorted(cnt):
        m = cnt[r]
        parts.append(f'{r}^{m}' if m > 1 else f'{r}')
    return '*'.join(parts)


def R_of(ch):
    p = 1
    for r in ch:
        p *= r
    return p


def pure_plans(F, k=8):
    """Single-type plans: 4 identical terms of the type (w, cap). Return those reaching D."""
    out = []
    for (w, cap, ch) in F:
        if len(ch) != 1:      # pure powers of a single atom only
            continue
        if cap ** 4 >= D:
            out.append((w, 4 * w, ch, cap ** 4))
    out.sort(key=lambda t: t[0])
    return out[:k]


def solve(N, q4, q5, WMAX=150.0, topk=5, verbose=False):
    q, why = dp_table(N, q4, q5)
    F = term_frontier(N, q, WMAX)
    need = D // 4
    Wmin = None
    for (w, cap, ch) in F:
        if cap >= need:
            Wmin, anchor = w, (w, cap, ch)
            break
    # exact check
    assert 4 * anchor[1] >= D and (anchor[0] == min(x[0] for x in F if x[1] >= need))
    Fa = [t for t in F if t[2] and t[0] <= Wmin + 1e-9]
    import itertools
    plans = []
    # plans: anchor + 0..3 extra terms (all from Fa), rank by total weight
    for r_extra in range(0, 4):
        for extras in itertools.combinations_with_replacement(range(len(Fa)), r_extra):
            s = anchor[1] + sum(Fa[e][1] for e in extras)
            if s < D:
                continue
            tw = Wmin + sum(Fa[e][0] for e in extras)
            if tw > 4 * Wmin + 1e-9:
                continue
            plans.append((tw, extras))
    plans.sort(key=lambda t: t[0])
    out = []
    seen = set()
    for tw, extras in plans:
        terms = [anchor] + [Fa[e] for e in extras]
        key = tuple(sorted(tuple(sorted(t[2])) for t in terms))
        if key in seen:
            continue
        seen.add(key)
        out.append((max(t[0] for t in terms), tw, terms))
        if len(out) >= topk:
            break
    return dict(q=q, why=why, frontier=F, frontier_len=len(F), Fa_len=len(Fa), Wmin=Wmin, anchor=anchor, plans=out)


def fmt(res, topk=5):
    lines = []
    Wmin, anchor = res['Wmin'], res['anchor']
    lines.append(f"W_min = {Wmin:.6f}   (anchor term R={R_of(anchor[2])} = {desc_term(anchor[2])}, "
                 f"Q>={anchor[1]} = 2^{log2(anchor[1]):.4f})")
    for (mw, tw, terms) in res['plans']:
        s = sum(t[1] for t in terms)
        lines.append(f"  maxW={mw:.6f} sumW={tw:.6f} cov=2^{log2(s):.4f} : " +
                     ' ; '.join(f"{desc_term(t[2])} [R={R_of(t[2])}, Q>={t[1]}=2^{log2(t[1]):.4f}, w={t[0]:.4f}]" for t in terms))
    return '\n'.join(lines)


if __name__ == '__main__':
    import sys
    sys.setrecursionlimit(10000)
    if len(sys.argv) >= 3:
        q4, q5 = int(sys.argv[1]), int(sys.argv[2])
        res = solve(400, q4, q5)
        print(f'=== q4={q4}, q5={q5} ===')
        print(fmt(res))
    else:
        for (q4, q5) in [(4, 5), (7, 8), (11, 8), (12, 8), (11, 18), (12, 18), (12, 19), (11, 19)]:
            res = solve(400, q4, q5)
            print(f'=== q4={q4}, q5={q5} ===')
            print(fmt(res))
            F = res['frontier']
            pp = pure_plans(F)
            print('  pure single-type 4-term plans reaching 2^64:')
            for (w, tw, ch, cov) in pp[:5]:
                print(f'    {desc_term(ch)}: per-term W={w:.6f}, 4-term total={tw:.4f}, coverage=2^{log2(cov):.4f}')
