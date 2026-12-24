#!/usr/bin/env python3
"""Synthetic tests for the Picori-derived Twinrova voxel mesh core."""
from __future__ import annotations

import unittest
import numpy as np

from mesh import build


class SharedVoxelMeshTests(unittest.TestCase):
    def test_one_flat_pixel_emits_one_quad_and_texel_center(self):
        yb = np.zeros((1, 1), dtype=np.float64)
        rise = np.zeros_like(yb)
        ground = np.ones((1, 1), dtype=bool)

        vertices, faces, uv = build(yb, rise, ground)

        self.assertEqual(vertices.shape, (4, 3))
        self.assertEqual(faces.shape, (1, 4))
        self.assertEqual(uv.shape, (1, 2))
        np.testing.assert_array_equal(
            vertices[faces[0]],
            np.array([
                [0.0, 0.0, 0.0],
                [1.0, 0.0, 0.0],
                [1.0, 0.0, 1.0],
                [0.0, 0.0, 1.0],
            ]),
        )
        np.testing.assert_array_equal(uv[0], [0.5, 0.5])

    def test_world_and_picture_origins_are_applied_independently(self):
        yb = np.zeros((2, 3), dtype=np.float64)
        rise = np.zeros_like(yb)
        ground = np.ones_like(yb, dtype=bool)

        vertices, faces, uv = build(
            yb, rise, ground, ox=12, oz=24, px0=40, py0=56
        )

        np.testing.assert_array_equal(vertices[faces[0, 0]], [12.0, 0.0, 24.0])
        np.testing.assert_array_equal(vertices[faces[5, 1]], [15.0, 0.0, 25.0])
        np.testing.assert_array_equal(uv[0], [40.5, 56.5])
        np.testing.assert_array_equal(uv[5], [42.5, 57.5])

    def test_height_rise_changes_surface_orientation(self):
        yb = np.zeros((1, 1), dtype=np.float64)
        flat_v, flat_f, _ = build(yb, yb, np.ones_like(yb, dtype=bool))
        raised_v, raised_f, _ = build(
            yb, np.ones_like(yb), np.ones_like(yb, dtype=bool)
        )

        flat = flat_v[flat_f[0]]
        raised = raised_v[raised_f[0]]
        flat_normal = np.cross(flat[1] - flat[0], flat[2] - flat[0])
        raised_normal = np.cross(raised[1] - raised[0], raised[2] - raised[0])

        np.testing.assert_array_equal(flat_normal, [0.0, -1.0, 0.0])
        np.testing.assert_array_equal(raised_normal, [0.0, 0.0, -1.0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
