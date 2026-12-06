import unittest

from brickie_sort import demonstrate, factor, sequence_text


class BrickieSortTests(unittest.TestCase):
    def test_requested_examples(self):
        examples = {15: (3, 5), 21: (3, 7), 35: (5, 7), 77: (7, 11),
                    87: (3, 29), 91: (7, 13), 143: (11, 13),
                    287: (7, 41), 899: (29, 31), 10403: (101, 103),
                    100160063: (10007, 10009)}
        for number, expected in examples.items():
            with self.subTest(number=number):
                self.assertEqual(factor(number).factors, expected)

    def test_primes_squares_and_multiple_factors(self):
        for number, expected in {3: (1, 3), 97: (1, 97), 9: (3, 3),
                                 121: (11, 11), 45: (5, 9), 105: (7, 15)}.items():
            with self.subTest(number=number):
                self.assertEqual(factor(number).factors, expected)

    def test_invalid(self):
        for value in (0, 1, -3, 2, 100):
            with self.subTest(value=value), self.assertRaises(ValueError):
                factor(value)
            with self.subTest(demo=value), self.assertRaises(ValueError):
                next(demonstrate(value))
        for value in (True, 3.0, "15", None):
            with self.subTest(value=value), self.assertRaises(TypeError):
                factor(value)
            with self.subTest(demo=value), self.assertRaises(TypeError):
                next(demonstrate(value))

    def test_physical_conservation_and_agreement(self):
        for number in range(3, 200, 2):
            states = list(demonstrate(number))
            for stacks, loose in states:
                self.assertEqual(sum(stacks) + loose, number)
                self.assertGreaterEqual(loose, 0)
                if stacks:
                    self.assertEqual(list(stacks), list(range(stacks[0], stacks[-1] + 1, 2)))
            stacks, loose = states[-1]
            result = factor(number)
            self.assertEqual(loose, 0)
            self.assertEqual(len(stacks), result.factors[0])
            self.assertEqual(stacks[0], 2 * result.lower + 1)
            self.assertEqual(stacks[-1], 2 * result.upper - 1)
            self.assertEqual(sum(range(1, 2 * result.lower, 2)), result.lower ** 2)
            self.assertEqual(sum(range(1, 2 * result.upper, 2)), result.upper ** 2)

    def test_abbreviated_sequence(self):
        self.assertEqual(sequence_text(factor(899), limit=5), "3 + ... + 59 (29 stacks)")


if __name__ == "__main__":
    unittest.main()
