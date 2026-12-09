"""Программные проверки математики 3D-конвейера (без зависимости от PyGame)."""

import os
import sys
import unittest
import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import camera  # noqa: E402
import geometry  # noqa: E402
import projection  # noqa: E402
import settings  # noqa: E402
import transforms3d  # noqa: E402


class TestGeometryAndMath(unittest.TestCase):
    """Набор проверок геометрии, матриц 4x4, камеры и проекций."""

    def test_math_modules_do_not_import_pygame(self) -> None:
        """Модули геометрии, преобразований, камеры и проекций не импортируют PyGame."""
        self.assertNotIn("pygame", sys.modules)

    def test_models_structure_and_bounds(self) -> None:
        """Куб (8 вершин, 12 рёбер) и пирамида (5 вершин, 8 рёбер) имеют радиус <= 2."""
        cube = geometry.create_cube()
        pyramid = geometry.create_pyramid()

        self.assertEqual(cube.vertices.shape, (8, 3))
        self.assertEqual(len(cube.edges), 12)
        self.assertLessEqual(float(np.max(np.linalg.norm(cube.vertices, axis=1))), 2.0)

        self.assertEqual(pyramid.vertices.shape, (5, 3))
        self.assertEqual(len(pyramid.edges), 8)
        self.assertLessEqual(float(np.max(np.linalg.norm(pyramid.vertices, axis=1))), 2.0)

    def test_rotation_360_returns_original_and_preserves_source(self) -> None:
        """Поворот на 360 градусов возвращает исходные вершины, не изменяя оригинал."""
        cube = geometry.create_cube()
        original_copy = cube.vertices.copy()

        rot_90 = transforms3d.rotation_y_matrix(90.0)
        rotated_90 = transforms3d.transform_vertices(cube.vertices, rot_90)
        self.assertFalse(np.allclose(rotated_90, original_copy))

        rot_360 = transforms3d.rotation_y_matrix(360.0)
        rotated_360 = transforms3d.transform_vertices(cube.vertices, rot_360)

        np.testing.assert_allclose(rotated_360, original_copy, atol=1e-9)
        np.testing.assert_array_equal(cube.vertices, original_copy)

    def test_camera_coordinates_clamping_and_degeneracy(self) -> None:
        """Проверка координат камеры, ограничений углов/радиуса и вырожденных случаев."""
        cam = camera.OrbitCamera(yaw_deg=0.0, pitch_deg=0.0, radius=5.0)
        cam_pt = camera.world_to_camera(np.array([1.0, 1.0, 0.0]), cam)
        np.testing.assert_allclose(cam_pt, np.array([1.0, 1.0, 5.0]), atol=1e-9)

        right, up, forward = cam.get_basis()
        self.assertAlmostEqual(float(np.linalg.norm(right)), 1.0, places=9)
        self.assertAlmostEqual(float(np.linalg.norm(up)), 1.0, places=9)
        self.assertAlmostEqual(float(np.linalg.norm(forward)), 1.0, places=9)
        self.assertAlmostEqual(float(right @ up), 0.0, places=9)
        self.assertAlmostEqual(float(right @ forward), 0.0, places=9)
        self.assertAlmostEqual(float(up @ forward), 0.0, places=9)

        # Ограничения pitch [-80, 80] и radius [4.5, 14.0]
        cam.rotate(0.0, 500.0)
        self.assertEqual(cam.pitch_deg, settings.MAX_PITCH_DEG)
        cam.rotate(0.0, -500.0)
        self.assertEqual(cam.pitch_deg, settings.MIN_PITCH_DEG)

        cam.zoom(-100.0)
        self.assertEqual(cam.radius, settings.MIN_RADIUS)
        cam.zoom(100.0)
        self.assertEqual(cam.radius, settings.MAX_RADIUS)

        # Вырожденная позиция камеры (eye == target)
        with self.assertRaises(ValueError):
            camera.compute_camera_basis(np.array([0.0, 0.0, 0.0]), np.array([0.0, 0.0, 0.0]))

    def test_perspective_and_orthographic_projections(self) -> None:
        """Проверка формул перспективы/ортографии, масштабирования и защиты от depth <= 0."""
        # Числовой пример из теоретической сводки
        self.assertEqual(projection.project_perspective(1.0, 1.0, 5.0, cx=400.0, cy=300.0, focal=200.0), (440.0, 260.0))
        self.assertEqual(projection.project_perspective(1.0, 1.0, 10.0, cx=400.0, cy=300.0, focal=200.0), (420.0, 280.0))

        # Ортография не зависит от расстояния depth
        ortho_near = projection.project_orthographic(1.0, 1.0, 5.0, cx=400.0, cy=300.0, scale=60.0)
        ortho_far = projection.project_orthographic(1.0, 1.0, 10.0, cx=400.0, cy=300.0, scale=60.0)
        self.assertEqual(ortho_near, (460.0, 240.0))
        self.assertEqual(ortho_far, (460.0, 240.0))

        # Защита от деления на ноль и точек за камерой
        self.assertIsNone(projection.project_perspective(1.0, 1.0, 0.0, cx=400.0, cy=300.0, focal=200.0))
        self.assertIsNone(projection.project_perspective(1.0, 1.0, -3.0, cx=400.0, cy=300.0, focal=200.0))
        self.assertIsNone(projection.project_perspective(1.0, 1.0, 0.1, cx=400.0, cy=300.0, focal=200.0))
        self.assertIsNone(projection.project_orthographic(1.0, 1.0, 0.0, cx=400.0, cy=300.0, scale=60.0))


if __name__ == "__main__":
    unittest.main()
