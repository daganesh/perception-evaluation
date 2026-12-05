"""Tests of the image-feasibility geometry and scoring rules (no recording needed).

    python -m unittest discover -s experiments/image_feasibility
"""
from __future__ import annotations

from pathlib import Path
import sys
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import shapes  # noqa: E402


def rect(x0, y0, x1, y1):
    return shapes.convex_hull(np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], float))


class VisibleBox(unittest.TestCase):
    def test_no_occluder(self):
        np.testing.assert_allclose(shapes.visible_box(rect(0, 0, 10, 5), []), [0, 0, 10, 5])

    def test_left_side_hidden(self):
        np.testing.assert_allclose(shapes.visible_box(rect(0, 0, 10, 5), [rect(-3, -1, 4, 6)]), [4, 0, 10, 5])

    def test_corner_hidden_keeps_extent(self):
        np.testing.assert_allclose(shapes.visible_box(rect(0, 0, 10, 5), [rect(-1, -1, 4, 2)]), [0, 0, 10, 5])

    def test_wholly_hidden(self):
        self.assertIsNone(shapes.visible_box(rect(0, 0, 10, 5), [rect(-1, -1, 11, 6)]))

    def test_two_occluders_matches_raster(self):
        rng = np.random.default_rng(1)
        for _ in range(60):
            polys = [shapes.convex_hull(rng.uniform(0, 600, (6, 2))) for _ in range(3)]
            window = (0, 0, 600, 600)
            truth = shapes.fill(polys[0], window) & ~shapes.fill(polys[1], window) & ~shapes.fill(polys[2], window)
            got = shapes.visible_box(polys[0], polys[1:])
            if truth.sum() < 30:
                continue
            v, u = np.nonzero(truth)
            box = [u.min(), v.min(), u.max(), v.max()]
            # the raster sees pixel centres only: it lies within the exact box
            self.assertTrue(got[0] <= box[0] + 1e-9 and got[1] <= box[1] + 1e-9)
            self.assertTrue(got[2] >= box[2] - 1e-9 and got[3] >= box[3] - 1e-9)
            self.assertLess(np.median(np.abs(got - box)), 3.0)    # of 600 px


class Masks(unittest.TestCase):
    def test_fill_counts_pixel_centres(self):
        self.assertEqual(shapes.fill(rect(0.5, 0.5, 4.5, 2.5), (0, 0, 9, 9)).sum(), 4 * 2)

    def test_window_offset(self):
        mask = shapes.fill(rect(10, 10, 12, 12), (10, 10, 20, 20))
        self.assertEqual(mask.sum(), 9)
        self.assertTrue(mask[0, 0])


class Floor(unittest.TestCase):
    def test_nearest_point(self):
        ring = np.array([[1, 1], [3, 1], [3, 3], [1, 3]], float)
        np.testing.assert_allclose(shapes.nearest_point(ring, (0, 2)), [1, 2])
        self.assertAlmostEqual(shapes.nearest_distance(ring, (0, 0)), 2 ** 0.5)
        self.assertEqual(shapes.nearest_distance(ring, (2, 2)), 0.0)
        self.assertAlmostEqual(shapes.nearest_distance(ring[::-1], (5, 2)), 2.0)


if __name__ == '__main__':
    unittest.main()
