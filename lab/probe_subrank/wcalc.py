"""Fast W-minimisation over atoms {(2,2),(3,6),(4,9),(5,12)} (measured numerics)
and conditional scenarios.  Exact integer capacities; float weights (double)."""
from math import log2
from itertools import combinations_with_replacement

D = 2 ** 64


def types(atomlist, WMAX=140.0):
    out = []
    n = len(atomlist)
    ch = [0] * n

    def rec(i, w, cap):
        if i == n:
            if w > 0 and w <= WMAX + 1e-9:
                out.append((w, cap, tuple(ch)))
            return
        r, q = atomlist[i]
        k = 0
        while True:
            ww = w + k * 3.0 * log2(r)
            if ww > WMAX + 1e-9:
                break
            ch[i] = k
            rec(i + 1, ww, cap * q ** k)
            k += 1
        ch[i] = 0

    rec(0, 0.0, 1)
    out.sort(key=lambda t: (t[0], -t[1]))
    F, best = [], -1
    for t in out:
        if t[1] > best:
            F.append(t)
            best = t[1]
    return F


def desc(ch, atomlist):
    parts = []
    for k, (r, q) in zip(ch, atomlist):
        if k:
            parts.append(f'{r}^{k}' if k > 1 else f'{r}')
    return '*'.join(parts)


def R_of(ch, atomlist):
    p = 1
    for k, (r, q) in zip(ch, atomlist):
        p *= r ** k
    return p


def run(atomlist, topk=5, label=''):
    F = types(atomlist)
    need = D // 4
    anchor = next(t for t in F if t[1] >= need)
    Wmin = anchor[0]
    Fa = [t for t in F if t[0] <= Wmin + 1e-9]
    plans = []
    for extra in range(0, 4):
        for idx in combinations_with_replacement(range(len(Fa)), extra):
            s = anchor[1] + sum(Fa[i][1] for i in idx)
            if s < D:
                continue
            tw = Wmin + sum(Fa[i][0] for i in idx)
            if tw > 4 * Wmin + 1e-9:
                continue
            plans.append((tw, [anchor] + [Fa[i] for i in idx]))
    plans.sort(key=lambda t: t[0])
    seen, out = set(), []
    for tw, terms in plans:
        key = tuple(sorted(t[2] for t in terms))
        if key in seen:
            continue
        seen.add(key)
        out.append((max(t[0] for t in terms), tw, terms))
        if len(out) >= topk:
            break
    print(f'--- {label}: atoms={atomlist}')
    print(f'  W_min = {Wmin:.6f}  anchor {desc(anchor[2], atomlist)} R={R_of(anchor[2], atomlist)} cap=2^{log2(anchor[1]):.4f}')
    for mw, tw, terms in out:
        s = sum(t[1] for t in terms)
        print(f'  maxW={mw:.6f} sumW={tw:.6f} cov=2^{log2(s):.4f} :: ' +
              ' ; '.join(f'{desc(t[2], atomlist)} [R={R_of(t[2], atomlist)}, Q>={t[1]}=2^{log2(t[1]):.4f}, w={t[0]:.4f}]' for t in terms))
    # pure single-atom families
    for (r, q) in atomlist:
        t = 0
        while q ** t * 4 < D:
            t += 1
        print(f'    pure r={r}^{t}: per-term W={3*t*log2(r):.4f}, per-term Q>={q}^{t}=2^{t*log2(q):.4f}, 4 terms cover 2^{2+t*log2(q):.4f}')
    return Wmin


if __name__ == '__main__':
    A_meas = [(2, 2), (3, 6), (4, 9), (5, 12)]
    run(A_meas, 6, 'MEASURED numerics q2=2,q3=6,q4=9,q5=12')
    run([(2, 2), (3, 6), (4, 11), (5, 12)], 6, 'hypothesis q4=11 (q5=12 measured)')
    run([(2, 2), (3, 6), (4, 12), (5, 12)], 6, 'hypothesis q4=12')
    run([(2, 2), (3, 6), (4, 9), (5, 18)], 6, 'hypothesis q5=18')
    run([(2, 2), (3, 6), (4, 9), (5, 19)], 6, 'hypothesis q5=19')
    run([(2, 2), (3, 6)], 6, 'only r=2,3')
