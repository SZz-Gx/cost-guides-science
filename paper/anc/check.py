"""Exact checks for the accompanying note. Requires Python 3.10+, no packages.
Run python -B check.py. No external data, no random state, no file writes.
A world is a failure bit mask. Its weight is an integer. gain / sum(w)
is the expected positive payoff before subtracting any false acceptances.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations


def compositions(total, length):
    if length == 1:
        yield (total,)
        return
    for first in range(total + 1):
        for rest in compositions(total - first, length - 1):
            yield (first,) + rest


def validate(w, gain):
    n = len(w).bit_length() - 1
    if (n < 1 or 2**n != len(w) or w[0] <= 0 or min(w) < 0
            or not 0 < gain <= sum(w[1:])):
        raise ValueError("need a positive success atom and a safe baseline")
    return n


def tree_value(w, gain, c):
    """Independent Bellman recursion. Both branches can continue or stop.
    It never uses list reduction, coverage, a price bound or a known optimal order.
    """
    n = validate(w, gain)
    c = F(c)
    if c < 0:
        raise ValueError("negative price")
    num, den = c.numerator, c.denominator

    @lru_cache(None)
    def solve(seen, outcome):
        # Unconditional total utility on this history, in units 1/(den*sum(w)).
        mass = sum(v for f, v in enumerate(w) if f & seen == outcome)
        if not mass:
            return 0
        take = gain + w[0] - mass if outcome == 0 else -mass
        best = max(0, take * den)
        for i in range(n):
            b = 1 << i
            if seen & b == 0:
                best = max(best, solve(seen | b, outcome)
                           + solve(seen | b, outcome | b) - num * mass)
        return best

    return F(solve(0, 0), den * sum(w))


def lists(w, gain):
    """Return fixed and sequential gross/net inputs: (gross, expected count).
    Both menus include (0,0). Every nonempty ordered prefix occurs once.
    """
    n = validate(w, gain)
    W, slack = sum(w), sum(w[1:]) - gain
    x = [sum(m for f, m in enumerate(w) if f & s) for s in range(len(w))]
    v = [max(0, z - slack) for z in x]
    fixed = [(F(y, W), F(s.bit_count())) for s, y in enumerate(v)]
    seq = [(F(0), F(0))]
    for k in range(1, n + 1):
        for row in permutations(range(n), k):
            s = d = 0
            for i in row:
                d += W - x[s]
                s |= 1 << i
            seq.append((F(v[s], W), F(d, W)))
    return fixed, seq


def price(menu):
    return max(y / d for y, d in menu if d)


def net(menu, c):
    return max(y - c*d for y, d in menu)


def envelope(n, p, g, t):
    d = F(0)
    yield F(0), d
    for k in range(1, n + 1):
        d += 1 if k == 1 else p + max(0, g - (k-1)*t)
        yield min(g, k*t), d


def exhaust():
    cases = dps = curves = zero = 0
    for n, W in ((2, 8), (3, 6), (4, 4)):
        before = cases
        for parts in compositions(W-1, 2**n):
            w = (parts[0]+1,) + parts[1:]
            for gain in range(1, W-w[0]+1):
                cases += 1
                p, g = F(w[0], W), F(gain, W)
                fixed, seq = lists(w, gain)
                t, a = price(fixed), price(seq)
                cap = list(envelope(n, p, g, t))
                lower = g / (1 + (n-1)*(1+p)/2)
                upper = n*t / (1 + (n-1)*(p+g/2))
                assert lower <= a <= price(cap) <= upper
                if t == g/n:
                    curves += 1
                    assert a <= g / (1 + (n-1)*(p+g/2))
                if all(y == 0 for y, _ in fixed[:-1]):
                    zero += 1
                    assert n*g <= 1-p
                    assert a <= g / (1 + (n-1)*(p+n*g/2))
                # Zero, the batch tie, half-way, and the sequential tie.
                for c in (F(0), t, (t+a)/2, a):
                    direct = tree_value(w, gain, c)
                    assert direct == net(seq, c) <= net(cap, c)
                    assert direct >= net(fixed, c)
                    assert (direct > 0) == (c < a)
                    if t == g/n:
                        assert net(fixed, c) == max(0, g-n*c)
                    dps += 1
        print(f"n={n}, W={W}: {cases-before} priors with payoff choices")
    print(f"total={cases}, Bellman comparisons={dps}, minimal price={curves}, "
          f"zero proper subsets={zero}")


def witness_checks():
    checks = 0
    for n in range(2, 8):
        # Multiply by n so the endpoint t=g/n is always on this grid.
        W, good, gain = 16*n, 4*n, 3*n
        for step in range(3, gain+1):
            t, g, p = F(step, W), F(gain, W), F(good, W)
            w = [good] + [0]*(2**n - 1)
            w[1] = W - good - gain
            for j in range(n):
                w[1 << j] += min(step, max(0, gain-j*step))
            assert sum(w) == W
            menu = list(envelope(n, p, g, t))
            for c in (t/2, t, (t + price(menu))/2, price(menu)):
                assert tree_value(w, gain, c) == net(menu, c)
                checks += 1
    print(f"extremal-prior Bellman comparisons={checks}")


def laboratory():
    # Values in machine-minutes. Failing X and Y are bits 0 and 1.
    for name, w in [("L", (10, 14, 14, 2)), ("H", (10, 22, 6, 2)),
                    ("independent", (10, 10, 10, 10))]:
        gain = 5
        fixed, seq = lists(w, gain)
        assert [120*y for y, _ in fixed] == [0, 0, 0, 15]
        c = F(10, 120)
        value = 120 * tree_value(w, gain, c)
        assert value == {"L": 0, "H": 1, "independent": 0}[name]
        print(f"{name}: batch price={120*price(fixed)}, sequential price="
              f"{120*price(seq)}, optimal net at fee 10={value}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O. Assertions are part of this check.")
    laboratory()
    exhaust()
    witness_checks()
    print("All exact checks passed.")
