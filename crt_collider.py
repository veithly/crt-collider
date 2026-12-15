"""Find a common point matching each sample on at least one modular grid.

>>> collide([(1, 0), (0, 1)], [2, 3])
(3, 4)
>>> collide([(0,), (1,)], [2]) is None
True
"""

from functools import lru_cache
from math import gcd


def collide(points, moduli):
    """Return an integer tuple in one joint period, or None if impossible.

    Every input point must match all coordinates of the answer modulo
    at least one supplied modulus. A different modulus may work for each
    input. Requires a nonempty rectangular collection of integer tuples
    and pairwise coprime integer moduli > 1. An empty modulus list is
    allowed; it cannot cover even one sample.
    """
    pts = tuple(tuple(p) for p in points)
    if not pts or not pts[0] or any(len(p) != len(pts[0]) for p in pts):
        raise ValueError("expected a nonempty rectangular array")
    if any(type(x) is not int for p in pts for x in p):
        raise TypeError("coordinates must be integers")
    mods = tuple(moduli)
    period = 1
    for m in mods:
        if type(m) is not int:
            raise TypeError("moduli must be integers")
        if m <= 1 or gcd(period, m) != 1:
            raise ValueError("moduli must exceed one and be pairwise coprime")
        period *= m

    # Equal residue vectors form disjoint classes. Only classes containing
    # samples matter; using a class without samples cannot help a cover.
    levels = []
    for m in mods:
        classes = {}
        for i, p in enumerate(pts):
            key = tuple(x % m for x in p)
            classes[key] = classes.get(key, 0) | (1 << i)
        levels.append((m, tuple(classes.items())))
    levels.sort(key=lambda q: len(q[1]))

    @lru_cache(maxsize=None)
    def select(j, missing):
        if not missing:
            return ()
        if j == len(levels):
            return None
        # An upper bound on newly covered samples, ignoring overlaps.
        if sum(max((mask & missing).bit_count() for _, mask in cells)
               for _, cells in levels[j:]) < missing.bit_count():
            return None
        m, cells = levels[j]
        for residue, mask in sorted(cells, key=lambda pair: -(pair[1] & missing).bit_count()):
            if mask & missing:
                tail = select(j + 1, missing & ~mask)
                if tail is not None:
                    return ((m, residue),) + tail
        return None

    chosen = select(0, (1 << len(pts)) - 1)
    select.cache_clear()
    if chosen is None:
        return None
    # Unused moduli may take residue zero. Construct all coordinates
    # with the same CRT idempotents, without enumerating a full period.
    weights = tuple((period // m) * pow(period // m, -1, m) for m, _ in chosen)
    return tuple(sum(w * r[d] for w, (_, r) in zip(weights, chosen)) % period
                 for d in range(len(pts[0])))
