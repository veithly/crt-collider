import itertools
import math
import random
import unittest
from crt_collider import collide


def matches(x, points, mods):
    return all(any(all((a-b) % m == 0 for a, b in zip(x, p)) for m in mods)
               for p in points)


class TestCollide(unittest.TestCase):
    def test_generators_and_signed_duplicates(self):
        pts = [(-4, -8), (-4, -8), (3, 2), (-7, -8)]
        answer = collide(iter(pts), iter([2, 3, 5]))
        self.assertTrue(matches(answer, pts, [2, 3, 5]))
        self.assertTrue(all(0 <= a < 30 for a in answer))

    def test_one_class(self):
        self.assertEqual(collide([(0,), (10,), (-15,)], [5]), (0,))
        self.assertIsNone(collide([(0,), (1,)], [5]))
        self.assertIsNone(collide([(1,)], []))

    def test_more_than_word(self):
        pts = [(6*i, 7+6*i) for i in range(200)]
        self.assertTrue(matches(collide(pts, [2, 3]), pts, [2, 3]))

    def test_large_period(self):
        mods = [2**71, 3**63, 5**51]
        pts = [(7, 1, 2), (8, -2, 10), (9, 4, -12)]
        self.assertTrue(matches(collide(pts, mods), pts, mods))

    def test_exhaustive_reference(self):
        rng = random.Random(9201)
        for mods, d in [([2, 3], 2), ([4, 3], 2), ([3, 5, 2], 1), ([2, 3], 3)]:
            space = list(itertools.product(range(math.prod(mods)), repeat=d))
            for _ in range(300):
                pts = [tuple(rng.randint(-12, 12) for _ in range(d))
                       for _ in range(rng.randint(1, 7))]
                result = collide(pts, mods)
                self.assertEqual(result is not None, any(matches(x, pts, mods) for x in space))
                if result is not None:
                    self.assertIn(result, space)
                    self.assertTrue(matches(result, pts, mods))

    def test_invalid(self):
        for pts, mods in [([], [2]), ([()], [3]), ([(0,), (3, 2)], [7]),
                          ([(0,)], [1]), ([(0,)], [4, 2]), ([(0,)], [3, 3])]:
            with self.assertRaises(ValueError):
                collide(pts, mods)
        for pts, mods in [([(True,)], [2]), ([(3,)], [2.5]), ([(3.0,)], [2])]:
            with self.assertRaises(TypeError):
                collide(pts, mods)


if __name__ == "__main__":
    unittest.main()
