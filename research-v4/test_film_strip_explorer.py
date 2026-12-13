import math
import unittest
from fractions import Fraction
from unittest.mock import Mock

from film_strip_explorer import Explorer, block_at, square_indices, visible_alignments


class FilmStripTests(unittest.TestCase):
    def test_blocks_and_boundaries(self):
        self.assertIsNone(block_at(4, 5))
        self.assertEqual(block_at(5, 5), (1, 1, 5, 6))
        self.assertEqual(block_at(21, 5), (5, 9, 21, 30))
        self.assertEqual(list(square_indices(0, 16, 0)), [0, 1, 2, 3, 4])

    def test_initial_matching_strips(self):
        self.assertEqual(list(visible_alignments(0, 16, 0, 0)),
                         [(n*n, n, n) for n in range(5)])

    def test_fifteen_and_eighty_seven(self):
        self.assertEqual(list(visible_alignments(0, 100, 0, 15)), [(16, 1, 4), (64, 7, 8)])
        self.assertEqual(list(visible_alignments(0, 2000, 0, 87)), [(256, 13, 16), (1936, 43, 44)])

    def test_negative_even_and_no_alignment(self):
        self.assertEqual(list(visible_alignments(0, 100, 15, 0)), [(16, 4, 1), (64, 8, 7)])
        self.assertEqual(list(visible_alignments(0, 20, 0, 12)), [(16, 2, 4)])
        self.assertEqual(list(visible_alignments(0, 100, 0, 2)), [])

    def test_large_position_does_not_walk_from_origin(self):
        k = 10**100
        position = k*k
        self.assertEqual(block_at(position), (k+1, 2*k+1, position, (k+1)**2))
        self.assertEqual(list(square_indices(position, position+100, 0)), [k])
        self.assertEqual(list(visible_alignments(position, position+100, 0, 0)), [(position, k, k)])

    def test_navigation_preserves_offsets_and_pointer_coordinate(self):
        # Exercise navigation without creating a graphical window.
        e = object.__new__(Explorer)
        e.__dict__.update(origin=Fraction(10**80), zoom=Fraction(8),
                          offset_a=Mock(), offset_b=Mock(), canvas=Mock(), redraw=Mock())
        before = e.coord(250)
        e.zoom_by(1, 250)
        self.assertEqual(e.coord(250), before)
        e.zoom_by(-1, 250)
        self.assertEqual(e.coord(250), before)
        e.drag_x = 250
        e.drag(Mock(x=270))
        e.offset_a.set.assert_not_called()
        e.offset_b.set.assert_not_called()
        self.assertEqual(e.origin, before - Fraction(270-e.LABEL, 1)/e.zoom)


if __name__ == '__main__':
    unittest.main()
