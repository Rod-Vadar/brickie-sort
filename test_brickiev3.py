"""Independent checks for v3 mask compression and bounded factor searches."""
import unittest
from math import isqrt

import brickiev3 as v3


class BrickieV3Tests(unittest.TestCase):
    def test_compressed_rules_preserve_every_original_position(self):
        for n in (87, 899, 10403, 624812214035857151529039098797):
            for prime, modulus in ((2, 256), (3, 81), (5, 125), (7, 49)):
                with self.subTest(n=n, modulus=modulus):
                    original = v3.allowed_mask(n, modulus)
                    compressed = v3.compress_mask(n, prime, modulus)
                    self.assertEqual(original, compressed.bits * (modulus // compressed.period))

    def test_periodic_windows_wrap_and_handle_negative_offsets(self):
        pattern = bytes([1, 0, 1, 1, 0])
        bits = v3.PeriodicBits(pattern)
        for start in (-17, -1, 0, 4, 9):
            for length in (1, 7, 17, 42):
                with self.subTest(start=start, length=length):
                    expected = sum(pattern[(start + i) % len(pattern)] << i for i in range(length))
                    actual = bits.window(start, length) & ((1 << length) - 1)
                    self.assertEqual(actual, expected)

    def test_nontrivial_pairs_and_prime(self):
        for n, expected in ((87, (3, 29)), (899, (29, 31)), (10403, (101, 103))):
            with self.subTest(n=n):
                pair, _, _, _ = v3.search(n, span=100000, trial_limit=2, progress=False)
                self.assertEqual(pair, expected)
                self.assertEqual(pair[0] * pair[1], n)
        self.assertIsNone(v3.search(101, span=1000, trial_limit=2, progress=False)[0])

    def test_bounded_search_resume_and_exact_square(self):
        n = 1009 * 10007
        midpoint = (1009 + 10007) // 2
        start = isqrt(n) + 1
        offset = midpoint - start
        first = v3.search(n, span=1, offset=offset-1, trial_limit=2, progress=False)
        self.assertIsNone(first[0])
        self.assertEqual(first[3], offset)
        second = v3.search(n, span=1, offset=first[3], trial_limit=2, progress=False)
        self.assertEqual(second[0], (1009, 10007))
        self.assertEqual(v3.search(101*101, progress=False)[0], (101, 101))


if __name__ == '__main__':
    unittest.main()
