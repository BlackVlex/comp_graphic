"""Программные проверки математики 3D-конвейера, освещения, нормалей и импорта OBJ."""

import os
import tempfile
import sys
import unittest
from pathlib import Path
import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import camera  # noqa: E402
import geometry  # noqa: E402
import obj_loader  # noqa: E402
import projection  # noqa: E402
import settings  # noqa: E402
import shading  # noqa: E402
import transforms3d  # noqa: E402


class TestGeometryShadingAndObj(unittest.TestCase):
    """Проверки геометрии граней, нормалей, освещения, камеры, проекций и загрузки OBJ."""

    def test_math_modules_do_not_import_pygame(self) -> None:
        """Математические модули и загрузчик OBJ не импортируют PyGame."""
        self.assertNotIn("pygame", sys.modules)

    def test_models_structure_edges_and_faces(self) -> None:
        """Куб (8 вершин, 12 рёбер, 12 граней) и пирамида (5 вершин, 8 рёбер, 6 граней)."""
        cube = geometry.create_cube()
        pyramid = geometry.create_pyramid()

        self.assertEqual(cube.vertices.shape, (8, 3))
        self.assertEqual(len(cube.edges), 12)
        self.assertEqual(cube.faces.shape, (12, 3))
        self.assertLessEqual(float(np.max(np.linalg.norm(cube.vertices, axis=1))), 2.0)

        self.assertEqual(pyramid.vertices.shape, (5, 3))
        self.assertEqual(len(pyramid.edges), 8)
        self.assertEqual(pyramid.faces.shape, (6, 3))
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

        cam.rotate(0.0, 500.0)
        self.assertEqual(cam.pitch_deg, settings.MAX_PITCH_DEG)
        cam.rotate(0.0, -500.0)
        self.assertEqual(cam.pitch_deg, settings.MIN_PITCH_DEG)

        cam.zoom(-100.0)
        self.assertEqual(cam.radius, settings.MIN_RADIUS)
        cam.zoom(100.0)
        self.assertEqual(cam.radius, settings.MAX_RADIUS)

        with self.assertRaises(ValueError):
            camera.compute_camera_basis(np.array([0.0, 0.0, 0.0]), np.array([0.0, 0.0, 0.0]))

    def test_perspective_and_orthographic_projections(self) -> None:
        """Проверка перспективы/ортографии и защиты от неположительной глубины."""
        self.assertEqual(projection.project_perspective(1.0, 1.0, 5.0, cx=400.0, cy=300.0, focal=200.0), (440.0, 260.0))
        self.assertEqual(projection.project_perspective(1.0, 1.0, 10.0, cx=400.0, cy=300.0, focal=200.0), (420.0, 280.0))

        ortho_near = projection.project_orthographic(1.0, 1.0, 5.0, cx=400.0, cy=300.0, scale=60.0)
        ortho_far = projection.project_orthographic(1.0, 1.0, 10.0, cx=400.0, cy=300.0, scale=60.0)
        self.assertEqual(ortho_near, (460.0, 240.0))
        self.assertEqual(ortho_far, (460.0, 240.0))

        self.assertIsNone(projection.project_perspective(1.0, 1.0, 0.0, cx=400.0, cy=300.0, focal=200.0))
        self.assertIsNone(projection.project_perspective(1.0, 1.0, -3.0, cx=400.0, cy=300.0, focal=200.0))
        self.assertIsNone(projection.project_orthographic(1.0, 1.0, 0.0, cx=400.0, cy=300.0, scale=60.0))

    def test_face_normals_orientation_and_degenerate_triangle(self) -> None:
        """Нормаль треугольника, смена знака при перестановке вершин и защита от нулевой площади."""
        a = np.array([-1.0, -1.0, 0.0])
        b = np.array([1.0, -1.0, 0.0])
        c = np.array([0.0, 1.0, 0.0])

        n_front = shading.compute_face_normal(a, b, c)
        self.assertIsNotNone(n_front)
        np.testing.assert_allclose(n_front, np.array([0.0, 0.0, 1.0]), atol=1e-9)

        n_back = shading.compute_face_normal(a, c, b)
        self.assertIsNotNone(n_back)
        np.testing.assert_allclose(n_back, np.array([0.0, 0.0, -1.0]), atol=1e-9)

        # Вырожденный треугольник (коллинеарные точки)
        self.assertIsNone(shading.compute_face_normal(a, b, np.array([2.0, -1.0, 0.0])))

        # Видимость относительно камеры
        center = (a + b + c) / 3.0
        eye = np.array([0.0, 0.0, 5.0])
        self.assertTrue(shading.is_face_visible(n_front, center, eye))
        self.assertFalse(shading.is_face_visible(n_back, center, eye))

    def test_flat_shading_intensity_and_painters_sort(self) -> None:
        """Яркость flat shading в [ambient, 1], RGB в [0, 255] и сортировка от дальних к ближним."""
        ambient = 0.25
        light = np.array([0.0, 0.0, 1.0])

        i_lit = shading.compute_flat_intensity(np.array([0.0, 0.0, 1.0]), light, ambient=ambient)
        i_dark = shading.compute_flat_intensity(np.array([0.0, 0.0, -1.0]), light, ambient=ambient)
        self.assertAlmostEqual(i_lit, 1.0, places=9)
        self.assertAlmostEqual(i_dark, ambient, places=9)

        self.assertEqual(shading.shade_color((200, 100, 50), 2.0), (255, 200, 100))
        self.assertEqual(shading.shade_color((200, 100, 50), -0.5), (0, 0, 0))

        # Проверка сортировки алгоритма художника (от большей глубины к меньшей)
        verts = np.array(
            [
                [-1.0, -1.0, 1.0], [1.0, -1.0, 1.0], [0.0, 1.0, 1.0],      # ближний
                [-1.0, -1.0, -1.0], [1.0, -1.0, -1.0], [0.0, 1.0, -1.0],   # дальний
            ],
            dtype=float,
        )
        cam = camera.OrbitCamera(yaw_deg=0.0, pitch_deg=0.0, radius=5.0)
        cam_coords = camera.world_to_camera(verts, cam)
        pts_2d = projection.project_points(cam_coords, projection.PROJECTION_PERSPECTIVE, 430.0, 380.0)
        faces = np.array([[0, 1, 2], [3, 4, 5]], dtype=int)

        queue = shading.prepare_render_faces(
            world_vertices=verts,
            cam_coords=cam_coords,
            projected_points=pts_2d,
            faces=faces,
            camera_eye=cam.get_eye_position(),
            base_color=(80, 150, 210),
            to_light=np.array([0.4, 0.8, 0.9]),
            ambient=ambient,
            culling_enabled=True,
            shading_enabled=True,
        )
        self.assertEqual(len(queue), 2)
        self.assertGreater(queue[0][0], queue[1][0])

    def test_obj_loader_frustum_and_error_handling(self) -> None:
        """Загрузка assets/demo_frustum.obj через trimesh (8 вершин, 12 граней) и обработка ошибок."""
        model = obj_loader.load_obj_model(settings.OBJ_MODEL_PATH, name="demo_frustum")
        self.assertEqual(model.name, "demo_frustum")
        self.assertEqual(model.vertices.shape, (8, 3))
        self.assertEqual(model.faces.shape, (12, 3))

        # Проверка центрирования и нормировки габаритов к 2.0
        bbox_center = (model.vertices.min(axis=0) + model.vertices.max(axis=0)) / 2.0
        np.testing.assert_allclose(bbox_center, np.zeros(3), atol=1e-9)
        self.assertAlmostEqual(float(np.ptp(model.vertices, axis=0).max()), 2.0, places=9)

        # Проверка несуществующего файла
        with self.assertRaises(obj_loader.ObjLoadError):
            obj_loader.load_obj_model(Path(PROJECT_ROOT) / "assets" / "missing_file.obj")

        # Проверка вырожденного OBJ (все вершины в одной точке)
        with tempfile.NamedTemporaryFile("w", suffix=".obj", delete=False, encoding="utf-8") as tmp:
            tmp.write("v 1 1 1\nv 1 1 1\nv 1 1 1\nf 1 2 3\n")
            tmp_path = Path(tmp.name)
        try:
            with self.assertRaises(obj_loader.ObjLoadError):
                obj_loader.load_obj_model(tmp_path)
        finally:
            tmp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
