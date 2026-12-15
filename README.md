# crt-collider

Find one integer vector that coincides with each sample on **at least one**
of several modular grids. For an individual sample all coordinates must
agree on the same grid; different samples may use different grids.

```python
from crt_collider import collide
assert collide([(1, 0), (0, 1)], [2, 3]) == (3, 4)
assert collide([(0,), (1,)], [2]) is None
```

The first output agrees with the first sample modulo two and the second
modulo three. Use this for periodic test data or to find simultaneous
aliasing across several cyclic address schemes.

## Guarantees and limits

The input is a nonempty rectangular collection of nonempty integer vectors
and a collection of pairwise coprime integer moduli greater than one. Negative
coordinates, repeated samples, and composite moduli are fine. The answer is a
tuple of least nonnegative residues modulo the product. An empty collection
of moduli cannot cover any sample. A malformed shape, an invalid modulus or
an incompatible pair raises ValueError; non-integers raise TypeError.

For each modulus the samples split into residue classes, encoded as bitsets.
The search chooses a class per modulus, visiting larger gains first, and
memoizes by level and uncovered mask. A class with no gain is dominated by a
class with positive gain on that level: the remaining task only gets easier.
Adding the maximum remaining gains gives a sound pruning bound. Chinese
remaindering converts a successful class selection to an actual vector.
Conversely each possible answer selects compatible classes, so None means
no solution for those moduli, not just that a heuristic failed.

Worst-case search and cache size are exponential in the number of distinct
samples. Recursion depth grows with the modulus count. Intended for small
sets of grids, potentially with very large periods. No period-sized array.

Python 3.10+, standard library. Run `python -m unittest` for six test groups
including 1,200 exhaustive small-grid comparisons, and
`python -m doctest crt_collider.py` for the examples. MIT.
